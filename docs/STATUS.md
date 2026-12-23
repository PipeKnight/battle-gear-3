# Status

23 December 2026. Linux x64 server, headless runner, software renderer,
interpreted vector programs, fixed clock (1 January 2004), no memory card.

## Disc

| Item | Value |
| --- | --- |
| Image | 1,580,859,392 bytes, SHA-256 `002d848aedae1dd4418a2e2b9cc4c08ae8b8cdb0842a9686d1438f64860e418a` |
| Boot program | `SLPM_654.34`, version 1.02, NTSC, 3,500,508 bytes, SHA-256 `55b049ae6f049b6ed8a2892c57307f8700818f3e0763bad3ea19fbdb2e9358c6` |
| Contents | 151 files, empty volume name. `BG3ZPACK.ARC`, `CORE1.BIN`, `CORE2.BIN`, ADS music, PSS movies |
| Second program | `NET/NET.ELF` (network setup), SHA-256 starts `02211bb53fa6`. **Not translated.** |
| IOP | `DNAS271.IMG` and 24 modules in `IRX/`, including `LGDEV.IRX` 1.08 (Logitech wheel driver), `USBD.IRX` and the network stack |

The serial matches the plan. Whether this image equals a known good dump of
version 1.02 has not been checked. The game looks for `BGM\R8.ADS`, which is
missing from this image; it is unknown whether the original disc has it.

## Translation

92 units, 34,951 dispatch entries. The scanners added 267 seeds; the translator
rejected 45, and 35 have no dispatch entry. There are 41 unsupported delay
slots, all inside the program's code segment. No run reached one. Whether they
are data among the code or real instructions is not established.

## Observed

- Boots to the "no memory card" question. Up, then Circle, continues without a card.
- Taito and Nextech logos, warnings, opening movie, title screen, main menu
  (Quick Race, Main Race, Options). Text and movie pictures are readable.
- Quick Race → Normal Race: maker, car (Honda NSX), transmission, beginner course,
  direction, music, race type and rival level can all be selected.
- The race starts. With Cross held and no steering, the car reaches 132 km/h,
  runs along the edge of the bridge and slows to about 22 km/h. HUD, map, mirror and
  four rivals are drawn. The race clock advances 5.0 s in 300 frames.
- A cold boot with the same input gave the same 110 pictures and the same
  32,440,346,345 cycles as the run resumed from a saved state at frame 2990:
  [quick-race.sha256](../tests/quick-race.sha256). No missing code entries in any run.
- Main Race without a card (Cross skips the check) opens player registration.
  Four characters of a name can be entered.

```sh
python3 tools/probe.py IMAGE.iso --frames 6600 --every 60 --press 180:up:8 \
  --press 240:circle:8 --press 2010:start:8 --press 2520:start:8 \
  $(for f in 3000 3180 3420 3660 3900 4140 4380 4620 4860; do echo --press $f:circle:8; done) \
  --press 5100:cross:1500 --reference tests/quick-race.sha256
```

## Not observed

- A finished race, a result screen, steering or braking, any downhill course,
  or a recorded finish time. The time attack has not been located in the menus.
- Main Race beyond the name entry; memory card loading and saving.
- Sound. No audio was captured or judged.
- Comparison with a console or another emulator. In the countdown each digit
  is drawn four times across the screen ("4444"); this may be the original effect.
- GPU rendering, compiled vector programs, a window, speed, wheels, other platforms.

## Next step

1. Finish registration (name, region, ID, password) on a private card, save a state
   in the Main Race menu and look for the time attack there.
2. Drive a downhill course with recorded steering, first by testing left and right
   against the picture, and check crests and the finish time.
3. Decide what the 41 unsupported delay slots are, and compare the countdown and
   `R8.ADS` with another copy of the disc or PCSX2.
