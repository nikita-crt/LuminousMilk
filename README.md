<div align="center">

<img src="docs/assets/luminous-milk.png" alt="Luminous Milk logo" width="160">

# Luminous Milk

Bring your legal PC copy of **Milk inside a bag of milk** (Ren'Py `RPA-3.0`) to **PSP**, **PPSSPP**, **Windows**, and **Linux**.

![Platform](https://img.shields.io/badge/platform-PSP%20%7C%20PPSSPP%20%7C%20Windows%20%7C%20Linux-informational)
![Engine](https://img.shields.io/badge/engine-C%2B%2B17%20%2F%20SDL2-00599C)
![Version](https://img.shields.io/badge/version-v0.1.23-blue)
![Assets](https://img.shields.io/badge/game%20files-not%20included-green)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

</div>

> [!CAUTION]
> **Sensitive Content Warning (Mental Health)**
>
> *Milk inside a bag of milk inside a bag of milk* is a **non-explicit** psychological visual novel depicting **severe anxiety, psychosis, intrusive thoughts, mental distress**, and stark high-contrast magenta/black visuals.
>
**Supported PC version:** *Milk inside a bag of milk inside a bag of milk* — PC Steam / itch.io Windows edition (Ren'Py `RPA-3.0`).

> This repository contains **ZERO copyrighted, NSFW, or explicit game content** — only original MIT-licensed engine code, conversion tools, open-source fonts, documentation, and original branding. You must supply your own legally obtained PC copy to build and run it.

---

## Screenshots

<p align="center">
  <img src="docs/screenshots/home-menu.png" width="48%" alt="Home Menu">
  <img src="docs/screenshots/flowchart.png" width="48%" alt="Route Flowchart">
</p>
<p align="center">
  <img src="docs/screenshots/gameplay-milk.png" width="48%" alt="Gameplay">
  <img src="docs/screenshots/choice-milk.png" width="48%" alt="Choices">
</p>

---

## Features & Specs

- **23 story scenes** compiled from `game/archive.rpa` (`bad.rpy` → `scripts/*.lrvn`, `265` lines, `87` choices)
- **English & Español** built in — pick your language right in the installer or via `--lang`
- **16 backgrounds & 7 overlays** framed cleanly in `4:3` on pure black `480×272`
- **14 BGM & 8 SFX** transcoded via bundled `imageio-ffmpeg` (`~35 MB` total pack)
- **Themes:** *Milk Void* & *Milk Static* · **Milk Deck** Music Player · **PC Original** pitch-black magenta terminal text box · **36 save slots**

- **Converter:** Pure Python + bundled `imageio-ffmpeg` (zero Mono, converts in under 1 second)
- **Right-aligned XMB art:** `PIC1.PNG` (`480×272`) keeps the left side clear so the PSP XMB game icon never covers the title or logo.

## Quick Setup

Download the latest release from **[GitHub Releases](https://github.com/nikita-crt/LuminousMilk/releases/latest)**:

- **Windows:** extract `LuminousMilk-Windows-and-PSP.zip` and run **`LuminousMilkSetup.exe`** (includes PC player + `EBOOT.PBP`).
- **Linux:** download **`LuminousMilkSetup-x86_64.AppImage`**, run `chmod +x LuminousMilkSetup-x86_64.AppImage`, and launch it (bundles **`EBOOT.PBP`** inside!).
- **Update existing PSP install in one click:** use **[Luminous Hub](https://github.com/nikita-crt/LuminousHub/releases/latest)**.

### CLI Conversion

```bash
python3 tools/build_milk_data.py --game-dir "/path/to/Milk" --work "/path/to/work_dir" --lang english
```

---

## Luminous Series

| Project | Target | Themes | Latest |
| --- | --- | --- | --- |
| **[Luminous Rabbit](https://github.com/nikita-crt/LuminousRabbit)** | *Yosuga no Sora* (KiriKiri 2) | Sora Summer / Twilight Haruka | `v1.9.25` |
| **[Luminous Rabbits](https://github.com/nikita-crt/LuminousRabbits)** | *Haruka na Sora* (Entis GLS) | Sora Summer / Twilight Haruka | `v0.1.21` |
| **[Luminous Song](https://github.com/nikita-crt/LuminousSong)** | *Saya no Uta* (Nitroplus NPA) | Crimson Song / Saya Mist | `v0.1.21` |
| **[Luminous Milk](https://github.com/nikita-crt/LuminousMilk)** | *Milk inside a bag of milk* (Ren'Py) | Milk Void / Milk Static | `v0.1.17` |
| **[Luminous Prohibited](https://github.com/nikita-crt/LuminousProhibited)** | *euphoria* (YU-RIS v474) | Prohibited Slate / Clinical White | `v0.1.20` |
| **[Luminous Black](https://github.com/nikita-crt/LuminousBlack)** | *Bible Black* (ActiveSoft A98) | Obsidian Gold / Crimson Ritual | `v0.1.22` |
| **[Luminous Agape](https://github.com/nikita-crt/LuminousAgape)** | *Maggot Baits* (YU-RIS v481) | Agape Amber / Amber Parchment | `v0.1.21` |
| **[Luminous Dead](https://github.com/nikita-crt/LuminousDead)** | *Dead Days* (YU-RIS v500) | Dead Ash / Overcast Mist | `v0.1.21` |
| **[You Me and Luminous](https://github.com/nikita-crt/YouMeAndLuminous)** | *You and Me and Her* (Nitroplus NPK3) | Miyuki Rose / Sakura Daylight | `v0.3.7` |
| **[Luminous Muramasa](https://github.com/nikita-crt/LuminousMuramasa)** | *Full Metal Daemon Muramasa* (Nitroplus NPK3) | Forged Crimson / Ivory Washi | `v0.1.22` |
| **[Luminous Clown](https://github.com/nikita-crt/LuminousClown)** | *Gore Screaming Show* (Black Cyc GPK/SPT) | Carnival Crimson / Porcelain Big-Top | `v0.1.21` |
| **[Luminous Hub](https://github.com/nikita-crt/LuminousHub)** | All-in-one PSP `EBOOT.PBP` Updater | Detects PSP, update status & self-update | `v0.1.23` |

---

## License & Credits

MIT License (`LICENSE`). *Milk inside a bag of milk inside a bag of milk* is © Nikita Kryukov. MIT-licensed fan port.
