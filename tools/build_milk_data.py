#!/usr/bin/env python3
"""Build a complete PSP/PC-ready data/ pack for Milk inside a bag of milk inside a bag of milk.

Uses pure Python RPA-3.0 extraction + Pillow + ffmpeg (for MP3/WAV -> OGG) + rpy_compile.py.
Supports both English (--lang english) and Spanish (--lang spanish) right out of the box!

Usage:
    python3 tools/build_milk_data.py \
        --game-dir "/mnt/BIG_GAMES/SteamLibrary/steamapps/common/Milk inside a bag of milk inside a bag of milk" \
        --work "/mnt/BIG_GAMES/YosugaNoSoraPSP-work/milk" \
        --lang english
"""

from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List

from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))
import rpa_extract
import rpy_compile

PSP_W, PSP_H = 480, 272

# Story execution order (matches bad.rpy labels, excluding splashscreen).
STORY_LABELS = [
    "start", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "die", "ch8",
    "m1", "m2", "m3", "m4", "m5", "m6",
    "ch9", "ch10", "d1", "ch12", "what", "sui", "body", "end",
]


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        p = imageio_ffmpeg.get_ffmpeg_exe()
        if p and Path(p).is_file():
            return p
    except Exception:
        pass
    return shutil.which("ffmpeg") or "ffmpeg"


def to_4x3_psp_bg(im: Image.Image) -> Image.Image:
    """Keep full 4:3 pixel-art frame centered on pure black 480x272."""
    rgb = im.convert("RGB")
    tw = round(PSP_H * rgb.width / rgb.height)
    tw = min(PSP_W, tw)
    resized = rgb.resize((tw, PSP_H), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (PSP_W, PSP_H), (0, 0, 0))
    canvas.paste(resized, ((PSP_W - tw) // 2, 0))
    return canvas


def to_4x3_psp_char(im: Image.Image) -> Image.Image:
    rgba = im.convert("RGBA")
    scale = min(PSP_H / rgba.height, PSP_W / rgba.width)
    tw = max(1, round(rgba.width * scale))
    th = max(1, round(rgba.height * scale))
    return rgba.resize((tw, th), Image.Resampling.LANCZOS)


def convert_audio_to_ogg(raw: bytes, dst: Path, src_ext: str, mono: bool = False) -> None:
    if src_ext == ".ogg":
        dst.write_bytes(raw)
        return
    tmp = dst.with_suffix(src_ext)
    tmp.write_bytes(raw)
    cmd = [ffmpeg_exe(), "-y", "-v", "error", "-i", str(tmp), "-vn", "-c:a", "libvorbis", "-q:a", "3"]
    if mono:
        cmd += ["-ac", "1"]
    cmd.append(str(dst))
    extra_kw = {"creationflags": 0x08000000} if shutil.os.name == "nt" else {}
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **extra_kw)
    tmp.unlink(missing_ok=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed converting {dst.name}")


def build_scripts(rpa_path: Path, out_scripts: Path, lang: str = "english") -> dict:
    arc = rpa_extract.RpaArchive(rpa_path)
    out_scripts.mkdir(parents=True, exist_ok=True)
    bad_txt = arc.read("bad.rpy").decode("utf-8", errors="replace")
    tl_path = f"tl/{lang}/bad.rpy"
    dial_map, str_map = {}, {}
    if tl_path in arc.index:
        tl_txt = arc.read(tl_path).decode("utf-8", errors="replace")
        dial_map, str_map = rpy_compile.parse_tl_file(tl_txt)

    labels = rpy_compile.parse_rpy_labels(bad_txt)
    known = set(STORY_LABELS) & set(labels.keys())
    order: List[str] = []
    totals = {"scenarios": 0, "lines": 0, "choices": 0, "bgs": 0, "chars": 0, "bgm": 0, "se": 0, "untranslated": 0}

    # Ensure every label jumped to from the Flowchart has a sensible starting background!
    DEFAULT_BG = {
        "start": "bg1", "ch1": "bg1", "ch2": "bg1", "ch3": "bg1", "ch4": "bg2",
        "ch5": "bg3", "ch6": "bg4", "die": "bg6", "ch8": "bg7",
        "m1": "bg11", "m2": "bg11", "m3": "bg11", "m4": "bg11", "m5": "bg11", "m6": "bg11",
        "ch9": "bg8", "ch10": "bg9", "d1": "bg9", "ch12": "bg10", "what": "bg4", "sui": "bg4", "body": "bg52",
    }

    for idx_i, lbl in enumerate(STORY_LABELS):
        if lbl not in labels:
            continue
        nxt = STORY_LABELS[idx_i + 1] if idx_i + 1 < len(STORY_LABELS) else None
        ops, st, stats = rpy_compile.compile_label(lbl, labels[lbl], dial_map, str_map, known, lang, nxt)
        # Prepend starting BG if label doesn't immediately set one (so Flowchart jumps always look great!)
        # IMPORTANT: shift all internal OP_IF / OP_JUMP PC targets by +1 when inserting at index 0!
        first_is_bg = any(op in (rpy_compile.OP_CG, rpy_compile.OP_BLACKOUT) for op, _ in ops[:4])
        if not first_is_bg and lbl in DEFAULT_BG:
            shifted = []
            for op, args in ops:
                if op == rpy_compile.OP_IF and len(args) >= 2:
                    old_tgt = int(st.items[args[1]])
                    shifted.append((op, [args[0], st.intern(str(old_tgt + 1))] + args[2:]))
                elif op == rpy_compile.OP_JUMP and len(args) >= 1:
                    old_tgt = int(st.items[args[0]])
                    shifted.append((op, [st.intern(str(old_tgt + 1))] + args[1:]))
                else:
                    shifted.append((op, args))
            bg_id = st.intern(DEFAULT_BG[lbl])
            ops = [(rpy_compile.OP_CG, [bg_id])] + shifted
        (out_scripts / f"{lbl}.lrvn").write_bytes(rpy_compile.encode_lrvn(ops, st))
        order.append(lbl)
        totals["scenarios"] += 1
        for k in ("lines", "choices", "bgs", "chars", "bgm", "se", "untranslated"):
            totals[k] += stats[k]
    (out_scripts / "order.txt").write_text("\n".join(order) + "\n", encoding="utf-8")
    return totals


def build_data(game_dir: Path, out_data: Path, lang: str = "english") -> dict:
    rpa_path = game_dir / "game" / "archive.rpa"
    if not rpa_path.is_file():
        raise FileNotFoundError(f"Missing {rpa_path}")

    arc = rpa_extract.RpaArchive(rpa_path)
    out_scripts = out_data / "scripts"
    out_bg = out_data / "bg"
    out_char = out_data / "char"
    out_bgm = out_data / "bgm"
    out_se = out_data / "se"
    for d in (out_scripts, out_bg, out_char, out_bgm, out_se):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Scripts + translation
    totals = build_scripts(rpa_path, out_scripts, lang)

    # 2. Images (keep crisp 4:3 framing on pure black 480x272)
    n_bg = n_ch = 0
    for name in arc.names():
        if not name.startswith("images/") or not name.lower().endswith(".png"):
            continue
        stem = Path(name).stem.lower()
        if stem in rpy_compile.BG_IMAGES or stem in ("mm1", "mm2"):
            im = Image.open(io.BytesIO(arc.read(name)))
            to_4x3_psp_bg(im).save(out_bg / f"{stem}.png")
            n_bg += 1
        elif stem in rpy_compile.OVERLAY_IMAGES:
            im = Image.open(io.BytesIO(arc.read(name)))
            to_4x3_psp_char(im).save(out_char / f"{stem}.png")
            if stem == "gg1":
                to_4x3_psp_bg(im).save(out_bg / "gg1.png")
            n_ch += 1

    # 3. Audio (music tracks -> bgm/*.ogg, fx/bleep/narr/eii -> se/*.ogg)
    n_bgm = n_se = 0
    for name in arc.names():
        low = name.lower()
        if not low.endswith((".mp3", ".ogg", ".wav")):
            continue
        stem = Path(low).stem.lower()
        ext = Path(low).suffix.lower()
        is_se = stem.startswith(("fx", "bleep", "eii", "narr"))
        dst_dir = out_se if is_se else out_bgm
        dst = dst_dir / f"{stem}.ogg"
        if not dst.exists():
            convert_audio_to_ogg(arc.read(name), dst, ext, mono=is_se)
        if is_se:
            n_se += 1
        else:
            n_bgm += 1

    return {**totals, "bg_files": n_bg, "char_files": n_ch, "bgm_files": n_bgm, "se_files": n_se}


def main() -> int:
    ap = argparse.ArgumentParser(description="Build Milk inside a bag of milk PSP/PC data pack.")
    ap.add_argument("--game-dir", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--lang", choices=["english", "spanish"], default="english")
    args = ap.parse_args()

    t0 = time.time()
    out = args.work / "psp_data"
    res = build_data(args.game_dir, out, args.lang)
    print(f"DONE ({args.lang}) in {time.time() - t0:.1f}s -> {out}")
    print(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
