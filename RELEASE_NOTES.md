# Luminous Milk Release Notes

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
