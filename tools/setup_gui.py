#!/usr/bin/env python3
"""Luminous Milk Setup — GUI & CLI converter for Milk inside a bag of milk (PSP, Linux & Windows).

Converts the user's own legally obtained PC copy of Milk inside a bag of milk inside a bag of milk
(Ren'Py RPA-3.0: game/archive.rpa) into a compact ~35 MB PSP/PC-ready data/ folder running on the
Luminous Milk engine. Supports both English and Spanish translations out of the box!
Zero copyrighted game assets are included, bundled, or uploaded.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import ssl
import string
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from setup_base import (
    detect_psp_roots as _core_detect_psp_roots,
    enable_windows_dpi_awareness as _core_enable_dpi,
    is_psp_root as _core_is_psp_root,
    launch_player_env as _core_player_env,
    load_launcher_config as _core_load_cfg,
    make_ssl_context as _core_make_ssl_context,
    parse_version as _core_parse_version,
    resolve_psp_game_dir as _core_resolve_psp_game_dir,
    save_launcher_config as _core_save_cfg,
    ui_fonts as _core_ui_fonts,
)
from typing import Callable, Optional
from urllib.request import Request, urlopen

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

APP_VERSION = "0.1.20"
GITHUB_REPO = "nikita-crt/LuminousMilk"
RELEASES_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
RELEASES_PAGE_URL = f"https://github.com/{GITHUB_REPO}/releases"
GAME_FOLDER_NAME = "LuminousMilk"

LANG_LABELS = {
    "English": "english",
    "Español": "spanish",
}


def _make_ssl_context() -> ssl.SSLContext:
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _parse_version(tag: str) -> tuple[int, ...]:
    nums = []
    for part in tag.lstrip("vV").split("."):
        try:
            nums.append(int(part))
        except ValueError:
            break
    return tuple(nums) or (0,)


def check_latest_release(timeout: float = 8.0) -> Optional[dict]:
    req = Request(RELEASES_API_URL, headers={"User-Agent": f"LuminousMilkSetup/{APP_VERSION}"})
    with urlopen(req, timeout=timeout, context=_make_ssl_context()) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resource_dir() -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def app_dir() -> Path:
    env_dir = os.environ.get("LUMINOUS_MILK_APP_DIR")
    if env_dir:
        return Path(env_dir)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def find_player_binary() -> Optional[Path]:
    exe = "LuminousMilk.exe" if os.name == "nt" else "LuminousMilk"
    for cand in (
        app_dir() / "pc_bin" / exe,
        app_dir() / exe,
        Path(__file__).resolve().parent.parent / "build" / exe,
    ):
        if cand.is_file():
            return cand
    return None


def find_ffmpeg() -> Optional[str]:
    try:
        import imageio_ffmpeg
        p = imageio_ffmpeg.get_ffmpeg_exe()
        if p and Path(p).is_file():
            return p
    except Exception:
        pass
    return shutil.which("ffmpeg")


def normalize_game_dir(raw_dir: Path) -> Path:
    """Accept either the root game folder or its game/ subfolder."""
    if (raw_dir / "game" / "archive.rpa").is_file():
        return raw_dir
    if raw_dir.name.lower() == "game" and (raw_dir / "archive.rpa").is_file():
        return raw_dir.parent
    return raw_dir


def validate_game_dir(game_dir: Path) -> tuple[bool, list[str], dict[str, bool]]:
    norm = normalize_game_dir(game_dir)
    rpa = norm / "game" / "archive.rpa"
    ok = rpa.is_file()
    missing = [] if ok else ["game/archive.rpa"]
    return ok, missing, {"archive.rpa": ok}


def _is_psp_root(path: Path) -> bool:
    return (path / "PSP").is_dir() and (
        (path / "PSP" / "GAME").is_dir()
        or (path / "MEMSTICK.IND").is_file()
        or (path / "MSTK_PRO.IND").is_file()
    )


def detect_psp_roots() -> list[Path]:
    return _core_detect_psp_roots()


def resolve_install_target(raw_path: Path) -> tuple[Path, bool]:
    if _is_psp_root(raw_path):
        return raw_path / "PSP" / "GAME" / GAME_FOLDER_NAME, True
    if raw_path.name.upper() == "GAME" and _is_psp_root(raw_path.parent):
        return raw_path.parent / "PSP" / "GAME" / GAME_FOLDER_NAME, True
    if raw_path.parent.name.upper() == "GAME" and _is_psp_root(raw_path.parent.parent):
        return raw_path.parent.parent / "PSP" / "GAME" / raw_path.name, True
    if raw_path.name.upper() == "PSP" and (raw_path / "GAME").is_dir():
        return raw_path / "GAME" / GAME_FOLDER_NAME, True
    if raw_path.name.upper() == "GAME" and raw_path.parent.name.upper() == "PSP":
        return raw_path / GAME_FOLDER_NAME, True
    is_psp = any(p.name.upper() == "PSP" for p in raw_path.parents)
    return raw_path, is_psp


def _count_files(directory: Path, exts: tuple[str, ...]) -> int:
    if not directory.is_dir():
        return 0
    return sum(1 for p in directory.iterdir() if p.is_file() and p.suffix.lower() in exts)


def diagnose_install(target_dir: Path) -> list[tuple[str, str, str]]:
    data_dir = target_dir / "data"
    checks: list[tuple[str, str, str]] = []
    eboot = target_dir / "EBOOT.PBP"
    checks.append((
        "OK" if eboot.is_file() else "MISS",
        "EBOOT.PBP (PSP)",
        f"Found ({eboot.stat().st_size / 1048576:.1f} MB)" if eboot.is_file() else "Not found (optional for PC play)",
    ))
    sc_n = _count_files(data_dir / "scripts", (".lrvn",))
    checks.append(("OK" if sc_n >= 23 else "WARN", "Story scripts", f"{sc_n} / 23 compiled .lrvn scenes"))
    bg_n = _count_files(data_dir / "bg", (".png",))
    checks.append(("OK" if bg_n >= 16 else "WARN", "Backgrounds", f"{bg_n} images in data/bg/"))
    ch_n = _count_files(data_dir / "char", (".png",))
    checks.append(("OK" if ch_n >= 7 else "WARN", "Overlays & sprites", f"{ch_n} images in data/char/"))
    bgm_n = _count_files(data_dir / "bgm", (".ogg",))
    se_n = _count_files(data_dir / "se", (".ogg",))
    checks.append(("OK" if (bgm_n >= 14 and se_n >= 8) else "WARN", "BGM & SFX audio", f"{bgm_n} music tracks · {se_n} SFX"))
    return checks


def run_conversion(
    game_dir: Path,
    out_dir: Path,
    lang: str,
    log: Callable[[str], None],
    progress: Callable[[float, str], None],
) -> Path:
    norm_game = normalize_game_dir(game_dir)
    ok, missing, _ = validate_game_dir(norm_game)
    if not ok:
        raise FileNotFoundError("Missing required files: " + ", ".join(missing))

    ff = find_ffmpeg()
    if not ff:
        raise RuntimeError("ffmpeg was not found (required to convert MP3/WAV audio to OGG).")

    target, is_psp = resolve_install_target(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    log(f"Target folder: {target} ({'PSP layout' if is_psp else 'PC layout'})")
    log(f"Language: {lang}")

    import build_milk_data as bmd

    stage_root = Path(tempfile.mkdtemp(prefix="luminous_milk_")) if is_psp else target
    try:
        data_out = stage_root / "data" if is_psp else target / "data"
        data_out.mkdir(parents=True, exist_ok=True)

        progress(0.15, f"Extracting archive.rpa & compiling ({lang})...")
        res = bmd.build_data(norm_game, data_out, lang=lang)
        log(
            f"Compiled {res['scenarios']} scenes ({res['lines']} lines, {res['choices']} choices), "
            f"{res['bg_files']} BGs, {res['char_files']} overlays, "
            f"{res['bgm_files']} BGM, {res['se_files']} SFX."
        )

        if is_psp:
            progress(0.80, "Copying data/ to PSP (sequential)...")
            dest_data = target / "data"
            for item in sorted(data_out.rglob("*")):
                rel = item.relative_to(data_out)
                dst = dest_data / rel
                if item.is_dir():
                    dst.mkdir(parents=True, exist_ok=True)
                else:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, dst)

        player = find_player_binary()
        if player and not is_psp:
            dst_player = target / player.name
            if dst_player.resolve() != player.resolve():
                shutil.copy2(player, dst_player)
                if os.name == "nt":
                    for dll in player.parent.glob("*.dll"):
                        shutil.copy2(dll, target / dll.name)
            log(f"Copied PC player: {dst_player.name}")

        eboot = app_dir() / "EBOOT.PBP"
        if is_psp and eboot.is_file():
            shutil.copy2(eboot, target / "EBOOT.PBP")
            log("Installed EBOOT.PBP")

        progress(1.0, "Done!")
        return target
    finally:
        if is_psp:
            shutil.rmtree(stage_root, ignore_errors=True)


def open_folder(path: Path) -> None:
    if os.name == "nt":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def launch_gui() -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    # Milk Void (Milk inside a bag of milk) palette
    BG = "#0A0008"
    PANEL = "#1A0213"
    HEADER = "#4A0729"
    HEADER_BTN = "#6A0E3C"
    TEXT = "#FFE8F8"
    MUTED = "#C996BC"
    MINT = "#8FD8A8"
    WARN = "#E89AD8"
    ACCENT = "#C43EB8"

    _core_enable_dpi()
    UI_FONT, MONO_FONT = _core_ui_fonts()
    _cfg = _core_load_cfg(GAME_FOLDER_NAME)
    root = tk.Tk()
    root.title(f"Luminous Milk Setup v{APP_VERSION} — Milk inside a bag of milk PSP & PC")
    root.geometry("690x575")
    root.minsize(640, 530)
    root.configure(bg=BG)

    header = tk.Frame(root, bg=HEADER, height=74)
    header.pack(fill="x")
    header.pack_propagate(False)

    logo_img = None
    logo_path = resource_dir() / "logo_120.png"
    if not logo_path.is_file():
        logo_path = resource_dir() / "assets" / "logo_120.png"
    if logo_path.is_file():
        try:
            from PIL import Image, ImageTk
            im = Image.open(logo_path).convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)
            logo_img = ImageTk.PhotoImage(im)
            root.iconphoto(True, logo_img)
            root._icon_ref = logo_img  # type: ignore[attr-defined]
            tk.Label(header, image=logo_img, bg=HEADER).pack(side="left", padx=(14, 10), pady=8)
        except Exception:
            pass

    title_box = tk.Frame(header, bg=HEADER)
    title_box.pack(side="left", fill="y", pady=12)
    tk.Label(title_box, text=f"Luminous Milk Setup  v{APP_VERSION}",
             font=(UI_FONT, 16, "bold"), fg="#FFFFFF", bg=HEADER).pack(anchor="w")
    tk.Label(title_box, text="Milk inside a bag of milk (Ren'Py RPA-3.0)  ·  PSP, PPSSPP, Linux & Windows",
             font=(UI_FONT, 9), fg="#F5CBEB", bg=HEADER).pack(anchor="w")

    upd_btn = tk.Button(header, text="Check Updates", relief="flat", bg=HEADER_BTN, fg="#FFFFFF",
                        activebackground="#84144D", activeforeground="#FFFFFF", padx=12, pady=5)
    upd_btn.pack(side="right", padx=14)

    body = tk.Frame(root, bg=BG, padx=20, pady=14)
    body.pack(fill="both", expand=True)

    game_var = tk.StringVar(value=str(_cfg.get("game_dir") or ""))
    out_var = tk.StringVar(value=str(_cfg.get("out_dir") or ""))
    lang_var = tk.StringVar(value="English")
    status_var = tk.StringVar(value="Select your Milk inside a bag of milk PC folder (containing game/archive.rpa).")
    game_msg_var = tk.StringVar(value="")
    out_msg_var = tk.StringVar(value="")

    tk.Label(body, text="1. PC Game Folder (where game/archive.rpa lives)",
             font=(UI_FONT, 10, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
    r1 = tk.Frame(body, bg=BG)
    r1.pack(fill="x", pady=(3, 1))
    tk.Entry(r1, textvariable=game_var, font=(UI_FONT, 10), bg=PANEL, fg=TEXT,
             insertbackground=TEXT, relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)
    tk.Button(r1, text="Browse...", width=10, bg=PANEL, fg=TEXT, activebackground=HEADER, activeforeground=TEXT,
              command=lambda: _pick_game()).pack(side="left", padx=(8, 0))
    game_msg_lbl = tk.Label(body, textvariable=game_msg_var, font=(UI_FONT, 9), fg=MINT, bg=BG)
    game_msg_lbl.pack(anchor="w", pady=(0, 8))

    tk.Label(body, text="2. Output Folder (auto-routes PSP drives into PSP/GAME/LuminousMilk)",
             font=(UI_FONT, 10, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
    r2 = tk.Frame(body, bg=BG)
    r2.pack(fill="x", pady=(3, 1))
    tk.Entry(r2, textvariable=out_var, font=(UI_FONT, 10), bg=PANEL, fg=TEXT,
             insertbackground=TEXT, relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)
    tk.Button(r2, text="Detect PSP", bg="#2B6E4E", fg="#FFFFFF", relief="flat", padx=10,
              command=lambda: _detect_psp()).pack(side="left", padx=(8, 0))
    tk.Button(r2, text="Browse...", width=10, bg=PANEL, fg=TEXT, activebackground=HEADER, activeforeground=TEXT,
              command=lambda: _pick_out()).pack(side="left", padx=(6, 0))
    tk.Label(body, textvariable=out_msg_var, font=(UI_FONT, 9), fg=MINT, bg=BG).pack(anchor="w", pady=(0, 8))

    lang_row = tk.Frame(body, bg=BG)
    lang_row.pack(fill="x", pady=(0, 8))
    tk.Label(lang_row, text="3. Game Language:", font=(UI_FONT, 10, "bold"), fg=TEXT, bg=BG).pack(side="left")
    for label in LANG_LABELS:
        tk.Radiobutton(
            lang_row, text=label, value=label, variable=lang_var,
            bg=BG, fg=TEXT, selectcolor=PANEL, activebackground=BG, activeforeground=TEXT,
            font=(UI_FONT, 9),
        ).pack(side="left", padx=(12, 0))

    ff_ok = bool(find_ffmpeg())
    tk.Label(
        lang_row,
        text="ffmpeg: ready" if ff_ok else "ffmpeg: missing!",
        font=(UI_FONT, 9),
        fg=MINT if ff_ok else WARN,
        bg=BG,
    ).pack(side="right")

    bar = ttk.Progressbar(body, mode="determinate", maximum=100)
    bar.pack(fill="x", pady=(0, 4))
    tk.Label(body, textvariable=status_var, font=(UI_FONT, 9), fg=MUTED, bg=BG).pack(anchor="w")

    log_box = tk.Text(body, height=8, font=(MONO_FONT, 9), bg=PANEL, fg=TEXT, relief="solid", bd=1)
    log_box.pack(fill="both", expand=True, pady=(6, 10))

    def log(msg: str) -> None:
        root.after(0, lambda: (log_box.insert("end", msg + "\n"), log_box.see("end")))

    def set_progress(frac: float, msg: str) -> None:
        root.after(0, lambda: (bar.configure(value=int(frac * 100)), status_var.set(msg)))

    def _update_game_msg(*_):
        raw = game_var.get().strip()
        if not raw:
            game_msg_var.set("")
            return
        ok, missing, _ = validate_game_dir(Path(raw))
        if ok:
            game_msg_lbl.configure(fg=MINT)
            game_msg_var.set("Found game/archive.rpa — ready to convert!")
        else:
            game_msg_lbl.configure(fg=WARN)
            game_msg_var.set("Missing: " + ", ".join(missing))

    def _update_out_msg(*_):
        raw = out_var.get().strip()
        if not raw:
            out_msg_var.set("")
            return
        target, is_psp = resolve_install_target(Path(raw))
        out_msg_var.set(f"{'PSP' if is_psp else 'PC'} target → {target}")

    game_var.trace_add("write", _update_game_msg)
    out_var.trace_add("write", _update_out_msg)

    def _pick_game():
        d = filedialog.askdirectory(title="Select Milk inside a bag of milk PC Game Folder")
        if d:
            game_var.set(str(normalize_game_dir(Path(d))))

    def _pick_out():
        d = filedialog.askdirectory(title="Select Output Folder or PSP Drive")
        if d:
            out_var.set(d)
            _cfg["out_dir"] = d
            _core_save_cfg(GAME_FOLDER_NAME, _cfg)

    def _detect_psp():
        roots = detect_psp_roots()
        if not roots:
            messagebox.showinfo("Luminous Milk", "No PSP drive detected. Connect your PSP in USB Mode and try again.")
            return
        target = roots[0] / "PSP" / "GAME" / GAME_FOLDER_NAME
        out_var.set(str(target))
        log(f"PSP detected at {roots[0]} → {target}")

    def _show_check():
        raw = out_var.get().strip()
        if not raw:
            messagebox.showwarning("Luminous Milk", "Select an Output / PSP folder first.")
            return
        target, _ = resolve_install_target(Path(raw))
        checks = diagnose_install(target)
        win = tk.Toplevel(root)
        win.title("Luminous Milk — Check Install")
        win.geometry("560x360")
        win.configure(bg=BG)
        tk.Label(win, text=f"Target: {target}", font=(UI_FONT, 9, "bold"), fg=TEXT, bg=BG).pack(anchor="w", padx=16, pady=(12, 8))
        for status, title, detail in checks:
            row = tk.Frame(win, bg=PANEL, bd=1, relief="solid")
            row.pack(fill="x", padx=16, pady=3)
            badge_bg = "#2B6E4E" if status == "OK" else ("#B05C18" if status == "WARN" else "#9E2434")
            tk.Label(row, text=status, width=5, fg="#FFFFFF", bg=badge_bg, font=(UI_FONT, 9, "bold")).pack(side="left", fill="y")
            info = tk.Frame(row, bg=PANEL, padx=10, pady=6)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=title, font=(UI_FONT, 10, "bold"), fg=TEXT, bg=PANEL).pack(anchor="w")
            tk.Label(info, text=detail, font=(UI_FONT, 9), fg=MUTED, bg=PANEL).pack(anchor="w")
        tk.Button(win, text="Close", command=win.destroy, bg=PANEL, fg=TEXT, padx=16, pady=4).pack(pady=12)

    def _on_check_updates():
        upd_btn.configure(state="disabled", text="Checking...")
        def work():
            try:
                rel = check_latest_release()
                tag = rel.get("tag_name", "")
                if not tag or _parse_version(tag) <= _parse_version(APP_VERSION):
                    root.after(0, lambda: upd_btn.configure(state="normal", text="Up to date!"))
                    return
                assets = {a.get("name", ""): a.get("browser_download_url", "") for a in rel.get("assets", [])}
                want_zip = f"{GAME_FOLDER_NAME}-Windows-and-PSP.zip"
                dl_url = (
                    assets.get(want_zip)
                    or next((u for n, u in assets.items() if "windows" in n.lower() and n.lower().endswith(".zip") and u), "")
                    or assets.get(f"{GAME_FOLDER_NAME}Setup.exe")
                    or next((u for n, u in assets.items() if n.lower().endswith(".exe") and u), "")
                )
                if getattr(sys, "frozen", False) and os.name == "nt" and dl_url:
                    is_zip = dl_url.lower().endswith(".zip")
                    exe_path = Path(sys.executable).resolve()
                    tmp_new = exe_path.with_suffix(".exe.new")
                    def _ask_win():
                        if not messagebox.askyesno(
                            "Update Launcher",
                            f"Luminous Milk Setup {tag} is available (you have v{APP_VERSION}).\n\nDownload, replace, and relaunch automatically?",
                        ):
                            upd_btn.configure(state="normal", text="Check Updates")
                            return
                        def dl_work():
                            try:
                                import zipfile
                                from urllib.request import Request, urlopen
                                dl_dst = tmp_new
                                upd_dir = None
                                if is_zip:
                                    upd_dir = Path(tempfile.mkdtemp(prefix="luminous_upd_"))
                                    dl_dst = upd_dir / "update.zip"
                                req = Request(dl_url, headers={"User-Agent": f"{GAME_FOLDER_NAME}Setup/{APP_VERSION}"})
                                with urlopen(req, timeout=60) as resp, open(dl_dst, "wb") as out_f:
                                    total = int(resp.headers.get("Content-Length") or 0)
                                    done = 0
                                    while True:
                                        chunk = resp.read(65536)
                                        if not chunk:
                                            break
                                        out_f.write(chunk)
                                        done += len(chunk)
                                        if total > 0:
                                            set_progress(min(1.0, done / total), f"Downloading {tag} ({done/1048576:.1f}/{total/1048576:.1f} MB)...")
                                if is_zip and upd_dir is not None:
                                    with zipfile.ZipFile(dl_dst, "r") as zf:
                                        zf.extractall(upd_dir / "ext")
                                    ext_root = upd_dir / "ext"
                                    found_exe = next(ext_root.rglob(f"{GAME_FOLDER_NAME}Setup.exe"), None) or next(ext_root.rglob("*Setup*.exe"), None)
                                    if found_exe is None:
                                        raise RuntimeError(f"{GAME_FOLDER_NAME}Setup.exe not found inside update zip.")
                                    shutil.copy2(found_exe, tmp_new)
                                    found_eboot = next(ext_root.rglob("EBOOT.PBP"), None)
                                    if found_eboot is not None:
                                        shutil.copy2(found_eboot, exe_path.parent / "EBOOT.PBP")
                                    shutil.rmtree(upd_dir, ignore_errors=True)
                                bat = Path(tempfile.gettempdir()) / f"luminous_swap_{os.getpid()}.bat"
                                bat.write_text(
                                    "@echo off\r\n"
                                    "setlocal\r\n"
                                    "timeout /t 2 /nobreak >nul\r\n"
                                    "set /a tries=0\r\n"
                                    ":retry\r\n"
                                    f'move /y "{tmp_new}" "{exe_path}" >nul 2>&1\r\n'
                                    "if errorlevel 1 (\r\n"
                                    "  set /a tries+=1\r\n"
                                    "  if %tries% lss 20 (\r\n"
                                    "    timeout /t 1 /nobreak >nul\r\n"
                                    "    goto retry\r\n"
                                    "  )\r\n"
                                    ")\r\n"
                                    f'start "" "{exe_path}"\r\n'
                                    'del "%~f0"\r\n',
                                    encoding="utf-8",
                                )
                                log(f"Downloaded {tag} — replacing and relaunching {exe_path.name}...")
                                subprocess.Popen(["cmd", "/c", str(bat)], creationflags=0x08000000)
                                root.after(150, root.destroy)
                            except Exception as exc:
                                try:
                                    if tmp_new.exists():
                                        tmp_new.unlink()
                                except OSError:
                                    pass
                                root.after(0, lambda err=str(exc): (
                                    upd_btn.configure(state="normal", text="Check Updates"),
                                    messagebox.showerror("Update Failed", err),
                                ))
                        threading.Thread(target=dl_work, daemon=True).start()
                    root.after(0, _ask_win)
                    return
                root.after(0, lambda: (
                    upd_btn.configure(state="normal", text="Check Updates"),
                    messagebox.showinfo("Update Available", f"Luminous Milk {tag} is available!\nOpen: {RELEASES_PAGE_URL}"),
                ))
            except Exception as e:
                root.after(0, lambda err=str(e): (
                    upd_btn.configure(state="normal", text="Check Updates"),
                    messagebox.showerror("Update Check", err),
                ))
        threading.Thread(target=work, daemon=True).start()

    upd_btn.configure(command=_on_check_updates)

    btns = tk.Frame(body, bg=BG)
    btns.pack(fill="x")
    go_btn = tk.Button(btns, text="Convert & Prepare", bg=ACCENT, fg="#FFFFFF", relief="flat",
                       activebackground="#DA56D0", activeforeground="#FFFFFF",
                       font=(UI_FONT, 10, "bold"), padx=16, pady=7)
    go_btn.pack(side="left")
    tk.Button(btns, text="Check Install", bg=PANEL, fg=TEXT, padx=12, pady=7, command=_show_check).pack(side="left", padx=(8, 0))
    tk.Button(btns, text="Open Folder", bg=PANEL, fg=TEXT, padx=12, pady=7,
              command=lambda: out_var.get().strip() and open_folder(resolve_install_target(Path(out_var.get().strip()))[0])).pack(side="right")

    def _play_pc():
        raw = out_var.get().strip()
        if not raw:
            return
        target, _ = resolve_install_target(Path(raw))
        exe = target / ("LuminousMilk.exe" if os.name == "nt" else "LuminousMilk")
        if not exe.is_file():
            exe = find_player_binary() or exe
        if not (target / "data" / "scripts").is_dir():
            messagebox.showwarning(GAME_FOLDER_NAME, f"No converted data/scripts found in:\n{target}\n\nRun Convert & Prepare first.")
            return
        if exe.is_file():
            subprocess.Popen([str(exe)], cwd=str(target), env=_core_player_env(exe, app_dir()))
        else:
            messagebox.showwarning("Luminous Milk", f"Player binary not found in {target}")

    tk.Button(btns, text="Play on PC", bg="#2B6E4E", fg="#FFFFFF", relief="flat",
              padx=12, pady=7, command=_play_pc).pack(side="right", padx=(0, 8))

    def _start():
        gp = game_var.get().strip()
        op = out_var.get().strip()
        if not gp or not op:
            messagebox.showwarning("Luminous Milk", "Please choose both a PC game folder and an output folder.")
            return
        lang_code = LANG_LABELS.get(lang_var.get(), "english")
        go_btn.configure(state="disabled")

        def work():
            try:
                target = run_conversion(Path(gp), Path(op), lang_code, log, set_progress)
                root.after(0, lambda: messagebox.showinfo("Luminous Milk", f"Done! Ready in:\n{target}"))
            except Exception as e:
                log(f"ERROR: {e}")
                root.after(0, lambda err=str(e): (status_var.set(f"Error: {err}"), messagebox.showerror("Error", err)))
            finally:
                root.after(0, lambda: go_btn.configure(state="normal"))

        threading.Thread(target=work, daemon=True).start()

    go_btn.configure(command=_start)

    tk.Label(root, text="No game files are included or uploaded  ·  Luminous Milk is open-source (MIT)",
             font=(UI_FONT, 8), fg=MUTED, bg=BG).pack(pady=(0, 8))

    root.mainloop()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Luminous Milk GUI/CLI Setup Tool (Milk inside a bag of milk)")
    parser.add_argument("--version", action="version", version=f"{GAME_FOLDER_NAME} Setup {APP_VERSION}")
    parser.add_argument("--game-dir", type=Path, help="Path to Milk inside a bag of milk PC folder")
    parser.add_argument("--out", type=Path, help="Output folder or PSP drive")
    parser.add_argument("--lang", choices=["english", "spanish"], default="english", help="Game text language")
    args = parser.parse_args()
    if args.game_dir and args.out:
        run_conversion(args.game_dir, args.out, args.lang, print,
                       lambda f, m: print(f"[{int(f*100):3d}%] {m}"))
        return 0
    return launch_gui()


if __name__ == "__main__":
    raise SystemExit(main())
