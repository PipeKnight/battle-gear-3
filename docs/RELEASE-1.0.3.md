Draft, not released. The release check still has to show, with the finished files, and the text below may claim it only then: the update from 1.0.2 (memory
card, changed keys, settings, quick save, folder); a setup from an empty folder on Linux and under Wine; a start with every choice of RecompLauncher, VSync
among them; driving, the F1 menu and full screen in the game's window; the same way from power-on into a race as with 1.0.2.

### Changes since 1.0.2

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything of the game is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less than half the space on Windows.** After the setup, whatever only the setup needed is deleted. The game stays playable while that happens. When a later update has to compile the game again, about 115 MB of tools are downloaded once more; the program says so first.
- **From RecompLauncher nothing changes:** it already keeps the game's files in the game's own folder.
- **New in the F1 menu: Display settings,** with full screen, window size, VSync, less input lag and the pictures a second in a corner. A change counts at once and is kept. With VSync off a picture no longer waits for the screen, but it may tear. *Less input lag* lets no picture wait to be drawn, so a press shows sooner; it can cost speed on slow PCs. Until you choose something, everything stays as it was. RecompLauncher has the VSync setting too.
- **Windows:** when only the start program is ended, for example in the Task Manager, the setup or the game behind it ends too. Before, it went on unseen, and the next start had to wait or was refused. Ending it while the game is saving can lose that save, so please quit the game through F1.
- **Windows:** an editor that you opened with the key file from the F1 menu can no longer be closed together with the game. Before, this could happen when the game was started right after its setup in one go.
- **Linux and macOS: nothing goes on after the game is closed.** The game sometimes compiles a small part of itself while you play. If you closed it at that moment, the compilers went on without it. Now they end with the game.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the ISO at hand. Your memory card, keys, settings and quick saves stay, and so does the folder.

### Start here

You need your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.3/BattleGear3-Windows-x64.exe), run it, select the ISO and choose a folder for the game. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.3/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.3/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.3/README.md#download). Windows downloads its tools on first use, and so does Linux if the system lacks them. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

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

On a controller the classic layout is the default: Cross accelerates and Square brakes, or the right stick up and down. With `--controls racing-triggers` the right trigger accelerates and the left trigger brakes. Both are analog; the gears of a manual gearbox are then on Select with a shoulder button. A wheel layout is available with `--controls wheel`; its pedals are analog too. Keep the key pattern in the game's options at A, its default: in other patterns the keys and triggers can do something else.

Main Race asks once for the Entry ID and Password printed in the game's manual.

### What I tested

**I have not played this version by hand.** Test programs did all of this without a screen, on Linux unless it says otherwise:

- **The new page in F1,** in a window on an NVIDIA card with real key presses and a small program of my own: VSync, window size, less input lag and show speed change at once and are kept. A size larger than the screen is left out.
- **Less input lag** with the real game from a saved race: quick save, quick load, full screen, a hidden window and quitting work with it on and off, and it does not change what the game computes. With WebGPU, the usual way to the window, I tested that with a driver that draws on the processor; on the NVIDIA card the pictures went through SDL. On a busy server, where drawing was slower than the game, my small program answered a key after 171 ms instead of 326 ms; the race ran at 6.2 instead of 7.0 pictures a second. **I have not measured it on a computer that runs the game at full speed.**
- **The folder choice and the clean-up on Windows,** on GitHub's Windows machine with a made-up program in place of the game: choosing, moving, folders that cannot be written to, a running game that must not be moved, and the tools that come back for a new setup. Under Wine the finished program set the real game up in a folder named "New place [2] Ł И", and it started from there.
- **Closing the game while it compiles,** with the real game on Linux: closed, ended by force and after a crash. Before, three compilers were left each time, now none. I have not tried that on Windows or macOS with the game.
- **What the clean-up leaves,** with the real disc on Linux: the game still compiles vector programs that the setup did not know, and the pictures stay the same.
- **A start with every choice that RecompLauncher offered in 1.0.2,** with the files of that version. A test program ran the launcher's commands. The new VSync setting was checked only as a start option of the port.
- **In the game's window** on an NVIDIA card, with the files of 1.0.2 and real key presses: accelerating, steering, braking and changing the view in a race, the F1 menu, ending the race with Escape, and full screen. The handbrake was pressed with 1.0.0 only. The gear keys follow the game's own controller page; my test races had an automatic gearbox.
- **The Windows program:** under Wine it accepts my disc and refuses two other games and a file without a disc. On a Windows 11 PC, with a made-up program in place of the game, it does not hand on the input that Windows refused in 1.0.0. **Nobody has yet tried the whole way from RecompLauncher into the game on a PC with that error.**
- **The way from power-on into a race:** the game timing and the sound data are the same in 1.0.2 as in 1.0.1, and only single pixels of the picture differ. This version changes neither the game's code nor its vector programs.
- **A whole Quick Race** of three laps on an NVIDIA card: with 1.0.2 the same lap times and sound data as 1.0.1. I compared the three pictures that differ most and saw no difference.
- **Changing the scale while driving,** in the F1 menu, from 1x to 4x and back. The pictures look right at every scale. With the other scales left out at the start, as FXC now does it, the first switch to each of them took about 6 seconds on a busy server and later ones half a second. That was Vulkan on Linux. **The FXC compiler itself was not tried.**
- **The vector programs** also in a second Quick Race on the hill, two time attacks and a Main Race against a rival, without the graphics card: the game timing is the same as before.
- **The new setup lines:** in a complete setup with two compile jobs on a busy server, without a graphics card, the longest time without news was 29 seconds. Closed by force at two steps, it left nothing running, and the next setup finished. On macOS I have not tried that.
- **A second start** while the real game was running, on Linux: refused at once, and the first game went on. On Windows 11 only the locks were tested, with small programs in place of the game.
- With 1.0.0, an untouched key file of 0.1.3 was replaced by the new keys. The controller test passes in every layout, also with the community's list.
- With 1.0.0 and without a usable graphics card the game started, showed the note for 12 seconds and drew about 5 pictures a second by my estimate for two slow cores.
- With 0.1.3 and older builds: the whole setup ran on a Linux server with only the programs that SteamOS has. A test program finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival; the car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.

The packages for all three systems are built and checked on GitHub's machines without game data. One player wrote that 0.1.3 works on Windows after the corrected disc check, and another that it works great on SteamOS with Radeon graphics.

### Known limits

- With FXC on Windows, I do not know how long the game stands still at the first switch to another scale.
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

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.3/docs/ACCEPTANCE.md)
