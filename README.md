<p align="center"><img src="data/dev.madky.Umbral.svg" width="112" alt="Umbral icon"></p>

# 閾 Umbral

[![tests](https://github.com/madkyp/umbral-project/actions/workflows/tests.yml/badge.svg)](https://github.com/madkyp/umbral-project/actions/workflows/tests.yml)
![Version 0.19.0](https://img.shields.io/badge/version-0.19.0-informational)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)
![Arch / CachyOS](https://img.shields.io/badge/Arch%20%2F%20CachyOS-Hyprland-1793d1)
![GTK4 + libadwaita](https://img.shields.io/badge/GTK4-libadwaita-4a86cf)
![umu + Proton](https://img.shields.io/badge/umu-Proton-b9a3e3)
[![Works with Gaming Deck](https://img.shields.io/badge/works%20with-Gaming%20Deck-5eead4)](https://github.com/madkyp/gaming-deck)

**Umbral is a GTK4 and libadwaita game launcher for Arch Linux and CachyOS.** Bring Battle.net games, Windows programs, ScummVM adventures and console games into one searchable collection.

![Umbral 0.19.0 showing recent games, favorites and the cover grid](screenshots/library.png)

[Installation](#install-umbral) · [Screenshots](#gallery) · [Usage](#using-umbral)

Umbral installs the official Battle.net client in a dedicated Proton prefix or imports an existing one from tools such as Faugus or Lutris. It detects installed games and checks for updates before launching. When your build is current, you can start the game directly without opening Battle.net.

> *Umbral* is Spanish for *threshold*: the doorway between your Linux desktop and your Windows games.

> 🤝 **Works with [Gaming Deck](https://github.com/madkyp/gaming-deck)** — the author's per-game profiles, shaders and gaming status app for Arch / Hyprland. Install both and Gaming Deck adds shaders, an in-game temperature line and a CPU scheduler to Umbral's games. See [Gaming Deck compatibility](#-gaming-deck-compatibility).

> ⚠️ **Alpha version.** Umbral works end to end on the author's machine (CachyOS + Hyprland + NVIDIA), but it is young software: expect rough edges and please report what breaks.

> 🤖 **This project was built with the help of AI.** See the [disclaimer](#-disclaimer) below.

---

## ✨ Features

### 🎮 Battle.net, set up for you
- **Guided installer**: creates a Proton prefix, downloads the **official** installer from `battle.net` (HTTPS origin, size and PE header checked) and runs it. Battle.net then installs and updates your games — Umbral never downloads games itself.
- **Import an existing prefix** (e.g. `~/Faugus/battlenet`) without copying or modifying it, keeping the **same Proton that created it** so it isn't upgraded by accident.
- Ships with the environment that makes Battle.net work today: `WINE_SIMULATE_WRITECOPY=1` (no more blank window) and XWayland.
- **Repair menu**: clear the client cache, reset the Agent (*"went to sleep"* error), re-run the installer, optional `winetricks` dependencies, `wineserver -k`, recreate the prefix **keeping your games**, restore a prefix backup.

Prefix backups exclude game directories under Program Files and the shader cache. Umbral checks that it can read the archive before rotating older copies. Keep separate backups of your games and saves.

### ▶️ One-click Play, with an update check
When you press **Play** on a Blizzard game:

| Situation | What Umbral does |
|---|---|
| Your build matches the one Blizzard publishes | Launches the game **directly** — Battle.net doesn't open and uses no RAM |
| A new version is out | Tells you (*"you have X, Y is available"*) and **updates it for you**: Umbral asks Battle.net's Agent for the patch with Battle.net **hidden** (see below). If that isn't possible it opens Battle.net so it can update |
| The version server can't be reached | Warns you and launches anyway |

The check compares the build in the game's `.build.info` with Blizzard's official version server (`https://<region>.version.battle.net/v2/products/<product>/versions`). In direct mode you sign in on the game's own login screen.

**Updates at a glance**: in the background (on start, every 15 minutes and when Battle.net closes) Umbral compares each installed Blizzard game with Blizzard's version server — read-only, without opening Battle.net — and the card shows *Update available* with an **Update game** button. While Battle.net downloads a patch, the card shows a **progress bar** under the button (*"Updating 42 % · 12.3 MB/s · 8 min"*) and a notification when the game is up to date. The progress comes from the Agent — the program that actually downloads for Battle.net — which Umbral finds on its local port with a `GET` request.

If Blizzard returns HTTP 404 for a product and region, Umbral pauses background checks for that pair for six hours. Pressing **Play** still checks on demand. Missing build identifiers produce an unknown status.

**Update from Umbral (experimental)** — also what **Play** does when a new version is out: Umbral opens Battle.net if it isn't running, asks its Agent to update that game — the same `POST /update` Battle.net sends when you press its button — shows the progress bar, and closes Battle.net afterwards if it was the one that opened it. The Agent can't be started on its own (its session key is handed to Battle.net through an internal channel, and with no client connected it shuts itself down after ~20 s), so Battle.net does run, but on **Hyprland** Umbral opens its window hidden in a special workspace (a runtime window rule, your config isn't touched) and you never see it. On other desktops its window appears for the duration of the update. It is only offered when a pending update was detected, and it is the only request Umbral ever sends to the Agent.

### 🪟 Open any Windows program without adding it
`umbral --run setup.exe` (or just `umbral setup.exe`, or **Open with → Umbral** in your file manager) runs a `.exe`, `.msi` or `.bat` in a shared *Programas sueltos* prefix, with no window and nothing added to your library. Umbral closes by itself when the program ends if it wasn't already open; errors come as desktop notifications.

### 🔄 Update Umbral from Umbral
**System → Umbral** checks GitHub for a newer version (on start and every 6 hours) and offers **Update to X**: it clones the repo to `~/.cache/umbral`, builds the package with `makepkg` as your user and installs it with `pkexec pacman -U` (the only step that asks for your password), then offers to restart. It replaces `git pull && makepkg -sif`. Only available when Umbral is installed as a package; needs `git` and `base-devel`.

### 📚 Unified library
**New in 0.19.0** · Use **Continue playing** to launch up to three recent titles. Select **All** and close the search box to bring that row back.

| To… | In the collection |
|---|---|
| Find a game | Press **Ctrl+F** and type part of a title. Search ignores case and accents. |
| Keep a favorite handy | Click the star on its cover, then select **Favorites**. Click the star again to remove it. |
| Browse a large library | Switch between the cover grid and compact list beside **ROMs folder**. Filter by platform or sort by name, recent activity or playtime. Umbral remembers the view, filter and sort order. |
| Diagnose a launch problem | Click the cover to check the file path, prefix and Proton runner or native engine. Open **View log** or **Settings** from the same panel. |

**Adding games**

- **Battle.net** — games installed from Battle.net appear by themselves (read from Battle.net's `product.db`, with a folder-scan fallback) and disappear when they are uninstalled or the prefix is deleted.
- **Other games and programs** — anything you add with **Add**:
  - `.exe` files, `.msi` installers (run through `msiexec`) and `.bat` scripts (through `cmd`).
  - Each one in its **own prefix** (recommended) or in the Battle.net one.
  - **Not everything goes through Wine** — Umbral identifies what you pick and proposes how to open it:
    - a **ScummVM** game (folder, or the `.exe` inside one) → ScummVM, which knows the exact edition (*"The Pink Panther: Passport to Peril (Windows/Spanish)"*);
    - a **PC CD/DVD** (`.iso`) → extracted to the games folder (no mounting, no sudo) and identified;
    - a **console ROM or disc image** → its emulator. The system is read from the image itself (`SYSTEM.CNF` on PlayStation discs, `PSP_GAME` on UMDs, the disc header on GameCube / Wii and Sega CD systems, CD vs DVD in `.chd`, `PARAM.SFO` in `.pbp`), not guessed from the extension:

      | System | Emulator (first installed wins) |
      |---|---|
      | NES · SNES · N64 · Mega Drive · Master System · Game Gear · PC Engine | ares (one install for all seven) · Mednafen / Mupen64Plus / BlastEm |
      | Game Boy / Color · GBA | mGBA |
      | DS · 3DS | melonDS · Azahar |
      | GameCube / Wii | Dolphin |
      | PS1 · PS2 · PSP | DuckStation · PCSX2 · PPSSPP |
      | Atari 2600 | Stella |
      | Mega CD · Saturn · Dreamcast | ares · Ymir / Mednafen · Flycast |
      | Arcade / Neo Geo · Atari 5200 / 800 | MAME |

      Saturn, Mega CD, Neo Geo and the Atari 5200/800 need their BIOS, set up in the emulator (not included). A `.chd` of a CD doesn't say which console it's for, so Umbral proposes PS1 and lets you pick Saturn or Mega CD instead; GD-ROM `.chd` files are recognised as Dreamcast. Arcade ROMs stay where they are, because MAME looks for the BIOS (`neogeo.zip`) next to them.

    - and a Windows `.exe` → Wine / Proton, as always.
  - **ROMs are kept tidy**: each one moves to its own folder grouped by system — `~/Games/umbral/games/GBA/Pokémon Sapphire/`, `…/GBA/Pokémon Ruby/`, `…/PS1/Crash Bandicoot/` (a `.cue` takes its `.bin` tracks along). On by default when adding, never overwrites, and also available later from the card's ⋮ menu. Extracted ScummVM discs go to `…/ScummVM/<game>/`.
  - **System → Emulators** lists every emulator with its status and an **Install** button: Flathub for your user or the official AppImage (DuckStation), **no sudo**; the few only packaged for Arch show the `pacman` command to copy. Flatpak emulators get access to the ROM's folder only.
  - Emulators aren't bundled: Umbral uses the ones you have (package, AppImage or Flathub). No BIOS, ROMs or operating systems are included. ScummVM and emulator games get GameMode, MangoHud, gamescope, FPS limit, GPU choice, Gaming Deck and playtime like any other game, plus a fullscreen switch.
  - After running an **installer**, Umbral lists the new executables it left behind and adds the game with one click.
  - **Moves the game into Umbral's games folder** (`~/Games/umbral/games/`, on by default) so it doesn't live in *Downloads* waiting to be deleted by accident. Only the game's own folder moves — a loose `.exe` in *Downloads* moves alone, `bin/` or `Binaries/Win64/` layouts move from the game's root, and installers are never moved. Already-added games can be moved from their ⋮ menu, and removing a game offers to delete its files too (never without asking).
- **Every card has the same size**, Battle.net games and your own alike:
  - by default the **game's own icon** (extracted from the `.exe`) sits in the logo slot over its dominant colour;
  - a **cover image** you pick is shown **whole, edge to edge** — no cropping or zoom, the spare space takes the image's colour;
  - a custom **icon** is fitted into the logo slot keeping its transparency.
- **A whole folder of ROMs at once**: pick a folder in *Add → Folder…* and Umbral finds every ROM and disc image in it (a `.cue`'s tracks or a `.m3u`'s discs count as one game), shows a summary (*"GBA 8 · PS1 3 · SNES 1"*), warns about missing emulators and files each one into its system folder.
- **A folder to drop ROMs in**: `~/Games/umbral/games/ROMs nuevas/` (the **ROMs folder** button in *Collection*). Whatever lands there shows up at once as a banner in the library; **Add** files each ROM into its system folder and leaves the drop folder empty again. *System → Emulators* can put it in Dolphin's sidebar and in file dialogs.
- **BIOS check** (*System → BIOS*): for the emulators you have, whether they find the BIOS of PS1, PS2, Saturn, Mega CD, Neo Geo or Atari 5200/800 — looked up where each emulator really looks (checked in their source) — and the folder to put it in. Umbral never includes a BIOS. Launching a game whose BIOS is missing says so in the log.
- **[SteamGridDB](https://www.steamgriddb.com/) covers**: games you add get a cover automatically, and a gallery in each game's settings lets you pick community covers or logos. The automatic one is chosen by **how well the title matches** (several searches: without version or region tags, each part of "A - B"; also the original title Umbral detected, e.g. the one ScummVM reports), and if nothing is close enough it keeps the icon rather than another game's cover. Needs your free API key (*System → SteamGridDB*), stored only on your machine.
- **Playtime**: total hours and last session on every card (*"3 h 20 min · today"*), saved every minute — also when WoW is started through Battle.net.

### 🖥️ GPU aware — NVIDIA, AMD and hybrids
- Detects every GPU (`lspci`, `vulkaninfo`), its driver and Vulkan support, and flags problems with the **exact `pacman` command** to fix them: missing `lib32` Vulkan packages, `nouveau`, `nvidia_drm.modeset` off, old drivers for vkd3d-proton, AMDVLK next to RADV…
- Per-game **GPU selection** on multi-GPU systems: PRIME render offload on NVIDIA, `DRI_PRIME` / `MESA_VK_DEVICE_SELECT` on Mesa, plus `DXVK_FILTER_DEVICE_NAME` / `VKD3D_FILTER_DEVICE_NAME` — every variable checked against the official NVIDIA, Mesa, DXVK and vkd3d-proton docs.
- Reports which GPU a running game **actually** opened.

### ⚙️ Per-game settings
- **Runner**: GE-Proton, UMU-Proton, Proton-CachyOS or system Wine. GE-Proton and UMU-Proton download from their official GitHub releases, **verified with SHA-512**.
- **Automatic prefix backup** before a prefix switches Proton version (no games inside, ~300 MB, restorable from *Repair*).
- **Graphics API** for WoW: automatic, DirectX 12 (VKD3D-Proton) or DirectX 11 (DXVK), written to `Config.wtf`.
- **WoW configuration backups** (`WTF`: settings, macros, bars and addon data): automatic when the game closes (at most every 12 h, last 10 kept), on demand from the card menu, and restorable — the current configuration is always saved first.
- **FPS limit** per game (30…240 or your monitor's refresh rate): MangoHud's limiter — works for DXVK and VKD3D even with the overlay hidden — or gamescope's when scaling is on.
- **Resolution and scaling with gamescope**: pick the game's resolution (e.g. 640×480 for RPG Maker games), fullscreen / borderless / window, fit / integer / stretch scaling and a sharp filter for pixel art — the output resolution is read from your monitor.
- **MangoHud** overlay (FPS only / basic / full, any corner), GameMode, esync/fsync/ntsync, WineD3D, Wayland driver, per-prefix shader cache, launch arguments and environment variables.

### 🪟 Desktop integration
- **Tray icon** (StatusNotifierItem — Waybar, KDE…): closing the window keeps Umbral in the background; the menu opens Battle.net or any game. When a game starts, Umbral **hides itself in the tray** (optional; Hyprland has no "minimise").
- Optional **floating window** on Hyprland (runtime rule, your config is never touched) and a validated **Hyprland snippet** (`Hyprland --verify-config`) with window rules and a keybind.
- `.desktop` shortcuts per game, desktop notifications, a collapsible **log console** and per-launch log files.
- **[Gaming Deck](https://github.com/madkyp/gaming-deck) integration** (optional): when it is installed, Umbral asks it before each launch (`gaming-deck hook umbral:<id>`) and adds what you set there for that game: **visual shaders** (ReShade or vkBasalt), the **TEMPS** in-game temperature line and the **CPU scheduler while playing**. Umbral's own options and your environment variables still win. See [Gaming Deck compatibility](#-gaming-deck-compatibility).
- **English and Spanish** (follows the system language, switchable in *System → Appearance*).

---

<a id="gallery"></a>

## 📸 Screenshots

These screenshots show Umbral 0.19.0 with sample games, session times, hardware and logs. The diagnostics example shows what happens when a game file has moved.

| Compact list | Game details |
|---|---|
| ![Recent games and a compact list of titles](screenshots/list.png) | ![Local diagnostics flag a missing executable](screenshots/details.png) |
| **Add a game** | **System** |
| ![Add a file or folder to the collection](screenshots/add-game.png) | ![GPU, Proton runners and emulators](screenshots/system.png) |

<details>
<summary>Per-game settings and logs</summary>

| General | Performance |
|---|---|
| ![Executable, artwork and runner](screenshots/settings-general.png) | ![Overlay, frame rate and Proton settings](screenshots/settings-performance.png) |
| **GPU** | **Log console** |
| ![GPU selection and environment variables](screenshots/settings-gpu.png) | ![Example session log](screenshots/console.png) |

</details>

<details>
<summary>Battle.net setup</summary>

| First run | Setup wizard | Installation |
|---|---|---|
| ![Start Battle.net setup](screenshots/setup.png) | ![Choose a Proton prefix](screenshots/setup-wizard.png) | ![Select a runner and installation path](screenshots/setup-install.png) |

</details>

---

## 🧩 Requirements

**Required:**
- `python` (3.11+), `python-gobject`, `python-pillow`, `gtk4`, `libadwaita` (1.5+)
- [`umu-launcher`](https://github.com/Open-Wine-Components/umu-launcher)
- `vulkan-icd-loader`, `lib32-vulkan-icd-loader` and your GPU's Vulkan driver:
  - **NVIDIA**: `nvidia-utils`, `lib32-nvidia-utils`
  - **AMD**: `vulkan-radeon`, `lib32-vulkan-radeon`, `lib32-mesa`
  - **Intel**: `vulkan-intel`, `lib32-vulkan-intel`
- `pciutils`, `vulkan-tools`, `libnotify`, `tar` + `zstd`

**Optional:**
- `mangohud` + `lib32-mangohud`, `gamemode` + `lib32-gamemode`, `gamescope`
- `winetricks` — optional prefix dependencies
- `scummvm` — classic adventure games · `flatpak` — to install emulators from *System → Emulators* without sudo (or your own packages: `ares-emu`, `mgba-qt`, `dolphin-emu`, `ppsspp`, `stella`…)
- `hyprland` — floating window rule and snippet validation
- A StatusNotifierItem tray (Waybar, KDE…) — to keep Umbral in the background

A Proton build is needed to run games: Umbral detects the ones you already have (Steam's `compatibilitytools.d`, umu) and can download GE-Proton or UMU-Proton for you.

---

<a id="install-umbral"></a>

## 🚀 Installation

```bash
git clone https://github.com/madkyp/umbral-project.git
cd umbral-project
makepkg -si
```

This builds and installs the `umbral` package (`/usr/bin/umbral`, the `.desktop` launcher and the icon).

Try it without installing:

```bash
cd umbral-project
python -m umbral
```

### Update
```bash
cd umbral-project
git pull
makepkg -sif
```

> Quit Umbral from its tray icon first (closing the window only hides it).

### Uninstall
```bash
sudo pacman -Rns umbral
```
Your prefixes (`~/Games/umbral/`) and settings (`~/.config/umbral/`) are left untouched.

---

<a id="using-umbral"></a>

## 🖱️ Usage

- From your app launcher: **"Umbral"**.
- **First run**: *Start* → install Battle.net in a new prefix (GE-Proton, `~/Games/umbral/battlenet`) or import an existing one. Sign in to Battle.net and install **World of Warcraft: Forever** from its version selector — its card shows up by itself.
- From a terminal:

| Command | What it does |
|---|---|
| `umbral` | Opens the window (or brings back the running instance) |
| `umbral --launch battlenet` | Opens Battle.net |
| `umbral --launch battlenet:wow_classic_beta` | Plays WoW Forever (beta) — with the update check |
| `umbral --check` | Terminal diagnostics: GPU, packages, runners, prefix, detected games |
| `umbral --running` | Running games as JSON (see [Integration](#-integration)) |
| `umbral --stop <id>` | Closes a running game without opening the window (game first, `wineserver -k` only if it doesn't respond) |
| `umbral --list` | The library's games as JSON (id, name, kind, prefix, exe) |
| `umbral --get <id>` | A game's options as JSON: what is set and the effective values used at launch |
| `umbral --set <id> key=value…` | Changes a game's options (see [Integration](#-integration)) |
| `umbral --debug` | Detailed logs, including GPU info and every environment variable applied (`PROTON_LOG`, `UMU_LOG`) |

- **F5** refreshes the library, **Ctrl+L** opens or closes the log console (**Esc** closes it).

### Hyprland (optional)
*System → Hyprland → Suggested snippet* generates Lua rules (Hyprland Lua config) for Umbral, Battle.net and WoW plus a `SUPER + G` keybind. It is validated with `Hyprland --verify-config` but **never written to your config** — copy it yourself. A copy lives in [`hyprland-snippet.lua`](hyprland-snippet.lua).

---

## 🤝 Gaming Deck compatibility

Umbral is designed to work together with **[Gaming Deck](https://github.com/madkyp/gaming-deck)** (`github.com/madkyp/gaming-deck`), per-game profiles, visual shaders and gaming status for Steam and Umbral games on Arch / CachyOS + Hyprland, by the same author. Both are independent and optional for each other: with Gaming Deck installed, Umbral picks it up automatically — nothing to configure.

> Gaming Deck used to be the GAMING tab of **Control Deck**. Umbral still talks to an old `control-deck` if that is what you have.

| | What you get |
|---|---|
| **Shaders** | ReShade or vkBasalt effects you set for a game in Gaming Deck are applied when Umbral launches it |
| **TEMPS** | Gaming Deck's in-game CPU / GPU temperature line while the game runs |
| **CPU scheduler** | Gaming Deck switches the CPU scheduler while you play and restores it when the game closes |
| **Running games** *(available for Gaming Deck)* | Exact running games (process, Proton, prefix, play time) through `running.json` — no confusion between two `Game.exe` |
| **Stop button** *(available for Gaming Deck)* | `umbral --stop <id>` closes a game cleanly, like Steam's STOP |
| **Editable game profiles** *(available for Gaming Deck)* | `umbral --get` / `--set` read and change GameMode, MangoHud, FPS limit, gamescope or environment variables — so *CHECK FOR THIS PC* can fix Umbral games too |

Umbral's own options and your environment variables always win over what Gaming Deck adds. Technical details for both sides are in [Integration](#-integration).

---

## 🔌 Integration

> 🧩 **Mods:** with **[Crisol](https://github.com/madkyp/crisol-app)** installed (the author's mod manager), each game's ⋯ menu gets **Mods (Crisol)**, which opens that game in Crisol (`crisol --game umbral:<id>`). Mods Crisol applies are already in the game folder, so **Play** in Umbral starts the game with them.

Other apps (e.g. [Gaming Deck](https://github.com/madkyp/gaming-deck)) can follow and control Umbral's games:

- **`$XDG_RUNTIME_DIR/umbral/running.json`** — the games running right now, rewritten whenever that changes:

  ```json
  {"version": 1, "umbral_pid": 1234, "updated": 1790000000.0,
   "games": [{"id": "1484d426be", "name": "Pokemon Iberia", "kind": "custom",
              "launched_by": "umbral", "pid": 677724, "pid_starttime": 123456,
              "game_pids": [{"pid": 678020, "starttime": 123500}],
              "exe": "/…/Game.exe", "exe_name": "Game.exe",
              "proton": "GE-Proton11-7-x86_64", "proton_path": "/…",
              "prefix": "/…/Games/umbral/game-2", "started": 1790000000.0}]}
  ```

  ScummVM and emulator games have `"engine": "ScummVM"` (or `"PCSX2"`, `"Dolphin"`…), empty `proton` / `prefix` / `exe_name`, `exe` is the game folder or ROM, and `game_pids` is the emulator itself.

  `game_pids` are the game's own processes, taken from the process tree Umbral launched — not matched by name, so two different `Game.exe` (RPG Maker) can't be confused. An entry is valid only while its PID exists **and** its `starttime` (field 22 of `/proc/<pid>/stat`) still matches, which rules out reused PIDs. `launched_by` is `battlenet` for games started from the Battle.net client. Games still running when Umbral restarts are kept.
- **`umbral --stop <id>`** — closes a game; the running Umbral does it without showing its window (exit code 0 = closing, 1 = not running). Works even if Umbral is closed, using `running.json`.
- **`umbral --set <id> key=value …`** — changes a game's options from outside (all or nothing: one invalid value and nothing changes; exit code 2). The running Umbral applies and saves it; without Umbral, the config is edited directly. Keys:
  `gamemode`, `mangohud`, `wayland`, `writecopy`, `wined3d`, `shader_cache`, `gamescope`, `esync`, `fsync`, `ntsync` (`on` / `off` / `default`) · `mangohud_preset` (`fps` / `basic` / `full`) · `mangohud_position` · `fps_limit` (0–1000) · `gamescope_resolution` (`640x480`… or `screen`) · `gamescope_mode` · `gamescope_scaler` · `gamescope_filter` · `gamescope_args` · `args` · `gpu` (`auto` or `vvvv:dddd`) · `runner` · `fullscreen` (ScummVM and emulators) · `env.NAME=value` (`env.NAME=` removes it). `default` goes back to inheriting from the prefix; for Battle.net they are the prefix's options. `umbral --get <id>` returns the same keys (`options` = set, `effective` = used at launch).
- **`gaming-deck hook umbral:<id>`** — if Gaming Deck is installed (or an older `control-deck`), Umbral asks it for extra launch variables (ReShade / vkBasalt) and lets it follow the session (TEMPS, CPU scheduler) while the game runs.

---

## 🏗️ How it works

**A small Python core + a GTK4 UI**:

| Module | Role |
|---|---|
| `battlenet.py` | Official installer download, client paths, `product.db` protobuf reader, game detection |
| `updates.py` | Compares `.build.info` with Blizzard's version server |
| `launcher.py` | Builds the umu / Proton command and environment, captures logs, clean shutdown (`wineserver -k` → SIGTERM → SIGKILL) |
| `gpu.py` | GPU / driver / Vulkan detection, diagnostics and per-GPU environment |
| `runners.py` / `prefixes.py` | Proton discovery and verified downloads; prefix health, repair, backups |
| `installers.py` | `.msi` / `.bat` handling, "what did this installer install?" and moving games into the games folder |
| `exeicon.py` | Icon extraction from Windows executables (PE resources), thumbnails and card colours |
| `controller.py` | App state and orchestration, independent of the widgets |
| `ui/` · `tray.py` | libadwaita windows and dialogs · StatusNotifierItem + dbusmenu over D-Bus |

Settings live in `~/.config/umbral/config.json`, logs in `~/.local/state/umbral/logs/`, downloaded runners and backups in `~/.local/share/umbral/`, prefixes and moved games in `~/Games/umbral/`.

### Tests

```bash
python -m unittest discover -s tests -t tests
```

The suite runs without GTK, root or network: GPU detection is tested with real and simulated `lspci` / `vulkaninfo` output (NVIDIA, AMD, Intel, Intel+NVIDIA and AMD+AMD hybrids), Battle.net detection with synthetic `product.db` files and fake prefixes, plus the update check, launch environment, backups, installers, moving games out of *Downloads* (without ever moving *Downloads* itself), card thumbnails and translation coverage. GitHub Actions runs it — plus `ruff` — on every push.

---

## 🧪 Compatibility status

| | Status |
|---|---|
| Battle.net install + sign-in (GE-Proton 11, UMU-Proton 10, Proton-CachyOS 11) | ✅ Tested |
| WoW: Forever **beta** (DX12 / VKD3D and DX11 / DXVK) on NVIDIA (RTX 2070, driver 615) | ✅ Tested |
| Direct launch + version check | ✅ Tested |
| WoW: Forever **final release** (Nov 4, 2026) | ⏳ Product ID and folder not known yet — detected generically |
| ScummVM: *The Pink Panther: Passport to Peril* (Spanish CD), from the `.iso` | ✅ Tested |
| Emulators (ares, mGBA, melonDS, Azahar, Dolphin, DuckStation, PCSX2, PPSSPP, BlastEm, Stella…) | 🧪 Detection, commands and ROM folders covered by tests (command-line flags checked in each emulator's source); not launched on real hardware yet |
| AMD / Intel / hybrid GPUs | 🧪 Covered by tests with simulated hardware, not on real hardware yet |
| `battlenet://` URIs or `--exec` to start a game from Battle.net | ❌ Don't launch WoW Forever (tested), so they aren't used |

---

## ⚠️ Safety notes

- Umbral **only uses Blizzard's official installer** and never downloads, patches or modifies games. It does not touch anti-cheat or DRM and has no support for private servers.
- It **never runs `sudo`**: fixes that need root are shown as commands for you to copy.
- Your **Hyprland config is never modified**; the floating-window rule is added at runtime only.
- Imported prefixes are never recreated or deleted. Before a prefix changes Proton version it is **backed up** (games excluded), and deleting a game's own prefix always asks first.
- Runner downloads are verified with SHA-512; the Battle.net installer is checked for HTTPS origin, size and PE header (Blizzard doesn't publish hashes).

---

## 🤖 Disclaimer

This project was created **with the help of AI** (Anthropic's Claude, through Claude Code). The code was written together with the AI, then reviewed, tested (see [Tests](#tests)) and used on a real CachyOS + Hyprland system, but:

- It is an **alpha** and is provided **as is**, without warranty of any kind (see the [license](LICENSE)).
- It creates, repairs and — only when you confirm — deletes Wine prefixes. Keep backups of anything important (save games, addons, settings).

Umbral is an independent project, **not affiliated with or endorsed by Blizzard Entertainment**. Battle.net, World of Warcraft and related names are trademarks of Blizzard Entertainment, Inc. Umbral does not ship any Blizzard artwork: game icons are read from your own installed games at runtime (the screenshots show the author's installation).

Found a bug or something that looks wrong? Please open an issue.

---

## 📄 License

MIT — see [LICENSE](LICENSE).
