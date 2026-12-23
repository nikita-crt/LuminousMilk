<div align="center">
  <img src="docs/assets/luminous-milk.png" width="160" alt="Luminous Milk logo — magenta void bunny">

  # Luminous Milk

  **Bring your legal PC copy of *Milk inside a bag of milk inside a bag of milk* to PlayStation Portable (PSP), PPSSPP, Windows, and Linux.**

  Built on the **Luminous Rabbit** C++/SDL2 visual novel runtime — **pure Python Ren'Py `RPA-3.0` converter** with **`English` & `Español` language support**, bundled `ffmpeg` (`imageio-ffmpeg`), and zero copyrighted game assets included.
</div>

---

## Screenshots

| Home Menu | Route Flowchart |
| :---: | :---: |
| ![Home Menu](docs/screenshots/home-menu.png) | ![Route Flowchart](docs/screenshots/flowchart.png) |
| **Gameplay** | **Choices** |
| ![Gameplay](docs/screenshots/gameplay-milk.png) | ![Choices](docs/screenshots/choice-milk.png) |
| **Scripts & RPA-3.0 Tech** | **Stats Summary** |
| ![Scripts Room](docs/screenshots/room-scripts.png) | ![Stats Room](docs/screenshots/room-stats.png) |

---

## What is this?

*Milk inside a bag of milk inside a bag of milk* runs on **Ren'Py** with an unencrypted `game/archive.rpa` (`RPA-3.0`) archive (`159 MB`). **Luminous Milk** extracts and compiles your local PC copy into a compact **`~35 MB`** PSP/PC-ready pack in **under a second**:

- **23 story scenes** compiled directly from `bad.rpy` → `scripts/*.lrvn` (`264` lines, `87` choices, nested `if`/`elif`/`else`/`jump`, `bend_points` flags, PSP-native choice menus replacing the 3 `renpy.input()` prompts, full `body` climax, and closing `end` scene)
- **English & Español out of the box** — pick your preferred language right in the installer (or pass `--lang english` / `--lang spanish` on CLI)
- **16 backgrounds & 7 overlays** framed cleanly in crisp `4:3` centered on pure black `480×272`
- **14 BGM & 8 SFX tracks** converted cleanly to `.ogg` (using bundled `imageio-ffmpeg` — no manual `ffmpeg` install needed!)
- **Milk Void** default dark black-and-magenta UI aesthetic tuned for the game (with optional light theme in Settings)
- Full engine features: **36 save slots**, backlog, auto-mode, skip mode, CG gallery & wallpaper export, **Milk Soundtrack Player** & WAV export, control remapping, and crash logging.
- Includes the **`SDL_mutex` audio-thread race fix** inherited from *Luminous Song* v0.1.1 / *Luminous Rabbits* v0.1.2.

## Quick Setup (GUI Installer)

Download the latest release from [GitHub Releases](https://github.com/nikita-crt/LuminousMilk/releases):

- **Windows:** extract `LuminousMilk-Windows-and-PSP.zip` and run **`LuminousMilkSetup.exe`** (`LuminousMilk.exe` and `EBOOT.PBP` included!).
- **Linux:** download **`LuminousMilkSetup-x86_64.AppImage`**, mark it executable (`chmod +x LuminousMilkSetup-x86_64.AppImage`), and launch it. *(Zero extra runtimes or manual `ffmpeg` install required!)*
- **PSP / PPSSPP:** select your **Milk inside a bag of milk** PC folder (containing `game/archive.rpa`), choose **`English`** or **`Español`**, click **Detect PSP** (auto-targets `PSP/GAME/LuminousMilk`), and click **Convert & Prepare**.

## Building from Source

### Native Linux (for testing)

```bash
mkdir -p build
g++ -std=c++17 -O2 -Wall -Wextra -Isrc \
  src/main.cpp src/museum.cpp src/music_player.cpp src/pak_archive.cpp \
  src/soft_ui.cpp src/theme.cpp src/vn_engine.cpp \
  $(pkg-config --cflags --libs sdl2 SDL2_ttf SDL2_image SDL2_mixer vorbisfile vorbis ogg) \
  -lz -pthread -lm -o build/LuminousMilk
```

### Converting Your Legal Copy (CLI)

```bash
python3 tools/build_milk_data.py \
  --game-dir "/path/to/Milk inside a bag of milk inside a bag of milk" \
  --work "/path/to/work_dir" \
  --lang english   # or: spanish
```

Copy `build/LuminousMilk` (or `EBOOT.PBP` on PSP) alongside `psp_data/` renamed to `data/`. On PSP, place both in `ms0:/PSP/GAME/LuminousMilk/`.

## Credits & Licenses

- **Luminous Milk** runtime, `rpa_extract.py`, `rpy_compile.py`, `build_milk_data.py`, and installer: **MIT License** (`LICENSE`).
- Uses `imageio-ffmpeg` solely to transcode user-owned MP3/WAV audio into `.ogg` at conversion time.
- No game assets, scripts, audio, or patches are stored in this repository.
