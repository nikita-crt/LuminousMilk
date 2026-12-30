## v0.1.23

- **Authentic screen shakes (`src/vn_engine.hpp`, `src/vn_vm.cpp`, `src/vn_render.cpp`, `tools/rpy_compile.py`):** wired decaying deferred-clock `OP_SHAKE = 32` into the C++ engine and compiled all 24 `at shake` psychological horror cues in `bad.rpy` to real screen shakes instead of red flashes.
- **Authentic em-dash rendering (`src/vn_engine.cpp`):** `to_ascii_safe()` now preserves `U+2014`/`U+2015` (`—`) as true UTF-8 em-dashes.
- **Modular script rebuilder & sprite cap (`tools/build_milk_data.py`):** extracted `build_scripts()` for fast one-click script rebuilds in Luminous Hub (`v0.2.5+`) and capped `to_4x3_psp_char()` via `min(272/h, 480/w)`.
- **Upgrade tip:** Update **`EBOOT.PBP`** and optionally run **Rebuild Scripts** in Luminous Hub (`v0.2.5+`) to switch `at shake` cues to real screen shakes!

---

## v0.1.22

- **Deferred FX clocks & responsive transitions (`src/vn_engine.cpp`, `src/vn_vm.cpp`, `src/vn_render.cpp`):** defers `bg_fade`, `flash`, `camera`, `zoom`, `shake`, `char_fade`, `move_char`, and `trans_start` until the first rendered frame (`-1.f`/`-2.f`) so Memory Stick I/O never eats animations; pauses typewriter/Auto Mode during active transitions and lets Confirm (`X`) finish transitions immediately without skipping unread dialogue.
- **`SoftText` VRAM halving & `wrap_px` LRU cache (`src/soft_ui.hpp`, `src/soft_ui.cpp`):** renders pure-white glyph textures once and tints via hardware `SDL_SetTextureColorMod`/`AlphaMod` (cuts outlined/shadowed dialogue VRAM in half and stops fading alpha from thrashing cache), lowers PSP glyph cap to `48`, and caches the last 16 `wrap_px()` layouts to eliminate per-frame `TTF_SizeUTF8()` storms on 333 MHz MIPS.
- **Reduced Memory Stick FAT32 wear (`src/vn_vm.cpp`, `src/vn_render.cpp`):** raised periodic autosave interval from every `10` to every `25` lines (scenario transitions, choices, and pause/exit still save immediately).
- No script rebuild required — just update **`EBOOT.PBP`** (via Luminous Hub or GitHub Releases).
- Synced `kVersion` and `APP_VERSION` to **`0.1.22`**.

---

## v0.1.21

- **Instant memory-only Save/Load replay (`src/vn_engine.hpp`, `src/vn_engine.cpp`):** rewritten `load_state_file()` replays `0..saved.pc` in RAM with zero intermediate Memory Stick I/O, saves/restores `C <last_select>` (backward-compatible) for `OP_IF`/`OP_JUMP`, clears sprites on `OP_BLACKOUT`, and restores camera/tone state.
- **Deterministic sprite Z-order (`src/vn_engine.cpp`):** switched sprite sorting to `std::stable_sort`.
- No script rebuild required — just update **`EBOOT.PBP`** (via Luminous Hub or GitHub Releases).
- Synced `kVersion` and `APP_VERSION` to **`0.1.21`**.

---

## v0.1.20

- **Setup Launcher reliability & Windows/Linux polish (`tools/setup_gui.py`, `tools/setup_base.py`):**
  - Fixed Python 3 `NameError` closure bug in conversion error dialogs.
  - Fixed **Play on PC** inside Linux AppImages (auto-injects bundled `usr/lib/player` into `LD_LIBRARY_PATH`) and Windows `pc_bin` DLL lookup, plus checks for `data/scripts` before launch.
  - Enabled **Windows HiDPI awareness** (`SetProcessDpiAwareness`), safe Windows PSP drive detection (`GetLogicalDrives` + `GetDriveTypeW` + `SetErrorMode`, zero "No Disk" popups), silent `CREATE_NO_WINDOW` `ffmpeg` calls, window icon (`iconphoto`), cross-platform fonts (`Segoe UI` / `Noto Sans`), remembered source/output folders, and `--version` CLI flag.
- Synced `kVersion` and `APP_VERSION` to **`0.1.20`**.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.19

- **Performance optimization (`src/vn_engine.cpp`):** added early-return in `VnEngine::set_char()` when the same sprite is already active at the slot (eliminating redundant `IMG_Load()`, RGBA conversion, CPU pixel scans, and VRAM uploads) plus in-memory `s_bottom_pad_cache` per sprite stem.
- Synced `kVersion` and `APP_VERSION` to **`0.1.19`**.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.18

- **Fixed long-paragraph truncation & unbroken token overflow:** `SoftText::wrap_px()` now breaks long unbroken tokens safely (UTF-8), and the `Original` textbox wraps once before sizing, raises the line cap to `7`, and auto-expands height cleanly.
- Synced `kVersion` and `APP_VERSION` to **`0.1.18`**.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.17

- **Eliminated baked purple double-textbox frame:** `bg1`, `bg2`, `bg4`, `bg5`, `bg7`, `bg8`, and `bg11` in *Milk inside a bag of milk* contain the original Ren'Py textbox outline baked into `y=177..178` over pure black void. Masked `y >= 175` cleanly in `VnEngine::render()` for `bg*` backdrops (works on existing `psp_data/` installs immediately without leaving `gg1`/`mm1`/`mm2` affected).
- Synced `kVersion` and `APP_VERSION` to **`0.1.17`**.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.16

- **Fixed ghost double textbox bug:** filtered the original Ren'Py textbox sprite (`char/tb.png`) in `VnEngine::set_char()` so it never draws a second purple frame behind the active dialogue box.
- **Synced version strings:** `kVersion` (`0.1.8` → **`0.1.16`**) and `APP_VERSION` (`0.1.15` → **`0.1.16`**), and removed the unused `has_voices` compiler warning in `src/main.cpp`.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.15

- Fixed Windows self-updater asset lookup to download and extract `<Game>-Windows-and-PSP.zip` (replacing `<Game>Setup.exe` + `EBOOT.PBP` in place and relaunching automatically).
- Synced launcher `APP_VERSION` to `0.1.15`.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.14

- Added Windows in-place self-updater to Setup launcher (downloads `.exe.new`, swaps via `.bat`, and relaunches automatically instead of only showing the GitHub URL).
- Synced launcher `APP_VERSION` to `0.1.14`.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.13

- Fixed the 1-frame Auto Mode text flicker when advancing to the next line.
- Added **`Auto: Wait for Voice`** option in Settings (`Display, Fonts & Audio`).

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

## v0.1.12

- Fixed `Display Font` override so dialogue fonts work independently of `GUI Font`.
- Dynamic `line_h` scaling and auto-sized choice hint pill for `480×272` PSP fit.

> **Note:** No copyrighted game files are included. Supply your own PC copy of the game.

---

# Luminous Milk Release Notes

## v0.1.5

### Improved
- **Custom Music & SFX player:** replaced the inherited summer landscape with a bespoke themed deck, horizon, orb glow, status pill, and footer for this port.
- **Right-aligned XMB `PIC1.PNG`:** moved all title text, divider, and bunny art to the right so the PSP XMB game icon never covers them.
- **Authentic `PC Original` text box:** replaced *Yosuga no Sora*'s sky-blue strip with a game-accurate **pitch-black terminal magenta** dialogue box (selectable under **Display & Fonts → Style → PC Original**).
- **Custom theme pair:** replaced *Sora Summer* with **Milk Void / Milk Static** themes and matching live backgrounds.

---

## v0.1.4

### Improved
- **Dynamic word-wrapping choice cards**: synced Milk's auto-wrapping `render_choices()` layout (preserving each game's signature dark palette).
- **Exact choice save/load**: saving right on a decision (`OP_START_SELECT`) now restores the exact choice menu and flags on reload.
- **UTF-8 / Latin-1 polish**: synced `utf8_snap_len()` typewriter clipping and printable Latin-1 support across all 6 Luminous engines.
- **Theme-matched backlog & comment cleanup**: matched backlog cards to each game's palette and cleaned up legacy template comments.

---

## v0.1.3

### Fixed
- **Exact save/load restoration**: `load_state_file()` now stops replay before `OP_TEXT` and restores exact saved line & PC (`SAVE_LOAD=1`).
- **Setup GUI PSP-label routing**: fixed `resolve_install_target()` so drives labeled `PSP` always install into `PSP/GAME/LuminousMilk/`.
- **AppImage parity**: `LuminousMilkSetup-x86_64.AppImage` now bundles `EBOOT.PBP` inside `usr/bin/EBOOT.PBP`.
- **UI & Docs consistency**: fixed status text (no bogus missing-voice / 3-ending copy) and save slot count (36).

---

## v0.1.2

### Added

- **Unified *Luminous Series* PSP XMB art:** upgraded `PIC1.PNG` (`480×272`) and `ICON0.PNG` (`144×80`) with the matching **Luminous Series** layout, **Milk Void** black/magenta palette, title, radial halos, and magenta void bunny mascot.

---

## v0.1.1

Major QA bugfix release covering **English & Spanish** gameplay, branching logic, long choice wrapping, and exact save/load restoration.

### Fixed

- **Shifted jump targets across 21/23 scenes (`build_milk_data.py`):** prepending `DEFAULT_BG` at index `0` now shifts every internal `OP_IF` / `OP_JUMP` PC target by `+1`, fixing 100+ choice and `bend_points` jumps.
- **Full Spanish UTF-8 accent support (`vn_engine.cpp`):** `to_ascii_safe()` now preserves printable Latin-1 characters (`á é í ó ú ñ ü ¿ ¡ Á É Í Ó Ú Ñ Ü`) instead of replacing them with `?`, verified cleanly across all 4 embedded fonts.
- **UTF-8 typewriter boundary snap (`vn_engine.cpp`):** added `utf8_snap_len()` so multi-byte accented characters never slice mid-character during reveal.
- **True ending flow (`rpy_compile.py`, `vn_engine.hpp`):** `body` now ends cleanly on `-- THE END --` / `-- FIN --` instead of falling through into the bad ending (`end`). Restored Spanish accents & `¿` in handcrafted `d1`, `what`, `body`, and `end` strings, and updated `kTotalScriptLines` to `265`.
- **Auto-wrapping long choice cards (`vn_engine.cpp`):** choices up to 186 chars (17 EN / 15 ES) now wrap cleanly across up to 4–5 centered lines inside `444 px` Milk Void cards instead of overflowing off the `480 px` PSP screen.
- **Exact save/load state restoration (`vn_engine.cpp`):** removed unconditional `OP_ON_FLAG` replay during `load_state_file()` (which silently inflated `bend_points` to `3` on reload) and restored the exact `OP_TEXT` dialogue line when loading a save made on dialogue.
- **Headless CLI support (`setup_gui.py`):** moved `tkinter` imports inside `launch_gui()` so `--game-dir` / `--out` / `--lang` CLI mode works even on Linux systems without `libtk`.

### Verified (EN + ES QA)

- **23 / 23 scenes** verified in both English and Spanish (`0` bytecode jump errors, `0` corrupted `?` accents, `body` true ending stops cleanly, `ch4`/`ch6` with `bend_points = 3` reach `end`).
- **Save / Load slot 1** exact round-trip verified (scenario, PC, line, `flag 10`, and continuation into `ch2`).
- **Visual checks:** Spanish accents and longest wrapped choices (`179`-char `die` submenu) verified pixel-clean at `480×272`.
- **Museum / Gallery & setup CLI:** `16` BGs, `7` overlays, `14` BGM, `8` SFX, `23` scripts, PSP auto-routing, `diagnose_install`, and `ffmpeg` detection all pass.

---

## v0.1.0

First public release of **Luminous Milk** — bring your legal PC copy of *Milk inside a bag of milk inside a bag of milk* (Ren'Py `RPA-3.0`) to **PSP**, **PPSSPP**, **Windows**, and **Linux** with zero copyrighted assets included.

### Added

- **Pure-Python Ren'Py `RPA-3.0` pipeline (`rpa_extract.py`, `rpy_compile.py`, `build_milk_data.py`):**
  - Extracts `game/archive.rpa` (`159 MB`) and builds a compact **`~35 MB`** PSP/PC-ready `data/` pack in **under 1 second**.
  - Compiles all **23 story scenes** (`264` lines, `87` choices) including nested `if`/`elif`/`else`/`jump`, `bend_points` flags, PSP-native choice menus replacing the 3 `renpy.input()` prompts (`d1`, `what`, `body`), the full `body` climax, and the closing `end` scene.
  - Built-in **`English` & `Español` language selector** using the game's official translation tables (`tl/english/bad.rpy` & `tl/spanish/bad.rpy`).
  - Converts **`16` backgrounds** & **`7` overlays** in crisp `4:3` centered on pure black `480×272`, plus **`14` BGM & `8` SFX** tracks to `.ogg` (using bundled `imageio-ffmpeg`).
  - Clean `DEFAULT_BG` assignment so jumping directly from the Flowchart always shows artwork immediately.
- **Milk Void aesthetic & branding:**
  - Deep black-and-magenta **Milk Void** default theme with electric magenta borders, blush text, soft halo, drifting spores, and matching text box & choice cards.
  - Custom magenta void bunny crest, `ICON0.PNG`, and `PIC1.PNG`.
  - 3-column Flowchart (*Part I*, *The Loop*, *Climax & End*).
- **GUI installers for Windows & Linux:**
  - **`LuminousMilk-Windows-and-PSP.zip`**: `LuminousMilkSetup.exe`, `LuminousMilk.exe` PC player, and PSP `EBOOT.PBP`.
  - **`LuminousMilkSetup-x86_64.AppImage`**: self-contained Linux GUI installer + bundled `LuminousMilk` PC player and bundled `ffmpeg` via `imageio-ffmpeg`.
  - Both installers include **English / Español** selection, **PSP auto-detection** (`PSP/GAME/LuminousMilk`), **Check Install** troubleshooter, **Play on PC**, and **Check Updates**.
- **Engine stability:**
  - Includes the `SDL_mutex` voice-thread safety fix and exact `kTotalScriptLines = 264`.
  - Verified full 23-scene headless QA: `0` crashes, `0` failed loads, `0` flowchart jump failures, `untranslated=0`.
