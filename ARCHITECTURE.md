# Architecture — Luminous Milk

Luminous Milk is a native C++17 / SDL2 visual novel runtime built for **PSP (`480×272`)**, with desktop builds for Linux and Windows. It contains **no copyrighted game assets**; the Python toolchain converts a user's legal PC copy of *Milk inside a bag of milk inside a bag of milk* (Ren'Py `RPA-3.0`, EN/ES) into PSP-ready files.

## Directory Layout

```text
src/
  main.cpp             Entry point, screen state machine, input mapping, crash logger
  vn_engine.hpp/.cpp   Bytecode VM (.lrvn), rendering, backlog, rollback, save/load
  pak_archive.hpp/.cpp Zero-copy LRPK archive reader
  music_player.hpp/.cpp Custom Luminous Milk BGM/SFX player UI
  museum.hpp/.cpp      CG gallery and personal collection export
  soft_ui.hpp/.cpp     Custom anti-aliased UI primitives and embedded font text renderer
  theme.hpp/.cpp       Custom themes and PC Original textbox style
  fonts_embedded.h     Generated bitmap font data (do not edit manually)
  logo_data.h          Generated logo image data (do not edit manually)
  font8x8.h            Tiny fallback debug font

tools/
  rpa_extract.py       Extracts Ren'Py RPA-3.0 archives from the PC install
  rpy_compile.py       Compiles Ren'Py scripts (EN/ES) into compact .lrvn bytecode
  build_milk_data.py   End-to-end conversion orchestrator
  setup_gui.py         Desktop GUI launcher/installer & PSP troubleshooter
```

## Runtime Data Formats

- **`.lrvn` (Luminous VN bytecode):** Shared little-endian instruction stream parsed by `VnEngine`, including choice restoration across save/load (`OP_ADD_SELECT` / `OP_START_SELECT`).

## Code Style & Conventions

- C++ formatting follows `.clang-format` (LLVM base, 4-space indent, 110-column limit, no single-line `if` statements or loops).
- Run `clang-format -i src/*.cpp src/*.hpp` after editing C++ files.
- Do not format generated headers (`fonts_embedded.h`, `logo_data.h`).

## Building

- **PSP (`EBOOT.PBP`):** Built via `pspdev` / CMake.
- **Desktop (Linux/Windows):** Built via standard CMake with SDL2, SDL2_image, SDL2_mixer, vorbisfile, and zlib.
- **CI:** `.github/workflows/build.yml` produces release binaries on tags.
