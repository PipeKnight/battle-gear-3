# Status

23 December 2026. Linux x64 server, headless runner, fixed clock (1 January 2004).
The first runs used the software renderer and interpreted vector programs; the
driven runs below use compiled vector programs.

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
- Driven with pad input only (`tools/drive.py` follows a rival's path): two laps of
  the beginner course on the graphics card backend, 1:10.661 and 1:03.915, with
  steering and corner speeds. The run ended in the third and final lap. No missing code entries.
- Mountain course (Quick Race, fifth course, forward direction, 470 m of height in
  the menu): the first 28 seconds go downhill from 331 m to 313 m and the car stays on the road.
- A formatted card inserted at the main menu is accepted by Main Race. Nothing has been saved to it yet.

## Main Race is blocked

Registration asks for a name, a region, an Entry ID and an Entry Password. Name
and region work. The help line says that the ID and password are printed in the
game's manual, and "continue to car selection" stays disabled without them. They
belong to the owner's copy, so they are not guessed, looked up or patched around.
Without them there is no save to test: Options has only game and network settings.

Assumption, not seen: the time attack is behind this registration. Quick Race
offers only Normal Race and VS Race.

```sh
python3 tools/probe.py IMAGE.iso --frames 6600 --every 60 --press 180:up:8 \
  --press 240:circle:8 --press 2010:start:8 --press 2520:start:8 \
  $(for f in 3000 3180 3420 3660 3900 4140 4380 4620 4860; do echo --press $f:circle:8; done) \
  --press 5100:cross:1500 --reference tests/quick-race.sha256
```

## Not observed

- A finished race, a result screen, a complete downhill course or its finish time.
- Main Race beyond registration, the time attack, memory card loading and saving.
- Sound. No audio was captured or judged.
- Comparison with a console or another emulator. In the countdown each digit
  is drawn four times across the screen ("5555" to "1111"); this may be the original effect.
  The small course data text in the course menu has missing lines with the software renderer.
- A comparison of graphics card and software pictures, a window, speed, wheels, other platforms.

## Next step

1. Finish the three laps and the downhill course in Quick Race; check crests and the finish time.
2. With the Entry ID and Password from the manual: register on a private card, look for
   the time attack, then restart and load the card.
3. Decide what the 41 unsupported delay slots are, and compare the countdown and
   `R8.ADS` with another copy of the disc or PCSX2.
