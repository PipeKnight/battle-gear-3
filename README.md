# Battle Gear 3: static recompilation

An independent, early port of Battle Gear 3 (Taito, 2003, Japan `SLPM-65434`)
for PS2. It is in development: there is no player download. See
[what has been observed](docs/STATUS.md) and [open checks](docs/ACCEPTANCE.md).

The tools read your own disc image, translate its Emotion Engine program on
your computer and run it with a pinned PS2 runtime. The repository contains no
game data. Keep the disc, generated code, captures and saves private (`local/`).

## Build and boot on Linux

Python 3.10+, Git, curl, CMake, Ninja, SDL2 development files and Clang 18.

```sh
export CXX=clang++-18
python3 tools/disc.py IMAGE.iso local/game --inventory
python3 tools/build.py --disc IMAGE.iso
python3 tools/probe.py IMAGE.iso --frames 600
```

`probe.py` runs without a window, sound device or memory card, with a fixed
clock and the software renderer. It writes pictures, their SHA-256 list, the
log and `result.json` to a new `local/probe-*` folder.
`--draw-every N` with `--every N` shortens long software runs, `--gs vulkan` uses the graphics card, `--sound` records the sound, and `--memcard` works on
a copy of a card. `--drive "--follow 3"` drives along a rival's path with ordinary pad
input and writes `inputs.txt`; `--inputs inputs.txt` replays that without the driver.
`--reference SHA256SUMS` compares the frames that both lists have, and fails when there are none.
`tools/perf.py IMAGE.iso` times 20 s of a race start on the graphics card, at 1x and 2x, on all allowed
cores and on two; it needs an idle machine and the private state `local/grid.state` (frame 5560).
`tools/build.py --simd auto|avx2|sse4.1|sse2` picks the instruction set and `--build FOLDER` a second build
folder; the build also compiles the first vector unit's programs from your disc (`tools/vu0.py`).
`python3 -m unittest discover -s tests` needs no disc.

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1)
  by exoteric33, based on ps2-web-recomp by Samir Nuri: translator, runtime and
  renderer. [Local patches](patches/order.txt) carry the shared PS2 racing fixes.
- The driver hook ([test-driver.patch](patches/test-driver.patch)) and the method of
  following a rival come from the sibling project Enthusia Professional Racing.
- `tools/perf.py` is adapted from the Bomberman Kart project; its method comes from The Fast and the Furious.
- The switch that skips drawing ([test-skip-draw.patch](patches/test-skip-draw.patch)) comes
  from the Racing Battle project.
- Further shared patches come from the sibling projects WRC 3, WRC 4, Wangan Midnight, Bomberman Kart,
  Kaido Battle 2, Enthusia Professional Racing, Racing Battle and The Fast and the Furious (held textures,
  SSE4.1 and AVX2 builds).
- The `upstream-*.patch` files and `iop-start-args.patch` bring in later MIT commits of ps2-native-recomp by ripsnort,
  exoteric33, Stilgear and AsuraSerph; each file names its commits.
- [GT4Recomp](https://github.com/AlexWooz/gt4-staticrecomp/tree/fa4ce44e6083b317110bb82a3e63d9c3d023953c)
  by João Alano and contributors: entry point scanners.

Unofficial fan project, unaffiliated with Taito or Sony Interactive Entertainment.
