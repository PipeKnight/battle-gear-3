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
- A complete beginner race with pad input only (`tools/drive.py` follows a rival's path), on
  the graphics card backend: FINISH, 5th of 5, 3:21.336 (1:10.661, 1:03.915, 1:06.760). The
  result screen, the retry menu and a restarted race follow. No missing code entries.
- Mountain course (Quick Race, fifth course, forward direction, 470 m of height in
  the menu): the first 28 seconds go downhill from 331 m to 313 m and the car stays on the road.
- Main Race registration on a formatted private card: name, region, and the Entry ID and
  Password printed in the game's manual (the same for every copy, according to the owner).
  `tools/drive.py --register FILE` types them from a private file. The game accepted them,
  took one car for each class A to D and created `BISLPM-65434.GAMEDAT` (12 files); the
  card structure check passes.
- After a cold start with that card, Main Race skips registration and shows its menu with the
  saved car. The menu offers My Garage, **Time Attack**, Battle Gear, Network and Exit;
  Event Race is disabled.

- The recorded inputs (`--inputs`) replay the race without the driver: all 134 pictures match.
- Graphics card and software renderer from one saved state, 24 pictures of the same race:
  the card leaves the top two rows black. In the four pictures checked by row, no other row
  differs visibly. Small HUD and menu text has missing lines in both renderers.
- Race sound, 47 s from the sound chip at 48 kHz: never silent for 20 ms, 69 clipped
  samples. It was measured, not listened to or compared with a console.
- Time Attack offers the same six courses in both directions, with or without a ghost. The
  mountain course starts with a 95 s countdown; each checkpoint adds 45 s.
- A complete downhill time attack (mountain course, forward, Honda Fit AT, software renderer):
  FINISH, **5:06.414** with 3.60 s left (0:59.174, 1:58.127, 2:54.363, 3:46.614, 4:27.348).
  5.7 km, from 331 m down to 13 m. The driver followed a stored path with pad input only and was
  at most 6.5 m from it. No missing code entries.
- The same course in Quick Race against three rivals (Honda NSX, software renderer): FINISH,
  4th of 4, 4:29.037, 10.5 s behind the winner; the replay starts afterwards. No missing code entries.
- Crests in the time attack drive: the slope changes by at most 4 percentage points within a second
  (frame 9388, 90 km/h). Pictures around four of the five strongest crests show the car on the
  road. Where this drive and the Quick Race drive pass within 2 m of each other, their
  heights differ by at most 0.14 m.
- The game asks whether to save the ghost data; the cursor starts on No. After Yes, the card holds
  the time (306414 ms). After a cold start with that card, the game reports the ghost data as
  loaded, and the ghost car starts beside the player and drives away on the course map.
  The course list itself showed no best time for the first course; other record screens were not opened.

- The recorded inputs replay the whole time attack without the driver: all 114 pictures and the
  state saved at frame 26400 match. The first 3,600 frames were also replayed fully drawn: the
  20 pictures match.
- Long runs can skip drawing (`--draw-every N`, [test-skip-draw.patch](../patches/test-skip-draw.patch)).
  Checked over 7,950 frames against full drawing: same inputs, path, card and 44 pictures; the saved
  states differ only in the graphics chip section.

## Not observed

- A race against rivals in Main Race.
- What happens to the time when the ghost data is not saved.
- Sound by ear, and movie sound.
- Comparison with a console or another emulator. In the countdown each digit
  is drawn four times across the screen ("5555" to "1111"); this may be the original effect.
- Speed on an idle machine. `tools/perf.py` is ready and ran through on the busy server; it reaches the
  same main memory and cycle count at frame 6750 and 6760 as a normal replay. The rivals are close
  for the first 5 s only.
- A window, wheels, other platforms.

## Next step

1. Race against rivals in Main Race.
2. Decide what the 41 unsupported delay slots are, and compare the countdown and
   `R8.ADS` with another copy of the disc or PCSX2.
