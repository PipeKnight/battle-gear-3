This is the first public build of my independent port of Battle Gear 3 (バトルギア3, Taito, 2003). It needs your own **Japanese PS2 disc image (SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese; Circle confirms.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.0/BattleGear3-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.0/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

### Driving

Classic controls are the default. E is Circle and confirms, Space accelerates (Cross), B brakes (Square), A and D steer, Escape is Start and F1 opens the quick menu. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog. A wheel layout is available with `--controls wheel`; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the triggers can steer or swap accelerator and brake.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** A test program drove the game on Linux without a screen. It finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival. The car, the best time and its ghost were still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from the disc with these packages. The race start ran at 97 frames per second on eight slow processor cores without the speed limit, and at 77 on two, where some frames took longer than a sixtieth of a second.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- I have not tried the Windows setup with a real disc yet.
- Starting the game through RecompLauncher is untested.
- The top two rows of the picture are black with the graphics card renderer.
- The game looks for one music file that is not on my disc image. I do not know whether the original disc has it.
- I have not looked at two players, the network modes or every menu. Quick Race has a night course but none with rain.
- Fast changing digits and fast moving edges can look doubled: the picture mixes two moments, as the game was made for an interlaced TV. The picture look "Clear motion" (F2) shows them one at a time, but fine lines may shimmer.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/battle-gear-3/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.0/docs/ACCEPTANCE.md)
