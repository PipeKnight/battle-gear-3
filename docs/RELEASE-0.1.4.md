This version is in development. These notes grow with it.

### Changes since 0.1.3

- **Linux systems without build tools:** the setup now also works if the path of the data folder has square brackets, a comma or a colon in it. The tools then go to `~/.local/share/game-build-tools`.
- **Folder names:** the setup no longer stops in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- **Windows with RecompLauncher:** no empty console window stays beside the game. It can still flash for a moment.
- **Saving:** the game's memory card is prepared for writing in small parts instead of all at once. The card itself is the same as before.
- **More controllers:** many more get their right button layout at once, from the list that the community keeps for over two thousand models and systems, for example 8BitDo pads in D-input mode.
- **Unknown controllers:** a controller without a known button layout now joins when you press a button on it and gets the usual layout. If a button is in the wrong place, F1, Change keys swaps it.
- **Lost controllers:** a controller that comes back, after an empty battery or a loose cable, belongs to the same player as before. A message says that it is gone or back. The game does not pause
  by itself then; the keyboard works meanwhile.
- **Computers without a usable graphics card:** where the graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013 on Windows, the start could crash. Now the processor draws the picture
  and a note over it names the cause. Without such a card the game is too slow to play.

### Known limits

- Those of [version 0.1.3](https://github.com/PipeKnight/battle-gear-3/releases/tag/v0.1.3). Since then one player has reported that 0.1.3 works after the corrected disc check of the Windows version, and another that it works well on SteamOS.
