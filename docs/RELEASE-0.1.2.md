This version is in development. These notes grow with it.

### Changes since 0.1.1

- **NVIDIA cards on Linux:** a start could stay at about 20 pictures a second in the menus. The game now notices this and uses another way to the card, after which the menus ran at full speed. The race's textures now change over too; without that, a race stayed slow. The fault has not come back in tests since, so the race speed after a real change is not measured yet. Versions 0.1.0 and 0.1.1 have this fault; starting the game again helps there.

### Known limits

- Those of [version 0.1.1](https://github.com/PipeKnight/battle-gear-3/releases/tag/v0.1.1), but the speed of a race start has been measured since: four slow cores and a fast graphics card hold full speed up to 3x, and at 4x it drops below full speed at times. Two cores are enough on average up to 3x, but not for every picture.
