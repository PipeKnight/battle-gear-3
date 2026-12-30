Draft, not released.

### Changes since 1.0.2

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything of the game is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less than half the space on Windows.** After the setup, whatever only the setup needed is deleted. The game stays playable while that happens. When a later update has to compile the game again, about 115 MB of tools are downloaded once more; the program says so first.
- **From RecompLauncher nothing changes:** it already keeps the game's files in the game's own folder.
- **New in the F1 menu: Display settings,** with full screen, window size, VSync, less input lag and the pictures a second in a corner. A change counts at once and is kept. With VSync off a picture no longer waits for the screen, but it may tear. *Less input lag* lets no picture wait to be drawn, so a press shows sooner; it can cost speed on slow PCs. Until you choose something, everything stays as it was. RecompLauncher has the VSync setting too.
- **Windows:** when only the start program is ended, for example in the Task Manager, the setup or the game behind it ends too. Before, it went on unseen, and the next start had to wait or was refused. Ending it while the game is saving can lose that save, so please quit the game through F1.
- **Windows:** an editor that you opened with the key file from the F1 menu can no longer be closed together with the game. Before, this could happen when the game was started right after its setup in one go.
