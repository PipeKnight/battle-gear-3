# Battle Gear 3 Recomp

An independent port of *Battle Gear 3* (バトルギア3, Taito, 2003) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPM-65434`, version 1.02, only.
The game's menus are mostly in Japanese; Circle confirms.

**The current version is [1.0.3](https://github.com/PipeKnight/battle-gear-3/releases/tag/v1.0.3).** On Linux a test program has driven a
beginner race, a downhill time attack whose record survived a restart, a Quick Race downhill and one Main Race against a rival.
Nobody has played it by hand. On Windows and macOS only a test without the game has run here; two players report that 0.1.3 works, one on Windows and one on SteamOS. See [status](docs/STATUS.md) for what has been
observed and [open checks](docs/ACCEPTANCE.md) for what is missing.

No game data is included. You need an `.iso` image of your own disc. Main Race asks once for the Entry ID and Password
printed in the game's manual.

## Download

The files are on the page of [version 1.0.3](https://github.com/PipeKnight/battle-gear-3/releases/tag/v1.0.3); all versions are on the [releases page](https://github.com/PipeKnight/battle-gear-3/releases).

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `BattleGear3-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `BattleGear3-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15, Apple Silicon | `BattleGear3-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, curl, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). On Windows, Intel graphics of the 4th Core generation (2013, such as HD Graphics 4400) and older have neither.
The processor draws the picture there, which is too slow to play.

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.
`SHA256SUMS` lists the checksums. Where the files come from can be checked with GitHub's tool:

```sh
gh attestation verify BattleGear3-Windows-x64.exe --repo PipeKnight/battle-gear-3
```

## Playing

Start it and choose your disc image. On Windows one window asks for it, together with full screen, resolution, VSync, controls and graphics interface (from the version after 1.0.3 on).
Switched off, it comes back with `--settings` or Ctrl held at the start; "As set in the F1 menu" leaves a choice to the game's own menu. The first start builds the game, which takes several minutes and about 210 MB, on
Windows about 1 GB more for the build tools. A Linux system without Clang, CMake, Ninja and the SDL2 development files, such as
SteamOS, downloads 320 MB of build tools into the data folder; they take 1.5 GB there and change nothing in the system.
If the data folder's path has characters such as `:` `,` `[` in it, the tools go to `~/.local/share/game-build-tools` instead, because CMake cannot work from such a place.
Later starts build nothing. If something fails, the newest file in the folder `logs` says why. A new version
builds the game once more; memory card and keys stay. Keep the image where it is.

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the compiler and the compiled game. On Windows it takes about
0.5 GB after the setup, which needs 2.5 GB free while it runs. Deleting the folder removes the game. The program says at the start where it is.

- **Windows, from 1.0.3 on:** the first start asks for the folder, shows the free space of the drive and suggests `BattleGear3Recomp` beside the
  program. If you have played an older version, its folder stays in use: `%LOCALAPPDATA%\BattleGear3Recomp`. To move it, hold Shift while you start
  the program, or start it with `--move`. A small file `BattleGear3Recomp.txt` in `%LOCALAPPDATA%` only notes the folder, so that a newer program
  finds it. `--where` lists where everything is.
- **Linux:** `~/.local/share/BattleGear3Recomp`.
- **macOS:** `~/Library/Application Support/BattleGear3Recomp`.
- **RecompLauncher** keeps it inside the game's own folder.

On Linux and macOS, `BATTLE_GEAR_3_DATA` or `--data-dir` names another folder. Graphics drivers keep their own stores of finished graphics programs elsewhere.

**Keys and controllers**

- **Keyboard:** W A S D or the arrow keys drive and move through the menus, Space is the handbrake, C changes the view, Enter chooses, Escape goes back;
  holding Escape ends a race. The other keys are under F1, Keys. A `keys.ini` of an older version gets this layout only if no key was changed in it.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, display settings, keys, quit. It also holds the game; a race has no pause of its own. A note at the start names the key.
- **Display settings** in F1 holds full screen, window size, VSync, less input lag and the pictures a second. A change counts at once and is kept in `keys.ini`. With VSync off each picture is shown without waiting for the screen, so it may tear. *Less input lag* lets no picture wait to be drawn; it can cost speed on slow PCs. Until you choose, the game runs as before. `--vsync on` or `off` at the start wins over the menu, which then says so.
- **Resolution** in F1 goes from 1x, as on the PS2, upwards. The game draws half the lines for every picture, so at 1x what moves looks interlaced; from 2x on it has all its lines. From the version after 1.0.3 on the game starts at 2x if you have chosen nothing, and goes to 1x if that is too slow.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free. The triggers are analog: the
  car follows how far they are pressed. Keep the game's key pattern at A, its default; in other patterns the triggers can steer or
  swap accelerator and brake.
- **Steering wheel** (from the version after 1.0.3 on): press F6. If the controller layout is another one, F6 opens the line where you choose *Steering wheel* for the next start; the start window and RecompLauncher offer it, too. After that start
  F6 opens the page *Steering wheel*: it asks for steering, pedals, gears, handbrake and the buttons for the menus one after the other, or for a single line. Enter asks, Space skips, Delete empties a line. What you set up stands in `wheel.ini` in the data folder.
  Up to 1.0.3 F6 worked only after a start with `--controls wheel`, asked for a few PS2 buttons in the window's title and left out the gears. There is no force feedback. Keep the game's key pattern at A here, too.
- `--help` lists every option.

## Developing (Linux x64)

Python 3.10+, Git, curl, CMake, Ninja, SDL2 development files and Clang 18.

```sh
export CXX=clang++-18
python3 tools/disc.py IMAGE.iso local/game --inventory
python3 tools/build.py --disc IMAGE.iso
python3 tools/probe.py IMAGE.iso --frames 600
python3 tools/package.py    # packages for this system, in local/packages
```

`probe.py` runs without a window, sound device or memory card, with a fixed
clock and the software renderer. It writes pictures, their SHA-256 list, the
log and `result.json` to a new `local/probe-*` folder.
`--draw-every N` with `--every N` shortens long software runs, `--gs vulkan` uses the graphics card, `--sound` records the sound, and `--memcard` works on
a copy of a card. `--drive "--follow 3"` drives along a rival's path with ordinary pad
input and writes `inputs.txt`; `--inputs inputs.txt` replays that without the driver.
`--reference SHA256SUMS` compares the frames that both lists have, and fails when there are none.
`tools/perf.py IMAGE.iso` times 20 s of a race start on the graphics card, at 1x and 2x, on all allowed
cores and on two; it needs an idle machine and the private state `local/grid.state` (frame 5560).
`tools/build.py --simd auto|avx2|sse4.1|sse2` picks the instruction set and `--build FOLDER` a second build
folder; the build also compiles the first vector unit's programs from your disc (`tools/vu0.py`). `--scan` searches the
program again for code addresses that the translator misses (`tools/entries.txt`); this needs Git.
`python3 -m unittest discover -s tests` needs no disc.
For the Windows package see [docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md). Keep the disc, generated code, captures and
saves private (`local/`).

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1)
  by exoteric33, based on ps2-web-recomp by Samir Nuri: translator, runtime and
  renderer. [Local patches](patches/order.txt) carry the shared PS2 racing fixes.
- The driver hook ([test-driver.patch](patches/test-driver.patch)) and the method of
  following a rival come from the sibling project Enthusia Professional Racing.
- The packaging, the player setup and the launcher profile come from the sibling project Racing Battle, the pedal test from
  Kaido Racer.
- `tools/perf.py` is adapted from the Bomberman Kart project; its method comes from The Fast and the Furious.
- The switch that skips drawing ([test-skip-draw.patch](patches/test-skip-draw.patch)) comes
  from the Racing Battle project.
- The change to slow uploads ([host-uploads.patch](patches/host-uploads.patch)) comes from the Racing Battle project; the part for textures was added here.
- The rule that keeps lettering complete in front of a moving picture ([field-motion-text.patch](patches/field-motion-text.patch)) comes from the Wangan Midnight project.
- That the compilers end with the game ([stop-compilers.patch](patches/stop-compilers.patch)) comes from [ps2nr](https://github.com/PipeKnight/ps2nr) and my port of WRC II Extreme.
- The page for steering wheels ([wheel-page.patch](patches/wheel-page.patch)) comes from my port of [Enthusia Professional Racing](https://github.com/PipeKnight/enthusia-professional-racing) (1a9b4eb).
- That four fields are kept above 4x too ([field-motion-ultra.patch](patches/field-motion-ultra.patch)) comes from my port of Tokyo Xtreme Racer Zero by way of Enthusia Professional Racing (8abc101).
- The start window of the Windows program ([StartWindow.cs](packaging/StartWindow.cs)) comes from my port of [WRC II Extreme](https://github.com/PipeKnight/wrc-2-extreme) (7babe47) and was first in that of WRC: Rally Evolved.
- That *Auto* for the resolution waits for the compiler ([auto-compiling.patch](patches/auto-compiling.patch)) comes from my port of TOCA Race Driver 3 (61414bf) by way of WRC II Extreme.
- That the files never go into the folder of another game ([packaging/GameFolder.cs](packaging/GameFolder.cs)) comes from my Wangan Midnight project and [ps2nr](https://github.com/PipeKnight/ps2nr) (b0b2f75),
  the rule for a renamed memory card from WRC 3 and 4. The check for Python 3.9 ([tests/player_python.py](tests/player_python.py)) comes from ps2nr too (7662584), like the
  folder for the time being that works with it ([tools/scratch.py](tools/scratch.py), 5befb5e).
- That the disc image is read beside the game ([disc-beside.patch](patches/disc-beside.patch)) comes from [ps2nr](https://github.com/PipeKnight/ps2nr) (dfd8b2b). That the log names what a slow second waited for
  ([slow-second-parts.patch](patches/slow-second-parts.patch)) comes from my ports of Tokyo Xtreme Racer Zero, The Fast and the Furious, Kaido Battle 2 and Rumble Racing.
- The check of the launcher profile ([check_schema.py](tools/check_schema.py)) comes from the [Rumble Racing](https://github.com/PipeKnight/rumble-racing) project.
- Ending the parts of the setup together with it ([together.py](tools/together.py)) comes from the [WRC 3](https://github.com/PipeKnight/wrc-3) project.
- The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
  [micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
  package keeps its own licence. The setup for them ([linux_tools.py](tools/linux_tools.py)) comes from the
  [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) and [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved) projects.
- Preparing the memory card for writing in parts ([ps2-native-recomp-z-card-write.patch](patches/ps2-native-recomp-z-card-write.patch)) comes from the
  [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved) project.
- That controllers without a known layout join at their first button ([pad-layout.patch](patches/pad-layout.patch)) comes from the
  [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) project.
- That a controller gets its old port back ([pad-ports.patch](patches/pad-ports.patch)) comes from the Rumble Racing project, the switch in it from the
  Wangan Midnight project.
- The button layouts of controllers that SDL does not know come from the community's
  [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
  [zlib licence](third_party/gamecontrollerdb/LICENSE). The way to use it ([pad-list.patch](patches/pad-list.patch)) comes from the
  [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) project, the correction for several controllers of one model
  from the Bomberman Kart project.
- That the game starts without a usable graphics card ([no-software-card.patch](patches/no-software-card.patch)) comes from the Enthusia Professional Racing project,
  the correction that its note goes away from the Wangan Midnight project.
- Full screen on an X server without a window manager ([fullscreen-guard.patch](patches/fullscreen-guard.patch)) comes from the Enthusia Professional Racing project (0e98745).
- The faster exact sums for VU0 ([vu0-sums.patch](patches/vu0-sums.patch)) come from the R: Racing Evolution project (b5b1ac7), in the form of the Kaido Battle 2 project.
- The empty input for the programs that the Windows program and the tools start, with its tests ([windows_launcher.py](tests/windows_launcher.py)), comes from the Kaido Battle 2 project (4139e38, 1a6b027).
- Finding all vector programs in the boot program ([tools/vectors.py](tools/vectors.py)) comes from the Kaido Battle 2 project (3607b8b), and preparing them ([vu1-prepare-programs.patch](patches/vu1-prepare-programs.patch)) from the The Fast and the Furious project (33c9440). The method is the one of the TOCA Race Driver ports.
- The driving keys ([driving-keys.patch](patches/driving-keys.patch)) and the note at the start that names F1 ([start-hint.patch](patches/start-hint.patch)) come from the
  [WRC: Rally Evolved](https://github.com/PipeKnight/wrc-rally-evolved) project, the lines in the log about slow seconds
  ([slow-seconds.patch](patches/slow-seconds.patch)) from the Kaido Battle 2 project, and that the setup goes on without all vector programs from the The Fast and the Furious project.
- Further shared patches come from the sibling projects WRC 3, WRC 4, Wangan Midnight, Bomberman Kart,
  Kaido Battle 2, Enthusia Professional Racing, Racing Battle and The Fast and the Furious (held textures,
  SSE4.1 and AVX2 builds).
- Less work for vector unit 1: `vu1-processor-cleanup.patch` from The Fast and the Furious and `vu1-add-immediate-guard.patch` from WRC 3, in the form of the Racing Battle project (80c466e).
- The `upstream-*.patch` files and `iop-start-args.patch` bring in later MIT commits of ps2-native-recomp by ripsnort,
  exoteric33, Stilgear and AsuraSerph; each file names its commits.
- [GT4Recomp](https://github.com/AlexWooz/gt4-staticrecomp/tree/fa4ce44e6083b317110bb82a3e63d9c3d023953c)
  by João Alano and contributors: entry point scanners.

I use AI coding tools to help implement and test the port.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is
[not covered by the MIT licence](packaging/ICON.md).

Unofficial fan project, unaffiliated with Taito or Sony Interactive Entertainment.
