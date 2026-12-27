**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Battle Gear 3, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

### Changes since 0.1.3

- **New default keys, made for driving.** W A S D or the arrow keys drive and move through the menus, Space is the handbrake, Enter chooses and Escape goes back. Before, the brake was on B and the left mouse button. If you never changed a key, you get the new ones by themselves; if you changed any, all of yours stay, and F1, Change keys can put back the default keys.
- **How to leave the game:** a short note at the start says that F1 opens the menu, where you can quit. F1 also holds the game during a race, which the game itself cannot do.
- **More controllers:** many more get their right button layout at once, from the list that the community keeps for over two thousand models and systems, for example 8BitDo pads in D-input mode. A controller that is not on the list now joins when you press a button on it. If a button is in the wrong place, F1, Change keys swaps it.
- **Lost controllers:** a controller that comes back, after an empty battery or a loose cable, belongs to the same player as before. A message says that it is gone or back. The game does not pause by itself then; the keyboard works meanwhile.
- **Computers without a usable graphics card:** where the graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013 on Windows, the start could crash. Now the processor draws the picture and a note says why. That is too slow to play.
- **Setup on slow or busy computers:** if the vector programs cannot all be prepared, the setup now finishes and says so. The game compiles the rest while you play and can stutter then. Before, the setup stopped with an error.
- **RecompLauncher** opens the game directly. On Windows no empty console window stays beside it; it can still flash for a moment.
- **Folder names:** the setup no longer stops in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)". On Linux systems without build tools, square brackets, a comma or a colon in the path work too; the tools then go to `~/.local/share/game-build-tools`.
- **Saving:** the memory card is copied in small steps before it is written in the background, so that a save should hold up the game less.
- **Logs** now say when a second ran too slowly and what the processor was doing. If the game is slow for you, that line helps me.

**Coming from an older version:** start the new version with the same ISO. It runs the setup once more, which takes as long as the first time, and removes the old compiled game. Your memory card, keys and quick saves stay.

### Start here

You need your own **Japanese PS2 disc image of Battle Gear 3 (バトルギア3, SLPM-65434, version 1.02)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.0/BattleGear3-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.0/BattleGear3-Linux-x64.AppImage) or extract the tarball and run `BattleGear3/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/battle-gear-3/releases/download/v1.0.0/BattleGear3-macOS-arm64.dmg) and copy BattleGear3 to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.0/README.md#download). Windows downloads its tools on first use, and so does Linux if the system lacks them. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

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

- With this version, in the game's window on an NVIDIA card and with real key presses: accelerating, steering, braking, handbrake and view in a race, and moving, choosing and going back in the menus. The gear keys follow the game's own controller page; my test races had an automatic gearbox.
- An untouched key file of 0.1.3 was replaced by the new keys. The controller test passes in every layout, also with the community's list.
- Without a usable graphics card the game started, showed the note for 12 seconds and drew about 5 pictures a second by my estimate for two slow cores.
- With 0.1.3 and older builds: the whole setup ran on a Linux server with only the programs that SteamOS has. A test program finished a beginner race, a downhill time attack, a downhill Quick Race and a Main Race against a rival; the car, the best time and its ghost were still there after a restart. It also drove the start of all six Quick Race courses in both directions, and no part of the game's code was missing.

The packages for all three systems are built and checked on GitHub's machines without game data. One player wrote that 0.1.3 works on Windows after the corrected disc check, and another that it works great on SteamOS with Radeon graphics.

### Known limits

- I have not tried a real Windows PC with the whole setup, a real Mac, a real Steam Deck, AMD or Intel graphics cards, or real controllers and wheels.
- Nobody of the project has checked the picture on a screen or the sound from speakers.
- Starting the game through RecompLauncher itself is untested; a test program ran the launcher's commands.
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

[Setup and controls](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/battle-gear-3/blob/v1.0.0/docs/ACCEPTANCE.md)
