<!-- DRAFT, 1 January 2027: not released. Everything marked TO CHECK needs the real disc; docs/STATUS.md, "Before the next version", lists the runs. Take out this note and every mark before the release. -->
### Changes since 1.0.3

- **Windows: a start window.** Started without options, the program now shows one window with your disc image, full screen, resolution, VSync, controls and graphics interface. It remembers them. "As set in the F1 menu" leaves a choice to the game's own menu. An image that is missing or belongs to another game is named in the window. You can switch the window off; hold Ctrl while you start the program, or start it with `--settings`, and it comes back.
- **Steering wheels can be set up without a launch option.** F6 did nothing when the game was started with a double-click. Now F6, the start window and RecompLauncher all lead to the *Steering wheel* layout, and the game names a wheel that is plugged in. With that layout F6 opens a page that asks for steering, pedals, gears, handbrake and the menu buttons one after the other, or for a single one. Before, the gears could not be set at all. I have tried this with made-up wheels only. Force feedback is not there yet.
- **A sharper picture from the first start.** The game draws only half the lines for every picture, and what moves shows just those. At 1x, until now the default, it looks interlaced. If you have never chosen a resolution, the game now starts at 2x, where moving things have all their lines, and goes back to 1x if your graphics card is too slow. A resolution you chose in the F1 menu or the launcher stays as it is.
- **Letters and the running time no longer flicker above 1x.** The game puts only every other line of its letters into a picture and the lines between into the next. I drew them the same way at 2x, 3x and 4x. Now every picture has the whole letters.
- **At 6x and 8x moving things are no longer visible twice.** That needs more graphics memory, 720 instead of 576 MiB at 6x. If your card does not have it, the picture stays as it was.
- **A slow or sleeping disk stops the game less often.** Films and loading read the disc image, and until now picture and sound stood still while the disk did not answer. The image is now read beside the game, and ahead where the game reads on in a row. A disk that sleeps for longer than that, or the first read at a new place, can still hold the game up.
- **The setup no longer gives up on a slow computer that is still working.** Before, it ended the preparation of the vector programs after one hour in all, and the game compiled the rest while you played, which can stutter. Now only an hour without any progress ends it.
- **Auto for the resolution no longer takes the compiler for a slow graphics card.** While parts of the game were still being compiled, Auto could go from 2x to 1x and stay there until you closed the game. Such moments no longer count. I have tried the rule without the game only.
- **The log says more about a slow second:** whether the screen, the graphics card or the disk was late. That helps me with reports about stutter.
- **Windows: the game's files never go into the folder of another of my games.** If you pick such a folder or one inside it, the window says so and asks for another one. Before, moving or deleting the other game could take this game's memory card along.
- **Macs: the setup no longer needs a newer Python than the 3.9 of Apple's own tools.** Before, it ended with an error there. I have tested the scripts with it, not a whole setup.
- **From RecompLauncher and from the command line everything starts as before.**

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the ISO at hand. Your memory card, keys, settings and quick saves stay, and so does the folder.

### Start here

You need your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.4/BattleGear3-Windows-x64.exe), run it, choose your disc image in the start window, then a folder for the game. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.4/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.4/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.4/README.md#download). Windows downloads its tools on first use, and so does Linux if the system lacks them. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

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
| F1 | menu of the port: quick saves, picture, display settings, keys, quit | the same |

The game has no pause in a race: holding Start ends it after a countdown. F1 holds the game.

On a controller the classic layout is the default: Cross accelerates and Square brakes, or the right stick up and down. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog; the gears of a manual gearbox are then on Select with a shoulder button. For a steering wheel press F6; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the keys and triggers can do something else.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** Without the game, on GitHub's machines:

- **The start window,** on Windows with a made-up program in place of the game: the choices reach the game and are kept, a missing or wrong image is named, the window can be switched off and brought back, and closing it changes nothing. TO CHECK: once more with the package run of the commit that is released.
- **Reading the disc image beside the game,** on Windows, Linux and macOS with a made-up disk: the bytes are right, and the game's side sees the same as without it, also with a slow disk and on a busy computer.
- **The setup's time limit,** with a made-up program and clock: a race of two hours passes, and one that stands still is ended an hour after its last picture.

With the real disc:

- **The disc image read beside the game,** on Linux, drawn by the processor and without a window: my recorded way from power-on into a race and a recorded race give the same pictures, the same sound data and the same game timing as without it. With a made-up disk that answers every tenth read 0.4 seconds late, the pictures stay the same through the opening film too. On the way into the race the disk then held the game up 36 instead of 58 times; through the films it was 20 times, where an earlier measurement without the change counted 418.
- **A setup from an empty folder,** on Linux without a graphics card: it finished in 11 minutes, and the next start found all 96 vector programs.
- **A start with every choice of RecompLauncher and of the start window,** on Linux without a graphics card. Direct3D 12 exists only on Windows and was not tried.
- **The update from 1.0.3,** on Linux: memory card, keys, settings and quick saves stay byte for byte the same. A quick save of 1.0.3 goes on with the same pictures, sound and game timing.
- **The finished package in a window,** on Linux, drawn by the processor: it starts at 2x, F6 opens the controller layout, and after choosing the wheel there, the next start opens the page Steering wheel. No wheel was plugged in.

From 1.0.3 and older versions, not repeated for this one:

- **The display settings in F1, less input lag, driving, the F1 menu and full screen,** in the game's window on an NVIDIA card with real key presses. The server was so busy that the game ran far below full speed.
- **The folder choice, moving it and the clean-up on Windows,** on GitHub's Windows machine with a made-up program in place of the game. Under Wine the finished program set the real game up, and it started.
- **Whole races:** a Quick Race of three laps and one on the hill, two time attacks and a Main Race against a rival, driven by a test program. The car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.
- **Changing the scale while driving,** from 1x to 4x and back, with Vulkan on Linux. The FXC compiler itself was not tried.
- **Closing the game while it compiles,** on Linux: no compiler stays behind.

The packages for all three systems are built and checked on GitHub's machines without game data. One player wrote that 0.1.3 works on Windows after the corrected disc check, and another that it works great on SteamOS with Radeon graphics.

### Known limits

- I have not tried a real hard disk that falls asleep, nor the setup on a computer that is really that slow.
- With FXC on Windows, I do not know how long the game stands still at the first switch to another scale.
- I have not run the finished Windows program of this version with the real game, not under Wine either.
- I have not tried a real Windows PC with the whole setup, a real Mac, a real Steam Deck, AMD or Intel graphics cards, or real controllers and wheels.
- Nobody of the project has checked the picture on a screen or the sound from speakers.
- I have not started the game through RecompLauncher itself; a test program ran the launcher's commands. Nobody has yet tried the whole way from RecompLauncher into the game on a Windows PC that refused to start 1.0.0.
- The test program has driven only the beginner (初級) and mountain (弩級) courses of Quick Race to the finish. Of the other four and of all six in reverse it has driven the first 33 to 61 seconds.
- Speed was measured with 0.1.1, only at the start of one race and on one computer with a fast graphics card. Four slow processor cores hold full speed up to 3x and drop below it at times at 4x. Two cores are enough on average up to 3x, but not for every picture.
- At 1x everything that moves has half the lines, in coarse steps. From 2x on it has all of them.
- At 1x, while a time is running, each picture holds only half the lines of its last digits, as the game draws them. A still picture can show a 6 like an 8, and a 1 can leave a faint line.
- The game draws the road with 448 lines and then shrinks it to 224 for a television. So at every resolution the picture is finer across than down.
- 6x needs 2.25 times the work of 4x. One player's GeForce RTX 3070 Ti holds 60 pictures a second at 4x and about 35 at 6x.
- The top two rows of the picture are black with the graphics card renderer.
- The game looks for one music file that is not on my disc image. I do not know whether the original disc has it.
- I have not looked at two players, the network modes or every menu. Quick Race has a night course but none with rain.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/battle-gear-3/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners, Taito and the Square Enix group, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.4/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.4/docs/ACCEPTANCE.md)
