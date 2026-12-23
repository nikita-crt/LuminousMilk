#!/usr/bin/env python3
"""Pure-Python extractor for Ren'Py RPA-2.0 / RPA-3.0 archives (MIT License).

Reusable across Ren'Py visual novels (Milk inside a bag of milk, REFLEXIA, QUQ, YandereSister).
"""

from __future__ import annotations

import argparse
import pickle
import zlib
from pathlib import Path
from typing import Dict, List


class RpaArchive:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.key = 0
        self.index: Dict[str, list] = {}
        with path.open("rb") as f:
            hdr = f.readline().decode("ascii", errors="replace").strip()
            parts = hdr.split()
            if hdr.startswith("RPA-3.0"):
                offset = int(parts[1], 16)
                self.key = int(parts[2], 16)
            elif hdr.startswith("RPA-2.0"):
                offset = int(parts[1], 16)
                self.key = 0
            else:
                raise ValueError(f"{path}: unsupported RPA header {hdr!r}")
            f.seek(offset)
            self.index = pickle.loads(zlib.decompress(f.read()))

    def names(self) -> List[str]:
        return sorted(self.index.keys())

    def read(self, name: str) -> bytes:
        chunks = self.index[name]
        out = bytearray()
        with self.path.open("rb") as f:
            for item in chunks:
                eo = item[0] ^ self.key
                el = item[1] ^ self.key
                prefix = item[2] if len(item) >= 3 else b""
                if isinstance(prefix, str):
                    prefix = prefix.encode("latin1")
                if prefix:
                    out += prefix
                f.seek(eo)
                out += f.read(el)
        return bytes(out)

    def extract_all(self, out_dir: Path) -> int:
        out_dir.mkdir(parents=True, exist_ok=True)
        for name in self.names():
            dst = out_dir / name.lstrip("/")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(self.read(name))
        return len(self.index)


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract Ren'Py RPA-2.0/3.0 archives.")
    ap.add_argument("rpa", type=Path)
    ap.add_argument("out_dir", type=Path)
    args = ap.parse_args()
    arc = RpaArchive(args.rpa)
    n = arc.extract_all(args.out_dir)
    print(f"Extracted {n} files from {args.rpa.name} -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
