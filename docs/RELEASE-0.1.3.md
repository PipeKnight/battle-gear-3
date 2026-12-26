**The Windows version of 0.1.0 to 0.1.2 refused the right disc, so nobody could install the game with it. That was my mistake, and this version corrects it.** The game can now also be installed on SteamOS and other Linux systems without build tools. It still needs your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese; Circle confirms.

### Changes since 0.1.2

- **Windows:** the program said "This is another disc" to every right copy, because it looked for the serial in the wrong part of the image. It now reads the disc's directory. Thanks to LocutusGB for the [report](https://github.com/PipeKnight/battle-gear-3/issues/1).
- **When a disc is refused**, the message says what was found: serial and version, and for a changed game program also its size and the start of its checksum.
- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the data folder, nothing in the system. A broken download goes on where it stopped. Systems that have the tools use their own, as before.
- **When a setup fails:** the newest file in the folder `logs` now says why. Started without RecompLauncher, the game on Linux also shows the error in a window.
- **When a setup is ended early**, for example by a launcher, the parts it started end with it. Before, the game could go on preparing itself unseen for minutes.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free. This applies to Linux.
- **Disc images in other forms**, such as `.chd` or `.bin`, get a message that says what to do.

The game itself is the same as in 0.1.2.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.3/BattleGear3-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.3/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v0.1.3/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.3/README.md#download). Windows downloads its tools on first use, and so does Linux if the system lacks them. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

**Coming from an older version:** start the new version with the same ISO. It runs the setup once more and removes the old compiled game. Your memory card, keys and saved states stay.

### Driving

Classic controls are the default. E is Circle and confirms, Space accelerates (Cross), B brakes (Square), A and D steer, Escape is Start and F1 opens the quick menu. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog. A wheel layout is available with `--controls wheel`; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the triggers can steer or swap accelerator and brake.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** Test programs did all of this without a screen, on Linux unless it says otherwise:

- On Windows 11 the corrected check accepted an image with the real disc's directory and `SYSTEM.CNF` at their places, which the old one refused. It still refuses another disc.
- The whole setup ran on a Linux server with only the programs that SteamOS has, and the game then showed its logos, notices, title and opening movie in a window on an NVIDIA card. The download itself was not tested in full: the test took the same files from a copy.
- With 0.1.2, on the NVIDIA card, both ways of sending data gave the same pictures in a race, 50 of 50 at 1x and at 2x. On the way from power-on into a race, a start that changed over in the menus gave the same 110 pictures as one that used the new way from the beginning.
- With 0.1.1 I compared pictures of the game window in a day race, a night race, at the start gate and on the result screen, with the software renderer and with an NVIDIA card at 1x to 4x.
- With 0.1.0 and earlier builds the test program finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival. The car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- The corrected disc check ran on Windows 11. A whole setup with a disc on a real Windows PC has still not been tried.
- The setup was not tried on a real SteamOS, in Gaming Mode or with a Radeon card.
- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- The Windows setup has run with a real disc only on Linux under Wine, with the files of 0.1.0 and without its start window.
- Starting the game through RecompLauncher is untested.
- The test program has driven only the beginner (初級) and mountain (弩級) courses of Quick Race to the finish. Of the other four and of all six in reverse it has driven the first 33 to 61 seconds.
- Speed was measured with 0.1.1, only at the start of one race and on one computer with a fast graphics card. Four slow processor cores hold full speed up to 3x and drop below it at times at 4x. Two cores are enough on average up to 3x, but not for every picture.
- The remedy for slow starts and the preparation of the graphics card, both new in 0.1.2, were tried with one NVIDIA card on Linux only. Nobody has checked other cards, Windows or macOS for them. After an update of the graphics driver the first start can take longer once.
- While a time is running, each picture holds only half the lines of its last digits, as the game draws them. A still picture can show a 6 like an 8, and a 1 can leave a faint line.
- The top two rows of the picture are black with the graphics card renderer.
- The game looks for one music file that is not on my disc image. I do not know whether the original disc has it.
- I have not looked at two players, the network modes or every menu. Quick Race has a night course but none with rain.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/battle-gear-3/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.3/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v0.1.3/docs/ACCEPTANCE.md)
