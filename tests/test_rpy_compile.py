"""Unit tests for the Ren'Py RPY -> LRVN compiler."""

from __future__ import annotations

import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import rpy_compile


class TestRpyCompile(unittest.TestCase):
    def test_unescape_and_audio_stem(self) -> None:
        self.assertEqual(rpy_compile.unescape_rpy(r'Hello \"world\"'), 'Hello "world"')
        self.assertEqual(rpy_compile._audio_stem("audio/bgm01.ogg"), "bgm01")

    def test_encode_lrvn_roundtrip(self) -> None:
        st = rpy_compile.StrTab()
        ops = [(1, [st.intern(""), st.intern(""), st.intern("Test line.")])]
        blob = rpy_compile.encode_lrvn(ops, st)
        magic, ver, op_count, _ = struct.unpack_from("<4sIII", blob, 0)
        self.assertEqual(magic, b"LRVN")
        self.assertEqual(ver, 1)
        self.assertEqual(op_count, 1)


if __name__ == "__main__":
    unittest.main()
