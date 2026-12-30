#!/usr/bin/env python3
"""Compile Ren'Py .rpy scripts (with optional tl/<lang>/ translation) into LRVN v1 (MIT License).

Designed for Milk inside a bag of milk inside a bag of milk (bad.rpy), supporting:
  - Translation lookup from tl/english/bad.rpy or tl/spanish/bad.rpy
  - Indentation-aware nested menu:, if/elif/else:, jump <label>
  - Unary bend_points counter mapped cleanly onto LRVN flags 10/11/12 (save/load safe!)
  - PSP-native choice menus replacing the 3 keyboard renpy.input() prompts (d1, what, body)
  - show/hide bg* & character overlays, play music/sound/sounds_m, stop music, shake flash
"""

from __future__ import annotations

import re
import struct
from pathlib import Path
from typing import Dict, List, Optional, Tuple

OP_TEXT = 1
OP_HITRET = 2
OP_CG = 3
OP_CHAR = 4
OP_CLEAR_CHAR = 5
OP_UPDATE = 6
OP_BGM = 7
OP_STOP_BGM = 8
OP_SE = 9
OP_STOP_SE = 10
OP_BLACKOUT = 11
OP_CHANGE = 12
OP_ADD_SELECT = 16
OP_START_SELECT = 17
OP_ON_FLAG = 18
OP_IF = 20
OP_JUMP = 21
OP_FLASH = 22
OP_SHAKE = 32

BG_IMAGES = {"bg", "bg1", "bg2", "bg3", "bg4", "bg5", "bg52", "bg6", "bg7", "bg8", "bg9", "bg10", "bg11"}
OVERLAY_IMAGES = {"mom", "o", "yo", "m1", "m2", "tb", "gg1"}

# Clean ASCII normalization for embedded TTF rendering + strip Ren'Py inline tags.
TAG_RE = re.compile(r'\{/?(?:size|color|font|i|b|u|s|w|p|nw|fast|cps|alpha|a|plain)[^}]*\}', re.I)


def unescape_rpy(s: str) -> str:
    return (
        s.replace('\\"', '"')
        .replace("\\'", "'")
        .replace("\\n", " ")
        .replace("\\\\", "\\")
    )


def clean_text(s: str) -> str:
    s = unescape_rpy(s)
    s = TAG_RE.sub("", s)
    s = s.replace("[povname2]", "You").replace("[povname]", "You").replace("[cname]", "You")
    s = (
        s.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u2026", "...")
        .replace("\u2014", "--")
        .replace("\u2013", "-")
        .replace("\u00a0", " ")
    )
    s = re.sub(r"Ч\s*т\s*[оo]\s*\?", "W h a t ?", s)
    s = (
        s.replace("\u0430", "a")  # occasional Cyrillic homoglyph in EN file!
        .replace("\u0410", "A")
        .replace("\u041e", "O")
        .replace("\u043e", "o")
    )
    return re.sub(r"\s{2,}", " ", s).strip()


def parse_tl_file(tl_text: str) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Parse Ren'Py tl/<lang>/bad.rpy into (dialogue_map, choice_map)."""
    dial_map: Dict[str, str] = {}
    str_map: Dict[str, str] = {}

    lines = tl_text.splitlines()
    in_strings = False
    pending_orig: Optional[str] = None
    pending_old: Optional[str] = None

    for raw in lines:
        s = raw.strip()
        if s.startswith("translate ") and s.endswith("strings:"):
            in_strings = True
            pending_orig = None
            continue
        if in_strings:
            m_old = re.match(r'^old\s+"((?:\\.|[^"\\])*)"', s)
            if m_old:
                pending_old = unescape_rpy(m_old.group(1))
                continue
            m_new = re.match(r'^new\s+"((?:\\.|[^"\\])*)"', s)
            if m_new and pending_old is not None:
                str_map[pending_old] = clean_text(m_new.group(1))
                pending_old = None
        else:
            # Matches `# gg "\"...\""` or `# "..."`
            m_com = re.match(r'^#\s*(?:(?:gg|n|ei)\s*)?"((?:\\.|[^"\\])*)"\s*$', s)
            if m_com:
                pending_orig = unescape_rpy(m_com.group(1))
                continue
            m_tr = re.match(r'^(?:(?:gg|n|ei)\s*)?"((?:\\.|[^"\\])*)"\s*$', s)
            if m_tr and pending_orig is not None:
                dial_map[pending_orig] = clean_text(m_tr.group(1))
                pending_orig = None

    return dial_map, str_map


def parse_rpy_labels(bad_text: str) -> Dict[str, List[Tuple[int, str]]]:
    """Split bad.rpy into {label_name: [(indent, stripped_line), ...]}."""
    labels: Dict[str, List[Tuple[int, str]]] = {}
    cur: Optional[str] = None
    for raw in bad_text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        # Normalize tabs to 4 spaces.
        expanded = raw.replace("\t", "    ")
        indent = len(expanded) - len(expanded.lstrip(" "))
        s = expanded.strip()
        if indent == 0:
            m = re.match(r"^label\s+([A-Za-z0-9_]+)\s*:", s)
            if m:
                cur = m.group(1).lower()
                labels[cur] = []
            else:
                cur = None
        elif cur is not None:
            labels[cur].append((indent, s))
    return labels


class StrTab:
    def __init__(self) -> None:
        self.items: List[str] = []
        self.idx: Dict[str, int] = {}

    def intern(self, s: str) -> int:
        if s not in self.idx:
            self.idx[s] = len(self.items)
            self.items.append(s)
        return self.idx[s]


def encode_lrvn(ops: List[Tuple[int, List[int]]], st: StrTab) -> bytes:
    st_bytes = bytearray(struct.pack("<I", len(st.items)))
    for s in st.items:
        b = s.encode("utf-8", errors="replace")[:65535]
        st_bytes += struct.pack("<H", len(b)) + b
    out = bytearray(struct.pack("<4sIII", b"LRVN", 1, len(ops), len(st_bytes)))
    for op, args in ops:
        out += struct.pack("<BBH", op, len(args), 0)
        for a in args:
            out += struct.pack("<I", a)
    out += st_bytes
    return bytes(out)


def _audio_stem(arg: str) -> str:
    return Path(arg.strip().strip('"').strip("'")).stem.lower()


def compile_label(
    label: str,
    body_lines: List[Tuple[int, str]],
    dial_map: Dict[str, str],
    str_map: Dict[str, str],
    known_labels: set[str],
    lang: str,
    next_fallback: Optional[str],
) -> Tuple[List[Tuple[int, List[int]]], StrTab, dict]:
    st = StrTab()
    ops: List[Tuple[int, List[int]]] = []
    stats = {"lines": 0, "choices": 0, "bgs": 0, "chars": 0, "bgm": 0, "se": 0, "untranslated": 0}
    hitret_id = 1

    def emit(op: int, *args: str) -> int:
        idx = len(ops)
        ops.append((op, [st.intern(str(a)) for a in args]))
        return idx

    def tr_dial(src_raw: str) -> str:
        key = unescape_rpy(src_raw)
        if key in dial_map:
            return dial_map[key]
        # Try trimmed/normalized lookup
        k2 = key.strip()
        if k2 in dial_map:
            return dial_map[k2]
        out = clean_text(key)
        if any("\u0400" <= ch <= "\u04ff" for ch in out):
            stats["untranslated"] += 1
        return out

    def tr_choice(src_raw: str) -> str:
        key = unescape_rpy(src_raw)
        if key in str_map:
            return str_map[key]
        if key in dial_map:
            return dial_map[key]
        out = clean_text(key)
        if any("\u0400" <= ch <= "\u04ff" for ch in out):
            stats["untranslated"] += 1
        return out

    def emit_bend_inc() -> None:
        # Unary counter: flags 10 -> 11 -> 12 (bend_points = 1, 2, 3+)
        # if flag 11 -> set 12
        j1 = emit(OP_IF, "ChkFlagOn(11)", "0")
        emit(OP_ON_FLAG, "12")
        ops[j1] = (OP_IF, [st.intern("ChkFlagOn(11)"), st.intern(str(len(ops)))])
        # if flag 10 -> set 11
        j2 = emit(OP_IF, "ChkFlagOn(10)", "0")
        emit(OP_ON_FLAG, "11")
        ops[j2] = (OP_IF, [st.intern("ChkFlagOn(10)"), st.intern(str(len(ops)))])
        emit(OP_ON_FLAG, "10")

    def parse_block(i: int, min_indent: int) -> int:
        nonlocal hitret_id
        while i < len(body_lines):
            ind, s = body_lines[i]
            if ind < min_indent:
                return i

            # Skip Ren'Py input prompts & setup noise — handled cleanly per label below.
            if s.startswith(("show kaf", "hide kaf", "show nkt", "hide nkt", "show ctrl", "hide ctrl", "call screen")):
                i += 1
                continue
            if "renpy.pause" in s or "renpy.quit" in s or s.startswith(("return", "pass")):
                if s.startswith("return") and label == "end":
                    emit(OP_STOP_BGM, "1200")
                    emit(OP_BLACKOUT, "900")
                    emit(OP_TEXT, "", "", "-- FIN --" if lang == "spanish" else "-- THE END --")
                    emit(OP_HITRET, "9999")
                i += 1
                continue

            # $ bend_points += 1
            if "bend_points += 1" in s:
                emit_bend_inc()
                i += 1
                continue
            if s.startswith("$ "):
                i += 1
                continue

            # menu:
            if s == "menu:":
                i += 1
                if i >= len(body_lines) or body_lines[i][0] <= ind:
                    continue
                item_indent = body_lines[i][0]
                choices: List[Tuple[str, List[Tuple[int, str]]]] = []
                while i < len(body_lines) and body_lines[i][0] >= item_indent:
                    ci, cs = body_lines[i]
                    if ci == item_indent:
                        mc = re.match(r'^"((?:\\.|[^"\\])*)"\s*:\s*$', cs)
                        if mc:
                            c_text = tr_choice(mc.group(1))
                            i += 1
                            sub: List[Tuple[int, str]] = []
                            while i < len(body_lines) and body_lines[i][0] > item_indent:
                                sub.append(body_lines[i])
                                i += 1
                            choices.append((c_text, sub))
                            continue
                    i += 1
                if choices:
                    for c_text, _ in choices:
                        emit(OP_ADD_SELECT, c_text, "")
                    emit(OP_START_SELECT)
                    stats["choices"] += len(choices)
                    end_jumps: List[int] = []
                    for k, (_c_text, sub) in enumerate(choices, 1):
                        if_pc = emit(OP_IF, f"ChkSelect({k})", "0")
                        compile_sublist(sub)
                        if k < len(choices):
                            end_jumps.append(emit(OP_JUMP, "0"))
                        ops[if_pc] = (OP_IF, [st.intern(f"ChkSelect({k})"), st.intern(str(len(ops)))])
                    end_pc = len(ops)
                    for ej in end_jumps:
                        ops[ej] = (OP_JUMP, [st.intern(str(end_pc))])
                continue

            # if bend_points > 2:
            if s.startswith("if bend_points > 2:"):
                i += 1
                sub_true: List[Tuple[int, str]] = []
                while i < len(body_lines) and body_lines[i][0] > ind:
                    sub_true.append(body_lines[i])
                    i += 1
                sub_false: List[Tuple[int, str]] = []
                if i < len(body_lines) and body_lines[i][0] == ind and body_lines[i][1].startswith("else:"):
                    i += 1
                    while i < len(body_lines) and body_lines[i][0] > ind:
                        sub_false.append(body_lines[i])
                        i += 1
                if_pc = emit(OP_IF, "ChkFlagOn(12)", "0")
                compile_sublist(sub_true)
                if sub_false:
                    ej = emit(OP_JUMP, "0")
                    ops[if_pc] = (OP_IF, [st.intern("ChkFlagOn(12)"), st.intern(str(len(ops)))])
                    compile_sublist(sub_false)
                    ops[ej] = (OP_JUMP, [st.intern(str(len(ops)))])
                else:
                    ops[if_pc] = (OP_IF, [st.intern("ChkFlagOn(12)"), st.intern(str(len(ops)))])
                continue

            # Other if/elif/else blocks (e.g. badend == 1/2 in start/end) — skip alternate replay blocks cleanly.
            if s.startswith(("if ", "elif ", "else:")):
                i += 1
                while i < len(body_lines) and body_lines[i][0] > ind:
                    i += 1
                continue

            # jump <label>
            mj = re.match(r"^jump\s+([A-Za-z0-9_]+)", s)
            if mj:
                tgt = mj.group(1).lower()
                if tgt in known_labels:
                    emit(OP_CHANGE, tgt)
                i += 1
                continue

            # show / hide / scene
            ms = re.match(r"^(show|scene)\s+([A-Za-z0-9_]+)(.*)$", s)
            if ms:
                img = ms.group(2).lower()
                rest = ms.group(3).lower()
                if img in BG_IMAGES:
                    emit(OP_CG, img)
                    stats["bgs"] += 1
                elif img in OVERLAY_IMAGES:
                    emit(OP_CHAR, img, "0", "0", "1")
                    stats["chars"] += 1
                if "shake" in rest:
                    emit(OP_SHAKE, "8", "420")
                i += 1
                continue
            mh = re.match(r"^hide\s+([A-Za-z0-9_]+)", s)
            if mh:
                img = mh.group(1).lower()
                if img in BG_IMAGES:
                    emit(OP_CLEAR_CHAR, "")
                    emit(OP_BLACKOUT, "350")
                elif img in OVERLAY_IMAGES:
                    emit(OP_CLEAR_CHAR, img)
                i += 1
                continue

            # Audio
            mm = re.match(r'^play\s+music\s+"([^"]+)"', s)
            if mm:
                emit(OP_BGM, _audio_stem(mm.group(1)), "400")
                stats["bgm"] += 1
                i += 1
                continue
            msd = re.match(r'^play\s+sounds?_m?\s+"([^"]+)"', s)
            if msd:
                emit(OP_SE, _audio_stem(msd.group(1)), "0")
                stats["se"] += 1
                i += 1
                continue
            if s.startswith("stop music"):
                emit(OP_STOP_BGM, "500")
                i += 1
                continue
            if s.startswith("stop sound"):
                emit(OP_STOP_SE)
                i += 1
                continue

            # Dialogue: gg "...", ei "...", n "...", or "..."
            md = re.match(r'^(gg|ei|n)\s*"((?:\\.|[^"\\])*)"', s)
            if md:
                who_tag, txt_raw = md.group(1), md.group(2)
                speaker = ""
                if who_tag == "gg":
                    speaker = "Girl" if lang != "spanish" else "Chica"
                elif who_tag == "ei":
                    speaker = "???"
                txt = tr_dial(txt_raw)
                if txt:
                    # Subtle iconic text-blip sound cue!
                    emit(OP_TEXT, speaker, "", txt)
                    emit(OP_HITRET, str(hitret_id))
                    hitret_id += 1
                    stats["lines"] += 1
                i += 1
                continue

            mq = re.match(r'^"((?:\\.|[^"\\])*)"', s)
            if mq:
                txt = tr_dial(mq.group(1))
                if txt:
                    emit(OP_TEXT, "", "", txt)
                    emit(OP_HITRET, str(hitret_id))
                    hitret_id += 1
                    stats["lines"] += 1
                i += 1
                continue

            i += 1
        return i

    def compile_sublist(sub: List[Tuple[int, str]]) -> None:
        nonlocal body_lines
        if not sub:
            return
        saved = body_lines
        body_lines = sub
        parse_block(0, sub[0][0])
        body_lines = saved

    # Special PSP-native handling for the 3 renpy.input() scenes (no keyboard on PSP!)
    if label == "d1":
        q = "¿Entiendes lo que estoy diciendo?" if lang == "spanish" else "Do you understand what I'm saying?"
        y_lbl = "Sí" if lang == "spanish" else "Yes"
        n_lbl = "No"
        emit(OP_TEXT, "", "", q)
        emit(OP_HITRET, "1")
        emit(OP_ADD_SELECT, y_lbl, "")
        emit(OP_ADD_SELECT, n_lbl, "")
        emit(OP_START_SELECT)
        if_pc = emit(OP_IF, "ChkSelect(1)", "0")
        emit(OP_TEXT, "Girl" if lang != "spanish" else "Chica", "", '"..."' if lang != "spanish" else '"..."')
        emit(OP_HITRET, "2")
        emit(OP_CHANGE, "ch12")
        ops[if_pc] = (OP_IF, [st.intern("ChkSelect(1)"), st.intern(str(len(ops)))])
        emit(OP_TEXT, "Girl" if lang != "spanish" else "Chica", "",
             '"No importa. De todos modos ya estamos llegando."' if lang == "spanish" else '"Never mind. We\'re almost there anyway."')
        emit(OP_HITRET, "3")
        emit(OP_CHANGE, "ch12")
        stats["lines"] += 3
        stats["choices"] += 2
        return ops, st, stats

    if label == "what":
        q = "¿Lo prometes?" if lang == "spanish" else "Do you promise?"
        emit(OP_TEXT, "", "", q)
        emit(OP_HITRET, "1")
        emit(OP_ADD_SELECT, "Sí" if lang == "spanish" else "Yes", "")
        emit(OP_ADD_SELECT, "No", "")
        emit(OP_ADD_SELECT, "¿Qué pasó?" if lang == "spanish" else "What happened?", "")
        emit(OP_START_SELECT)
        if1 = emit(OP_IF, "ChkSelect(1)", "0")
        emit(OP_CHANGE, "sui")
        ops[if1] = (OP_IF, [st.intern("ChkSelect(1)"), st.intern(str(len(ops)))])
        if2 = emit(OP_IF, "ChkSelect(2)", "0")
        emit(OP_CHANGE, "sui")
        ops[if2] = (OP_IF, [st.intern("ChkSelect(2)"), st.intern(str(len(ops)))])
        emit(OP_CHANGE, "body")
        stats["lines"] += 1
        stats["choices"] += 3
        return ops, st, stats

    if label == "body":
        q = "¿Qué ves?" if lang == "spanish" else "What do you see?"
        emit(OP_TEXT, "", "", q)
        emit(OP_HITRET, "1")
        emit(OP_ADD_SELECT, "Un cadáver" if lang == "spanish" else "Corpse", "")
        emit(OP_ADD_SELECT, "Un cuerpo" if lang == "spanish" else "Body", "")
        emit(OP_ADD_SELECT, "...", "")
        emit(OP_START_SELECT)
        if1 = emit(OP_IF, "ChkSelect(3)", "0")
        emit(OP_TEXT, "", "", "¿Segura?.." if lang == "spanish" else "Are you sure?..")
        emit(OP_HITRET, "2")
        ej = emit(OP_JUMP, "0")
        ops[if1] = (OP_IF, [st.intern("ChkSelect(3)"), st.intern(str(len(ops)))])
        emit(OP_TEXT, "", "", "Correcto." if lang == "spanish" else "Correct.")
        emit(OP_HITRET, "3")
        ops[ej] = (OP_JUMP, [st.intern(str(len(ops)))])
        stats["lines"] += 3
        stats["choices"] += 3
        # Now compile the entire climax ending starting right after the input prompt (line 14+)!
        rest_start = 0
        for idx_k, (_ind, stxt) in enumerate(body_lines):
            if stxt.startswith("n\"Это мой папа") or "мой папа" in stxt:
                rest_start = idx_k
                break
        if rest_start > 0:
            compile_sublist(body_lines[rest_start:])
        # True ending (Achievement02_Milk1) returns cleanly instead of falling into bad ending `end`.
        emit(OP_STOP_BGM, "1200")
        emit(OP_CLEAR_CHAR, "")
        emit(OP_BLACKOUT, "900")
        emit(OP_TEXT, "", "", "-- FIN --" if lang == "spanish" else "-- THE END --")
        emit(OP_HITRET, "9999")
        stats["lines"] += 1
        return ops, st, stats

    if label == "end":
        emit(OP_CLEAR_CHAR, "")
        emit(OP_CG, "gg1")
        emit(OP_BGM, "9", "400")
        emit(OP_TEXT, "", "", "Parece que 'Tú' no me estás ayudando en absoluto..." if lang == "spanish"
             else "Looks like 'You' aren't helping me at all...")
        emit(OP_HITRET, "1")
        emit(OP_TEXT, "", "", "Bien, la próxima vez probaré algo diferente." if lang == "spanish"
             else "Alright, I'll try something else next time.")
        emit(OP_HITRET, "2")
        emit(OP_STOP_BGM, "1200")
        emit(OP_CLEAR_CHAR, "")
        emit(OP_BLACKOUT, "900")
        emit(OP_TEXT, "", "", "-- FIN --" if lang == "spanish" else "-- THE END --")
        emit(OP_HITRET, "9999")
        stats["lines"] += 3
        stats["chars"] += 1
        stats["bgm"] += 1
        return ops, st, stats

    # Normal label compilation
    if body_lines:
        parse_block(0, body_lines[0][0])

    # Fall-through to next label if no explicit jump was emitted at the tail.
    if next_fallback and (not ops or ops[-1][0] not in (OP_CHANGE, OP_JUMP)):
        if label != "end":
            emit(OP_CHANGE, next_fallback)

    return ops, st, stats
