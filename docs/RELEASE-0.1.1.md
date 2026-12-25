Things that move fast no longer show double, and the running digits of a time are readable. This version still needs your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese; Circle confirms.

### Changes since 0.1.0

- **Clearer picture in motion:** cars, signs and scenery that move fast no longer show double, and running digits no longer overlap with the number before. Lettering in front of a moving picture stays complete.
- **No sound driver:** the game now also starts on a computer without a usable sound driver, without sound.
- **No sound device:** the opening and the menus no longer run about 3 % too fast.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.1/BattleGear3-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.1/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.1/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.1/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

**Coming from 0.1.0:** start the new version with the same ISO. It runs the setup once more and removes the old compiled game. Your memory card and your keys stay as they are, and a saved state made by 0.1.0 still loads. I checked this on Linux.

### Driving

Classic controls are the default. E is Circle and confirms, Space accelerates (Cross), B brakes (Square), A and D steer, Escape is Start and F1 opens the quick menu. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog. A wheel layout is available with `--controls wheel`; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the triggers can steer or swap accelerator and brake.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** Test programs did all of this on Linux, without a screen:

- This version was set up from the disc in an empty home folder and over one from 0.1.0. It started with every setting that RecompLauncher offers. The way from power-on into a race gave the same pictures as before.
- I compared pictures of its game window in a day race, a night race, at the start gate and on the result screen, with the software renderer and with an NVIDIA card at 1x to 4x.
- With 0.1.0 and earlier builds the test program finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival. The car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- The Windows setup has run with a real disc only on Linux under Wine, with the files of 0.1.0 and without its start window.
- Starting the game through RecompLauncher is untested.
- The test program has driven only the beginner (初級) and mountain (弩級) courses of Quick Race to the finish. Of the other four and of all six in reverse it has driven the first 33 to 61 seconds.
- On a slow processor with only two cores some pictures take too long. I have not measured the speed of this version yet.
- On Linux with an NVIDIA card a start can now and then stay at about 20 pictures a second in the menus. I have seen this only on a busy computer; starting the game again helps.
- While a time is running, each picture holds only half the lines of its last digits, as the game draws them. A still picture can show a 6 like an 8, and a 1 can leave a faint line.
- The top two rows of the picture are black with the graphics card renderer.
- The game looks for one music file that is not on my disc image. I do not know whether the original disc has it.
- I have not looked at two players, the network modes or every menu. Quick Race has a night course but none with rain.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/battle-gear-3/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.1/docs/ACCEPTANCE.md)
