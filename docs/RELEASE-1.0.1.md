On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

This update fixes a **Windows start error**: with 1.0.0 the game may not start from RecompLauncher and say "[WinError 50] The request is not supported". If you play Battle Gear 3 on Windows, please take it.

### Changes since 1.0.0

- **Windows:** the game starts from RecompLauncher again, also when it said "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid" after a finished setup. The mistake was in my own start program. I'm sorry about that.
- **First long race:** the setup now prepares every program for the console's vector unit that it finds on your disc. Before, the first long race still compiled one while you were driving, which could make the game stutter.
- **Older processors:** on computers without AVX2 the game needs 11 to 12 % less processor time at the start of a race.
- **Linux:** full screen no longer cuts the picture off when no window manager is running.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the ISO at hand. Your memory card, keys, settings and quick saves stay.

### Start here

You need your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.1/BattleGear3-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.1/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.1/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.1/README.md#download). Windows downloads its tools on first use, and so does Linux if the system lacks them. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

### Driving

| Keys | In a race | In the menus |
| --- | --- | --- |
| W A S D or arrow keys | accelerate, brake, steer | move |
| Space | handbrake | |
| Q / E | gear down / gear up | |
| C | change the view | |
| F / H | flash the lights / hazard lights | |
| Enter | | choose |
| Backspace | | back |
| Escape | hold: end the race | back, Start |
| F1 | menu of the port: quick saves, picture, keys, quit | the same |

The game has no pause in a race: holding Start ends it after a countdown. F1 holds the game.

On a controller the classic layout is the default: Cross accelerates and Square brakes, or the right stick up and down. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog; the gears of a manual gearbox are then on Select with a shoulder button. A wheel layout is available with `--controls wheel`; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the keys and triggers can do something else.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** Test programs did all of this without a screen, on Linux unless it says otherwise:

- **The start on Windows,** on a Windows 11 PC with a made-up program in place of the game: 1.0.0 hands on an input that Windows refuses, this version does not. **Nobody has yet tried the whole way from RecompLauncher into the game on a PC with this error.**
- **The update** from 1.0.0, with the finished files: memory card, changed keys, settings and a quick save made by 1.0.0 stay as they were. The game loads that quick save and reads the car and the ghost from the card.
- **The setup** from an empty folder and a start with every choice that RecompLauncher offers, with the finished files. A test program ran the launcher's commands.
- **In the game's window** on an NVIDIA card, with real key presses: accelerating, steering, braking and changing the view in a race, the F1 menu, ending the race with Escape, and full screen. The handbrake was pressed with 1.0.0 only. The gear keys follow the game's own controller page; my test races had an automatic gearbox.
- **The Windows program** under Wine: it accepts my disc and refuses two other games and a file without a disc.
- With a build from shortly before this version: two whole Quick Races, two time attacks and a Main Race against a rival, with the same pictures as before.
- With 1.0.0, an untouched key file of 0.1.3 was replaced by the new keys. The controller test passes in every layout, also with the community's list.
- With 1.0.0 and without a usable graphics card the game started, showed the note for 12 seconds and drew about 5 pictures a second by my estimate for two slow cores.
- With 0.1.3 and older builds: the whole setup ran on a Linux server with only the programs that SteamOS has. A test program finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival; the car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.

The packages for all three systems are built and checked on GitHub's machines without game data. One player wrote that 0.1.3 works on Windows after the corrected disc check, and another that it works great on SteamOS with Radeon graphics.

### Known limits

- I have not tried a real Windows PC with the whole setup, a real Mac, a real Steam Deck, AMD or Intel graphics cards, or real controllers and wheels.
- Nobody of the project has checked the picture on a screen or the sound from speakers.
- I have not started the game through RecompLauncher itself; a test program ran the launcher's commands.
- The test program has driven only the beginner (初級) and mountain (弩級) courses of Quick Race to the finish. Of the other four and of all six in reverse it has driven the first 33 to 61 seconds.
- Speed was measured with 0.1.1, only at the start of one race and on one computer with a fast graphics card. Four slow processor cores hold full speed up to 3x and drop below it at times at 4x. Two cores are enough on average up to 3x, but not for every picture.
- While a time is running, each picture holds only half the lines of its last digits, as the game draws them. A still picture can show a 6 like an 8, and a 1 can leave a faint line.
- The top two rows of the picture are black with the graphics card renderer.
- The game looks for one music file that is not on my disc image. I do not know whether the original disc has it.
- I have not looked at two players, the network modes or every menu. Quick Race has a night course but none with rain.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/battle-gear-3/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.1/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.1/docs/ACCEPTANCE.md)
