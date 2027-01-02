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

This image has the size that redump.org lists for the disc, but not its checksums (CRC-32 `5766a2ce` here, `4a5de185` there), so some of its data differs
from a verified copy; where is not known. The boot program has the checksum under which PCSX2 lists the game's patches (`AC9F1FC0`), so it should be the usual one.
Redump lists one version of the disc only, sold as SLPM-65434 and SCAJ-20055.

The game looks for `BGM\R8.ADS`, which is
missing from this image; it is unknown whether the original disc has it.

## Translation

92 units, 34,951 dispatch entries. The scanners added 267 seeds; the translator
rejected 45, and 35 have no dispatch entry. There are 38 unsupported delay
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
  32,440,346,345 cycles as the run resumed from a saved state at frame 2990. No missing code entries in any run.
  The same input is now the setup's unseen run ([prepare.route](../tests/prepare.route)). With the current patches 30 of
  the pictures differ in at most 196 pixels by one or two colour steps, so [quick-race.sha256](../tests/quick-race.sha256) was renewed.
- A complete beginner race with pad input only (`tools/drive.py` follows a rival's path), on
  the graphics card backend: FINISH, 5th of 5, 3:21.336 (1:10.661, 1:03.915, 1:06.760). The
  result screen, the retry menu and a restarted race follow. No missing code entries.
- Mountain course (Quick Race, fifth course, forward direction, 470 m of height in
  the menu): the first 28 seconds go downhill from 331 m to 313 m and the car stays on the road.
- Main Race registration on a formatted private card: name, region, and the Entry ID and
  Password printed in the game's manual (the same for every copy).
  `tools/drive.py --register FILE` types them from a private file. The game accepted them,
  took one car for each class A to D and created `BISLPM-65434.GAMEDAT` (12 files); the
  card structure check passes.
- After a cold start with that card, Main Race skips registration and shows its menu with the
  saved car. The menu offers My Garage, **Time Attack**, Battle Gear, Network and Exit;
  Event Race is disabled.

- The recorded inputs (`--inputs`) replay the race without the driver: all 134 pictures match.
- Graphics card and software renderer from one saved state, 24 pictures of the same race:
  the card leaves the top two rows black. In the four pictures checked by row, no other row
  differs visibly. Small HUD and menu text has missing lines in both renderers: these
  pictures hold one field each, see below.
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

- Main Race, Battle Gear mode, class D, Honda Fit against one rival (Nissan March), 3 laps with pad
  input only (software renderer): FINISH, 4:00.153, 9.469 s behind, "LOSE" (1:18.476, 1:19.522,
  1:22.155). No missing code entries. A win was not tried.

## Speed

The game needs 60 frames per second, 16.7 ms per frame. An older SSE2 build ran the race start at about 35 on
slow cores (1x and 2x alike). The emulation thread was the limit: about 70% of its time went into interpreting
programs of the first vector unit, about 3,300 calls per frame.

- `tools/vu0.py` takes that unit's 4 KiB program block from the player's boot program and compiles it with the
  build ([vu0-image.patch](../patches/vu0-image.patch)).
- Several of the programs share an ending that jumps through a register;
  [vu0-fixed-jumps.patch](../patches/vu0-fixed-jumps.patch) lets the generator follow it. All 11 start addresses compile.
- [vu0-fast-calls.patch](../patches/vu0-fast-calls.patch) adds four lanes at once with AVX2 and leaves out the
  safety copy (6 of the 11 programs) and the loop check (5 of 11) where they cannot matter.

| Build, 1x, busy machine | Emulation thread, CPU ms per frame | Average fps |
|---|---|---|
| Interpreted programs | 37.3 | not comparable |
| Compiled programs | 18.2 | 47.2 |
| and faster calls | 15.6 | 53.4 |
| and 14 more shared patches | 14.3 | 48.0 |

These figures come from a shared machine and are only a hint: other programs move the average fps more than
the CPU time (the last build also needs less graphics thread time, 6.8 instead of 8.0 ms).

Measured on a quiet machine with the build of the last row (in brackets: without its 14 patches), on slow cores
(E-cores of a desktop processor), 1,194 frames of the race start:

| Cores | Resolution | Average fps | 1% low | Frames over 16.7 ms |
|---|---|---|---|---|
| 8 | 1x | 96.7 (93.0) | 88.5 (84.4) | 0 (0) |
| 8 | 2x | 92.8 (84.2) | 70.1 (66.0) | 2 (1) |
| 2 | 1x | 76.8 (74.3) | 42.4 (41.6) | 143 (184) |
| 2 | 2x | 64.1 (61.2) | 34.9 (34.3) | 474 (602) |

Version 0.1.0 on the same slow cores, 1x, 25 December 2026, machine otherwise idle, same 1,194 frames. The picture was not shown in a window, so that step is missing here:

| Cores | Average fps | Middle frame | Slowest 5 % / 1 % from | Worst frame | 1% low | Frames over 16.7 ms |
|---|---|---|---|---|---|---|
| 4 | 121.1 | 8.2 ms | 8.8 ms / – | 9.0 ms | 111.6 | 0 |
| 2 | 97.9 | 9.3 ms | 15.0 ms / 17.9 ms | 19.2 ms | 54.1 | 31 |

The program of version 0.1.1 on the same slow cores with an NVIDIA RTX 4000 SFF Ada, 25 December 2026, machine otherwise idle: 669 pictures of the same race start, without the speed
limit, drawn straight to a window of 64x48. 60 pictures a second are full speed; 16.7 ms is the time for one.

| Resolution | Cores | Average fps | Slowest 5 % | Slowest 1 % | Worst picture | Over 16.7 ms |
|---|---|---|---|---|---|---|
| 1x | 2 | 86.3 | 56.9 | 50.5 | 20.3 ms | 19 |
| 1x | 4 | 120.6 | 113.9 | 112.7 | 8.9 ms | 0 |
| 1x | 8 | 123.5 | 116.9 | 115.7 | 8.7 ms | 0 |
| 2x | 2 | 76.4 | 51.0 | 45.3 | 24.5 ms | 84 |
| 2x | 4 | 115.5 | 81.6 | 69.3 | 17.1 ms | 1 |
| 2x | 8 | 123.0 | 116.1 | 114.0 | 9.1 ms | 0 |
| 3x | 2 | 69.4 | 44.5 | 40.6 | 25.6 ms | 178 |
| 3x | 4 | 102.3 | 70.9 | 60.4 | 18.3 ms | 2 |
| 3x | 8 | 106.4 | 78.7 | 75.4 | 14.1 ms | 0 |
| 4x | 2 | 56.4 | 39.0 | 35.3 | 31.1 ms | 407 |
| 4x | 4 | 68.2 | 51.1 | 46.5 | 22.3 ms | 263 |
| 4x | 8 | 68.8 | 52.5 | 51.4 | 19.6 ms | 259 |

The slowest 5 % and 1 % are rates over those pictures alone. In this scene four slow cores stay above full speed up to 3x, and 4x drops below it on any number of cores.
On two cores the slow pictures at 1x are not harder ones: each picture needs 23 to 25 ms of processor time on two, four and eight cores alike, and without the limit the
threads take the two cores in turns, so that the work of neighbouring pictures bunches up. At the game's own speed there is room for that: in version 0.1.0 at 1x, without a window, every one
of 1,134 pictures came 16.7 to 16.9 ms after the one before. Two cores at the game's own speed have not been measured with 0.1.1 or above 1x.
The card itself works 2.3 ms on a picture at 1x, 3.0 at 2x, 5.2 at 3x and 8.8 at 4x, at 2.2 GHz (1.6 GHz at 1x). At 4x with a full 1920x1080 window
it takes 11.9 ms at 1.6 GHz. All three field patches together cost at most 0.3 ms of that. Other scenes were not measured.

CPU time per frame at 1x without the 14 patches: emulation thread 10.8 ms, second vector unit 8.7 ms, graphics 5.3 ms (8.4 ms at 2x). Eight
slow cores are enough. On two, the average is above 60, but long frames remain.
The figure of 35 includes SDL drawing the picture on the processor, which a player's window does not do;
`tools/perf.py` now switches that off.

With `PS2_VU0_VERIFY=1` every compiled call is compared with the interpreter: 16.9 million calls in a race
start (1,640 frames), a time attack start (2,340) and the start of a Main Race (1,600), no mismatches, none
interpreted. Boot to the garage starts no program on this unit. The generator's tests pass with SSE2 and
AVX2; the game itself has run with this patch stack only as an AVX2 build.

A replay of the whole time attack (26,400 frames) gives the same 114 pictures and the same final state with and
without the faster calls. Against the stack before the shared patches, main memory is the same; 43 bytes
of the state differ outside it, among them clock times a few cycles apart in the I/O processor's part (not traced
to one patch). [texel-rounding.patch](../patches/texel-rounding.patch), a deliberate rendering fix,
changes 15 of the 114 pictures, in 2 to 12 pixels by one colour step each; without it all 114 match.

The 14 patches from `build-simd` to `upstream-vif-lost-stream` in the [patch order](../patches/order.txt) keep all 114
pictures, the cycle count and main memory of that replay. Two bytes of the state change: the lasting division
flags of both vector units, which `upstream-vu-divide-flags` sets on purpose. The 5.4 million calls of the race
start still match the interpreter.

## Shared patches left out

- `vu-program-order.patch` (WRC: Rally Evolved) sorts the folder from which `vurecomp` reads vector programs. This setup gives it no folder, only the program block of the
  first vector unit with eleven fixed start addresses (`tools/vu0.py`), so the order of files cannot change the result.
- `focus-input`: `riding-input` already contains the same changes.
- `gs-native32`: does not fit this patch stack. `z-parallel-draw` needs it and only helps Windows with
  Intel graphics.
- `z-intel-dx12-draw`: needs `gs-native32` too; without it the Windows build stops at an unknown name.
- `upstream-vu0-four-lanes`: `vu0-fast-calls` changes the same lines for the same purpose.
- `upstream-decode-rows`: the version that goes with `decode-index` is still to be added.
- `upstream-vu1-*`, `upstream-vu0-poll-loops` and `vu1-processor-cleanup`: they change the same generator code as the
  `vu0-*` patches and need merging first.
- Achievements and multitap: separate features, not fixes.

## Packages and player setup

`tools/desktop.py` is what players start: it checks the disc, compiles the game, plays the start of a race unseen to prepare
the vector programs, and starts the game. `tools/package.py` makes the packages; they hold no game data. On Linux, with
the unpacked package and my disc:

- The setup finishes in 11 minutes on four slow shared cores and takes 210 MB. It needs no memory card: the
  unseen run answers the game's question about it and reaches the race. Its clock is fixed, so the date does not matter.
- It prepares 22 vector programs, as many as a race and a time attack together needed before.
- The package's own test passes: a made-up program runs headless and in a window (SDL's dummy screen), and the
  controller test passes for the classic, racing trigger and wheel layouts.
- `tools/check_profile.py` plays the launcher's part with the AppImage: a wrong file is refused, the game starts with every
  setting, and memory card and `keys.ini` are where the profile says.

**Version 0.1.0**, checked on 25 December 2026 with the published AppImage, before it was published:

- The checksums match. Version, profile, icon, tools and runtime sources are those of commit 02e7cfa.
- A different PS2 game and a file that is not a disc are refused. The setup in an empty folder and eight starts, with the defaults and with
  each of the seven launcher choices, took under 7 minutes together.
- The runner it built replays the way from power-on into the race: 110 pictures equal the reference.
- The memory card of the finished time attack is recognised at the profile's place and stays unchanged. From a copy of it the game loads the
  ghost. 98 of 105 pictures of that run differ from an older one in at most 200 of 229,376 pixels, the others in at most 368, at the edges of the course map.
- All this ran without a visible window and with the software renderer. The `.tar.gz` holds the same files and starts; no setup was done with it.

**Version 0.1.1**, checked on 25 December 2026 with the published AppImage, before it was published:

- The checksums match. Version, profile, icon, tools and runtime sources are those of commit 3ef1f09. The Windows program, the macOS ZIP and the tarball hold the same sources.
- In an empty home folder it refused a wrong file, set the game up from the disc and started ten times: with the defaults, with each of the seven launcher choices,
  with its default data folder, and without a sound driver. The runner it built replays the way from power-on into the race: 110 pictures equal the reference.
- Over a home folder that the published 0.1.0 had set up, it ran the setup once more and removed the old compiled game. The memory card and a changed `keys.ini`
  stayed byte for byte the same. The game loads the ghost from that card, and a state saved by 0.1.0 goes on.
- Again without a visible window and with the software renderer.

**Version 0.1.2**, checked on 26 December 2026 with the published AppImage, before it was published:

- The checksums of all six files match. In the AppImage, version, profile, icon, tools and runtime sources are those of commit 3e2a278. The other files were not opened.
- In an empty home folder it refused a wrong file, set the game up from the disc without a usable graphics card and started ten times: with the defaults, with each of the
  seven launcher choices, with its default data folder, and without a sound driver. The runner it built replays the way from power-on into the race: 110 pictures equal the reference.
- Over a home folder that the published 0.1.1 had set up, it ran the setup once more and removed the old compiled game. The memory card, a changed `keys.ini` and a state
  saved by 0.1.1 stayed byte for byte the same. The state goes on, and the game loads the ghost from that card; the pictures of that way compare with the older run exactly as those of 0.1.1 did.
- With an NVIDIA RTX 4000 SFF Ada the setup's last step prepared the card in 19 seconds. The game then ran 2,100 frames in a window on a virtual screen and ended without an error.
  28 pictures of that screen show the logos, the notices, the title and the opening movie without a visible fault. The memory card stayed unchanged.
- Two checks had to be repeated because of faults in the test scripts, not in the game.

**Version 0.1.3**, checked on 26 December 2026 with the published files, before they were published:

- The checksums of all six files match. In the AppImage, version, profile, icon, tools and runtime sources are those of commit d19b757.
- On Windows 11 the finished EXE accepted the whole disc image and refused another disc and a file that is no disc. Only this check ran there. Under Wine with Wine-Mono the EXE
  also went past the check into the setup and refused the disc of another game; the setup ends there because Wine has no real PowerShell to fetch the build tools.
- Over a home folder that the published 0.1.2 had set up, the AppImage ran the setup once more and removed the old compiled game. The memory card, a changed `keys.ini` and a state saved by 0.1.2
  stayed byte for byte the same. The state goes on, and the game loads the ghost from that card, with the same picture differences to the older run as 0.1.2.
- In a window on a virtual screen with an NVIDIA RTX 4000 SFF Ada it ran 2,100 frames and ended without an error. 31 pictures of that screen show the logos, the notices and the opening movie without a
  visible fault. The memory card stayed unchanged.
- The setup in an empty folder ran with a package from the same program sources (df2c7df), see "Linux without build tools" below.

**Version 1.0.3**, published on 31 December 2026 from 6e910fd. Checked on the same day with the finished files:

- All six checksums match. The files hold what the commit holds; only the line ends of one licence notice differ. The Mac app was not started outside GitHub's machine.
- In an empty home folder, without a usable graphics card, the setup and a start with every choice of the launcher, VSync among them, took 1428 seconds on a busy server, with 96 vector programs ready. 110 pictures from power-on into a race match the reference.
- A folder that the published 1.0.2 had set up, with a card, changed keys, a settings file and a quick save, was updated in 915 seconds. All of these files stayed byte for byte the same and the old build was removed. The quick save goes on in both versions
  with the same game timing and seven equal pictures.
- In the window, on an NVIDIA card with real key presses: the quick save of 1.0.2 loaded in both folders; accelerating, steering, braking, the view, the F1 menu and the end of the race by Escape worked, a changed key accelerated, and a second start filled
  the screen. On the page "Display settings" VSync, less input lag and show speed changed at once and were kept. The server was busy and drew 3 to 17 pictures a second, so this says nothing about speed.
- The real game from the quick save through WebGPU on the same card, less input lag on and off: quick save, quick load, full screen, a hidden window and quitting, without a hang.
- The finished EXE, under Wine: it accepts the disc and refuses two other games and a file without a disc. In a folder named "New place [2] Ł И" it set the real game up in 676 seconds, deleted what only the setup needed, which left 443 MB and no temporary folder,
  and started the game for 300 frames.
- GitHub's machines passed the package check on all three systems.

**Version 1.0.2**, published on 31 December 2026 from 0774b1e. Checked on 29 December with the finished files of db4a81a:

- All six checksums match. The files hold what the commit holds. Against 1.0.1 only the start scripts, two tools, the version and the runtime sources of the six changed or new patches differ. The Mac app was compared from the ZIP; the DMG was not
  opened, and neither was started on a Mac outside GitHub's machine.
- In an empty home folder, without a usable graphics card, the setup and a start with every choice of the launcher took 724 seconds, with 96 vector programs ready. 110 pictures from power-on into a race match the renewed reference.
- A folder that 1.0.1 had set up, with the card of a finished time attack, changed keys, a settings file and a quick save of 1.0.1, was updated in 571 seconds. All of these files stayed byte for byte the same and the old build was removed. With that card
  1.0.2 and 1.0.1 drew the same 105 pictures from power-on to "ghost data loaded", with no clearly different pixel; with an empty card 65 of them look different.
- In the window, on an NVIDIA card with real key presses: the quick save of 1.0.1 loaded in both folders; accelerating, steering, braking, the view, the F1 menu and the end of the race by Escape worked, a changed key accelerated, and a second start filled
  the screen. The server was busy and drew 7 to 16 pictures a second, so this says nothing about speed.
- The finished EXE: under Wine it accepts the disc and refuses two other games and a file without a disc. On a Windows 11 PC, with a made-up disc and program, it hands on a usable input.
- GitHub's machines passed the package check on all three systems.

**Version 1.0.1**, checked on 29 December 2026 with the finished files, before they were published:

- The files hold what the commit holds. Against 1.0.0 only the tools, the version and the runtime sources of the four corrections differ.
- In an empty home folder, without a usable graphics card, the setup and a start with every choice of the launcher took 714 seconds, with 96 vector programs ready. 110 pictures from power-on into a race match the reference.
- A folder that 1.0.0 had set up, with the card of a finished time attack, changed keys, a settings file and a quick save of 1.0.0, was updated in 595 seconds. All of these files stayed byte for byte the same and the old build was removed. With that card 1.0.1
  and 1.0.0 drew the same 105 pictures from power-on to "ghost data loaded"; with an empty card 73 of them differ.
- In the window, on an NVIDIA card with real key presses: the quick save of 1.0.0 loaded in both folders; accelerating, steering, braking, the view, the F1 menu and the end of the race by Escape worked, a changed key accelerated, and a second start filled the screen. The server
  was busy and drew 13 to 25 pictures a second, so this says nothing about speed.
- The finished EXE: under Wine it accepts the disc and refuses two other games and a file without a disc. On a Windows 11 PC, with a made-up disc and program, it hands on a usable input where the published EXE of 1.0.0 gives errors 6 and 50.
- GitHub's machines passed the package check on all three systems, and on Linux and macOS the arithmetic test of `vu0-sums.patch`.

**Version 1.0.0**, checked on 28 December 2026 with the published files, before they were published:

- The checksums of all six files match. Version, profile, icon, tools and runtime sources of the AppImage and the tarball are those of commit e8b79ce, and the EXE in the Easy Setup ZIP is the portable one.
- Under Wine with Wine-Mono the finished EXE accepted the whole disc image, went past the check into the setup, and refused the discs of two other games and a file that is no disc.
- In an empty home folder, without a usable graphics card, the setup finished in 768 seconds, prepared 22 vector programs and said that the processor will draw the picture. The game started with every choice of the
  launcher's settings and without a sound driver. The way from power-on into a race gave the same 110 pictures as the reference.
- Over a home folder that the published 0.1.3 had set up, the AppImage ran the setup once more and removed the old compiled game. The memory card, a changed `keys.ini` and a quick save made by 0.1.3 in a race stayed byte for
  byte the same. An untouched `keys.ini` of 0.1.3 got the new keys. With that card 1.0.0 and 0.1.3 drew the same 105 pictures from power-on to "ghost data loaded"; with an empty card 73 of them differ.
- In a window on a virtual screen with an NVIDIA RTX 4000 SFF Ada: the note that names F1, a race from the quick save of 0.1.3 with the new keys and, in the updated folder, with the player's own key, the F1 menu holding the race, and
  Escape ending it. The pictures were looked at. The server was very busy, so the game ran at 10 to 16 pictures a second; this says nothing about its speed.
- Full screen shows the whole picture under a window manager (openbox), started that way and switched with F11. On an X server without one the picture is cut off, as in all earlier versions.
- One minute of a race started 580 sounds, at most 32 in a second. The engine sound that starts again many times a second, a fault found in the Tourist Trophy project, is not in this game.
- Not tried: a whole setup on a real Windows PC, a Mac, a Steam Deck, AMD and Intel cards, real controllers.

**Windows, under Wine only:** on 25 December 2026 the files inside the published 0.1.0 EXE set the game up from the disc on Linux with Wine, with
the build tools that the EXE would download. The Windows Python and compiler finished the setup in under 12 minutes on four shared cores, with all 22 vector
programs. The game then opened its window, showed the Taito logo, read the memory card, left it unchanged and ended after 1,500 frames. Started
directly and without a window, the Windows program replayed the way from power-on up to the race: 88 pictures equal the Linux ones; a time limit ended that
run at frame 5,280 of 6,600. All with the software renderer. The EXE's own launcher needs .NET, which this Wine does not have: its window, its downloads, the
graphics card, and a real Windows PC were not tested here.

**Windows refused the right disc up to 0.1.2** ([issue 1](https://github.com/PipeKnight/battle-gear-3/issues/1)): the EXE looked for the game's serial only in the first 1,024 sectors of the image.
On this disc the file with it, `SYSTEM.CNF`, lies at sector 524,735, behind two large files, so every right copy got "This is another disc". The check inside the setup was not affected, nor were
Linux and macOS, and the test under Wine did not use the EXE's own code. For 0.1.3 the EXE reads the disc's directory, as in the [WRC 3](https://github.com/PipeKnight/wrc-3) project. Checked on Windows 11
with the old and the new code, compiled as the package does it: an image with the three sectors that the check reads, at their real places, was refused before and is accepted now. The package build on Windows
repeats this with made-up discs. Both checks now say what they found: serial, version and, for a changed program, its size and the start of its SHA-256.

On 26 December 2026 the player who had reported the refusal wrote in the issue, after the release of 0.1.3, that the game is "working perfectly now". The report does not name the system, but only the Windows
EXE had this fault, so this is the first sign that the disc check, the setup and the game work on a real Windows PC. The player did not say which graphics card was used or which parts of the game were played.
No such setup was watched or measured by the project itself.

**The game did not start on Windows: "[WinError 50] The request is not supported"** (from 1.0.1): the fault came with 1.0.0. RecompLauncher starts the finished game with `--direct`. The EXE then closes its own empty console, but the number
of that console's input stayed behind and went on to Python. Python copies the input for every program whose output it redirects, and Windows refuses a number that no longer belongs to an input. Players reported it for two of my other
ports, not for this one. Now the EXE hands on an empty input, and every start in the tools names one as well. The correction comes from the Kaido Battle 2 project (4139e38, 1a6b027). On a Windows 11 PC, on 29 December 2026, without game data:

| How the EXE is started | Input that Python gets from the EXE of 1.0.0 | Now |
|---|---|---|
| Start of the game, nothing redirected, a console of its own | cannot be copied, error 50 | usable |
| Setup, nothing redirected, a console of its own | usable | usable |
| Start of the game or setup, with an input number that belongs to nothing | cannot be copied, error 6 | usable |

The five kinds of start in the tools (version of the compiler, choice of the processor, translation, parts of the setup, the game) all fail with error 50 in the tools of 1.0.0 when the input is such a number, and all work now. Both tests run
with every build of the packages. RecompLauncher itself did not start the game on Windows in any of these tests.

**Started by RecompLauncher on Windows** (for 1.0.0): RecompLauncher does not hide the console of a game that it starts, and the EXE is a console program, so an empty console window stood beside the game for as long as it
ran. With `--direct` and a console that nobody else uses, the EXE now lets go of it and passes messages and exit code on. The change comes from the [Wangan Midnight](https://github.com/PipeKnight/wangan-midnight) project
(ea6e309). Checked on Windows 11 with made-up programs in place of the launcher, Python and the game: with the old EXE the window stood there in 176 of 199 looks, with the new one only for the first 0.3 seconds or so. A start
from a terminal keeps it. On Linux the start command of the profile showed no window but the game's.

RecompLauncher itself has not run the profile. On 26 December 2026 its card showed 3 of 4 features. The profile claims every feature
that applies; [LAUNCHER.md](LAUNCHER.md) lists the evidence.

The [workflow](../.github/workflows/packages.yml) built all three packages from commit 43242a2
([run 51640766452](https://github.com/PipeKnight/battle-gear-3/actions/runs/51640766452)). On Windows, Linux and macOS the runtime from the
unpacked package was compiled and run with a made-up program. On Linux and macOS the compiled programs of the
first vector unit also matched the interpreter. The project itself has not set the game up from a disc on Windows or macOS; for Windows see the player's report above.

A manual start of the workflow with a version builds the files without "-dev", collects them with their checksums, attests
where they come from and verifies that. It publishes nothing. Version 0.1.0 was built this way from 02e7cfa
([run 51675759368](https://github.com/PipeKnight/battle-gear-3/actions/runs/51675759368)), version 0.1.1 from 3ef1f09
([run 51782175347](https://github.com/PipeKnight/battle-gear-3/actions/runs/51782175347)), version 0.1.2 from 3e2a278
([run 51886457643](https://github.com/PipeKnight/battle-gear-3/actions/runs/51886457643)), version 0.1.3 from d19b757
([run 51926513703](https://github.com/PipeKnight/battle-gear-3/actions/runs/51926513703)). The version stands in `tools/package.py` only.

The first package run with the release build (31c4de7) stopped on all three systems: a test started a developer tool that needs numpy, which
those machines do not have. The tool now asks for numpy only when it runs, and the test leaves out added Python packages.

All packages carry the game's official cover as their icon; [ICON.md](../packaging/ICON.md) names its owners. With it the Windows program's
icon is larger than the 64 KB in which Python looks for the end of an archive, so `tools/launcher_zip.py` opens the support files inside the
program for the checks. The program itself reads them another way. All three packages were built and checked with it
(d0d3b3e, [run 51655747069](https://github.com/PipeKnight/battle-gear-3/actions/runs/51655747069)).

**Pedals:** the game reads Cross and Square as on and off only: pressures from 1 to 255 (`tools/drive.py --pedals`) give the same speed. In
its default key pattern, A, the right stick is an analog pedal, up for the accelerator and down for the brake. Speeds in km/h from
one saved race start; the stick rests at 128, 0 is the top:

| Accelerator, after 390 frames from the grid | 128 | 60 | 58 | 56 | 54 | 52 | 50 | 0 | Cross |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| km/h | 4.8 | 48.6 | 71.7 | 80.9 | 96.3 | 110.4 | 116.8 | 116.8 | 116.8 |

| Accelerator, 200 frames after full throttle at about 90 km/h | 128 to 80 | 72 | 68 | 64 | 60 | 56 | 52 | 48 to 32 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| km/h | 41.0 | 59.9 | 74.8 | 90.3 | 105.1 | 117.0 | 123.8 | 127.0 |

| Brake, 100 frames after 116.8 km/h | 128 to 176 | 192 | 208 to 255 | Square |
| --- | --- | --- | --- | --- |
| km/h | 89.0 | 70.8 | 52.3 | 52.3 |

The triggers of the racing layout and the wheel's pedals therefore move this stick (`PS2_PAD_PEDAL_STICK`,
[pad-pedal-stick.patch](../patches/pad-pedal-stick.patch)). The buttons stay as they are. A stick has one position, so while both pedals
are down it brakes, and an accelerator past its middle holds Cross; the car then slows less (101.5 km/h instead of 52.3 with the full brake).
In the key patterns C, D, G and H the right stick steers, and in B and F Cross is the brake. The controller test covers the way from a
trigger to the stick, the runs above the way from the stick to the car. Nobody has driven with a real controller.

**Controllers that SDL does not know** (for 1.0.0): up to 0.1.3 such a controller did nothing. With [pad-layout.patch](../patches/pad-layout.patch) from the Initial D: Special Stage project (c4c85e4, in the form of
Wangan Midnight, b556c27) it gets the usual layout for its number of buttons, sticks and hats and joins at the first button pressed on it. In a race a virtual controller of that kind (6 axes, 24 buttons, a hat) joined with one
button and drove the car up to 130 km/h with another. The controller test passes in the classic, racing trigger and wheel layouts, also with the pedals on the right stick. No real controller was tried.

**A controller that gets lost and comes back** (for 1.0.0): [pad-ports.patch](../patches/pad-ports.patch) from the Rumble Racing project (a50c700), with a switch by Wangan Midnight (a9f7999), gives it its old port again. In a
race two virtual controllers were pulled out and came back in the other order: each had its port again, and the car drove on. The patch can also show the game an empty port for 30 frames, so that it can pause.
**This game does not pause then**; the car only coasts, and afterwards the game sets the controller up again. With a controller back after 60 frames the car picked up speed about half a second later. The start therefore
leaves the empty moment out (`PS2_PAD_EMPTY=0`): the race is then the same as in 0.1.3, 84 of 84 pictures. Two places of the patch had to be fitted to pad-pedal-stick.patch; its logic is the same. No real controller was tried.

**The community's list of controllers** (for 1.0.0): [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) is part of the packages, unchanged, and [pad-list.patch](../patches/pad-list.patch) from the
Initial D: Special Stage project (0d75bd1, in the form of Wangan Midnight, a35e719) asks it about a controller that SDL does not know, before the layout is guessed by its shape. A controller that works keeps its layout.
For all 71 Windows entries of 8BitDo controllers every button, hat and axis arrives in the right place (154 checks with virtual controllers). In a race a made-up entry with the accelerator on an unusual button drove the
car; without the entry the same button did nothing. The package carries the list byte for byte. No real controller was tried.
The first form of the patch let only the first of several controllers of one model join when they were connected together. The correction comes from the Bomberman Kart project (eb7936a). In a race two such virtual
controllers, connected in the same frame, now take ports 1 and 2; before, the second one was left out.

**Older processors:** in the time attack a build for SSE2 gives the same pictures as the AVX2 build for the first 93 seconds (32 of 32), and a build
for SSE4.1 for the first 49 (17 of 17). Their speed was not measured.

**Text on two fields:** the game draws 224 lines for each field and moves every second field by half a line. Its race times are 16 lines high
in the texture and 8 on the screen, so one field holds the even lines and the next the odd ones. A TV shows them between each other. The window
mixed both at the same height, which made 3, 8 and 0 look alike. [field-lines.patch](../patches/field-lines.patch) (`PS2_FIELD_LINES`) now puts the odd
field half a line lower. Pictures of the window from three saved races and of the course page show complete digits and letters, also at the PS2's
own resolution, with the software renderer and with the graphics card (1x, 3x and 4x, through WebGPU and SDL). They were judged by eye; there is no
automatic test. Mixed this way, digits that change with every picture overlapped, and the edges of things that move fast were double.
[field-motion.patch](../patches/field-motion.patch) (`PS2_FIELD_MOTION`) now mixes the two fields only where the picture stands still. A pixel that
differs from the field two before is marked, and what lies within four lines of a mark comes from the newest field alone; a mark on the pixel
itself was not enough, because parts of a running digit keep their colour while the digit changes. The two outermost lines at the top and bottom
are always mixed, because the game leaves the first line black in every second field. Pictures of the window
with the software renderer and with the graphics card (1x, 3x and 4x through WebGPU, 3x through SDL, 2x in the night race and at the start gate) show
the bridge and the signs once, one number in the running digits, an even top line and a complete result screen. While a time is running each
picture holds one field, so half the lines, of the digits that change: a still picture can show a 6 like an 8, and the total and the lap time
differently. The game's own pictures are like that.

**Letters beside something that moves** then came from one field as well and looked jagged. [field-motion-text.patch](../patches/field-motion-text.patch)
from Wangan Midnight counts for how long each pixel has stood still; after 22 fields of its kind, three quarters of a second, it is mixed whatever moves around it.
In that patch it is enough that one of the two kinds of field has stood still. Here that brought two numbers back into the middle running digit: the time
goes through the same few digits again and again, so a part of one can stand still in one kind of field. [field-motion-both.patch](../patches/field-motion-both.patch)
(`PS2_FIELD_MOTION=2`) asks for both kinds. Counted over 150 pictures at the bridge and 140 at night, with the software renderer: fixed lettering beside
moving things is complete in 99.8 and 97.9 percent of its pixels, against 64 and 84 without the two patches, and no pixel that changes at that moment is mixed.
Edges of letters that lie in one kind of field only stay uncompleted, so a few jagged spots remain. A second count compared the
last three digits of the running time with the known shape of each digit: `field-motion.patch` alone leaves nothing of an older number (0 of 610 pictures). With all three
patches the middle digit keeps up to 5 faint pixels in every sixth picture, when it is a 1: there its line always lies dark in one kind of field and lit in the other. Window pictures from the graphics card agree: the
bridge at 1x and 4x through WebGPU and at 3x through SDL, at 3x with every seventh picture left out, the start gate and the night race at 2x, and the result screen.

At 4x on the graphics card of the test computer the first patch takes 0.4 ms more for each picture; the time of the other two was not measured reliably.
The rule has a test of its own (`ps2fieldmotiontest`), which the
package check runs; the pictures were judged by eye. How it looks in motion on a screen, nobody has seen yet. Pictures written with `--frames-dir` hold one field and keep the gaps.

**Night and rain:** the course page names time and weather. In Quick Race the mountain course is driven at 2:00 at night, the other five
by day; one is cloudy and none has rain, in either direction. The other modes have not been looked at for this.

| Course in Quick Race | Forward | Reverse |
| --- | --- | --- |
| 1, 初級 (beginner) | driven to the finish | first minute |
| 2, 中級 (intermediate) | first 33 seconds, graphics card | first minute |
| 3, 上級 (advanced) | first minute | first minute |
| 4, 超上級 (super advanced), cloudy | first 33 seconds, graphics card | first minute |
| 5, 弩級 (mountain), night | driven to the finish; the start also on the graphics card | first minute |
| 6, 超弩級 | first minute | first minute |

The first minutes were driven with the software renderer: 60 to 61 seconds of racing each, against three or four rivals. The course page showed the
chosen course and direction, no translated code was missing, and seven pictures of each race were looked at; none showed an error.

**Slow uploads:** with an NVIDIA card on Linux the upload of a picture's data can become so slow that a game stays slow until it is restarted. The test computer shows
this when several games start at the same moment. [host-uploads.patch](../patches/host-uploads.patch) from Racing Battle notices it and changes over to ordinary memory.
**Version 0.1.1 and 0.1.0 still have this fault in the menus:** their form of the patch looks only at uploads of 1 MB or more, and those of the menus have 0.1 MB. The form for 0.1.2
adds up the time that small uploads lose. 100 starts of the opening on 25 December 2026, four at a time, 50 with each form:

| Form | Slow starts | Changed over | Last 100 pictures of the slow starts | Changed over in a healthy start |
|---|---|---|---|---|
| 0.1.1 | 10 | 0 | 15 to 28 a second | 0 of 40 |
| 0.1.2 | 15 | 15 | 60 a second | 0 of 35 |

It changes over after 20 to 24 slow uploads, which cost 0.25 to 0.3 seconds together. Two starts that changed over by themselves went on through the menus into the race: all 94 and 98
pictures compared equal those of healthy starts bit for bit.

In the race, however, such starts stayed slow, at 8 and 12.5 pictures a second without the speed limit. A profile of both shows why: the textures that come with the game's image uploads are
written by another thread, and that write still took the slow way. It cost about two thirds of the processor time, 106 to 115 ms a picture in all. Since then these uploads change over
as well, and each of the two threads notices slow uploads by itself. Measured with that form on 25 December 2026:

| Check | Result |
|---|---|
| Race start alone, no speed limit, usual way | 69.7 and 72.9 pictures a second |
| The same through ordinary memory | 73.7 and 70.7 pictures a second |
| Race pictures at 1x and 2x, ordinary memory against the usual way | 50 of 50 equal at each size |
| Race pictures at 1x, texture uploads slowed on purpose until the game changed over | 50 of 50 equal, no texture upload on the usual way afterwards |
| Pictures from power-on into the race, both kinds of uploads slowed on purpose in the menus, against ordinary memory from the start | 110 of 110 equal |

Two starts that had the fault by themselves changed over in the menus and were followed into the race, again without the speed limit:

| Form | Race speed of starts with the fault | Processor time a picture |
|---|---|---|
| before | 8.0 and 12.5 pictures a second | 115 and 106 ms |
| now | 70.3 and 59.8 pictures a second | 37 and 36 ms |

The healthy race starts above reached 70 to 74, at another time; the computer was busier during the start with 59.8. The fault itself is rare and depends on what else the computer does: 320 starts in a quieter hour did not show it once.

**The first start:** the graphics driver compiles the game's shaders when they are first used, for each of the four resolutions, and the window stays black meanwhile. From 0.1.2 the setup
does this at its end: it draws two pictures without a window, and the driver keeps the shaders. The step comes from Kaido Battle 2. Measured on 26 December 2026 with an NVIDIA RTX 4000 SFF Ada
on a very busy server (load 71 to 79 on eight slow cores for this game), each run with an empty shader cache:

| First start | Second picture done after | Step in the setup |
|---|---|---|
| without the step | 35.3 and 49.5 s | - |
| after the step | 7.5 and 3.7 s | 43.7 and 42.9 s |

Without a usable graphics card the setup says so and still finishes: checked with a package and a full setup from the disc. With `--api software` the step is left out. Other cards, Windows and
macOS were not tried. After an update of the driver the wait can come back once.

**A computer without a usable graphics card** (for 1.0.0): where a chip has neither Direct3D 12 nor Vulkan, Windows offers only Microsoft's Basic Render Driver, a graphics card that a program only plays. The runtime took it as a
last resort, and in the Enthusia Professional Racing project the start crashed there for a player, inside `d3d10warp.dll`. No such report exists for this game, but it had the same code; the crash itself was not reproduced.
[no-software-card.patch](../patches/no-software-card.patch) from that project (1cda224) passes over such a card. The runtime's own software renderer draws, a note over the picture names the cause for 12 seconds, and the setup says it too.
- Checked on Linux with the runner and a made-up program, not with the game: without a driver, with a software driver (lavapipe), and with the same one asked for by name each start ran its 120 frames with the software renderer
  and the note. `PS2_GPU_SOFTWARE_ADAPTER=1` takes the software driver as before; tests that use it need this setting now. An NVIDIA card is used as before.
- In the first form of the patch the note never went away. The corrected form comes from the Wangan Midnight project. Seen with this game in a race without a driver, a picture of the window every two seconds for 43 seconds:
  the note is there up to 10.9 seconds, gone at 13.2 seconds and does not come back.
- `tools/check_package.py` now also starts the runner as a player does, without choosing an API. On GitHub's Windows machines, which have only the Basic Render Driver, this start worked in the Enthusia project.
- The step of the setup that prepares the graphics card opened its window without a screen, where SDL offers no Metal, so it could not work on a Mac; it said so and went on. It now does without that window (e49ca32 there). Not tried on a Mac here.
- **Too slow to play like that:** in a race the runner needs about 740 million processor cycles for a picture, all threads together (E-cores of an i5-13500, 300 pictures). Two cores at 1.7 GHz have 3,400 million a second, so at best
  about 5 pictures a second instead of 60. This is counted in cycles, not measured on such a computer.

**Keys for driving** (for 1.0.0): up to 0.1.3 the default keys were those of an action game, with the brake on B and the left mouse button. [driving-keys.patch](../patches/driving-keys.patch), after the WRC: Rally Evolved
project (e4bf165), gives W A S D and the arrow keys to driving and to the menus alike. What each button does was looked up on the game's own controller page (options, key pattern A, its default) and tried in a race and in the
menus on 27 December 2026:

| Button | In a race | In the menus | Default key |
|---|---|---|---|
| D-pad left and right, left stick | steering | - | A, D, arrow keys (D-pad) |
| Right stick up and down | accelerator, brake | nothing | W, S, arrow keys |
| D-pad up and down | nothing | move | W, S, arrow keys |
| Cross | accelerator | back | Backspace, Escape |
| Square | brake | nothing | Left Ctrl |
| Circle | nothing | choose | Enter |
| R1 | handbrake | - | Space |
| L2, R2 | gear down, gear up | - | Q, E |
| Select | view | nothing | C, Tab |
| L1, Triangle | flash the lights, hazard lights | - | F, H |
| Start | held: "the game will be ended" and a countdown from 3 | nothing | Escape, P |

- The right stick gives the same full acceleration and braking as Cross and Square, also when both are held. The game has no pause in a race; the F1 menu holds it.
- Pressed as real keys in the game's window, on an NVIDIA card: accelerating, both ways of steering, brake, handbrake, view, the countdown, moving, choosing and going back in the menus, and the way from the title screen into them.
  The gear keys follow from the controller page: these races had an automatic gearbox.
- An untouched `keys.ini` of 0.1.3 got the new keys at the first start, as the log says. A file with one changed key stays as it is. `ps2padtest` checks both, and the keys through the guest's pad protocol, in every layout.
- With `--controls racing-triggers` the triggers are the pedals, so on a controller the gears are on Select with a shoulder button.

**A note that names F1** (for 1.0.0): in full screen nothing said how to leave the game. [start-hint.patch](../patches/start-hint.patch) (19a9c44 there) shows "F1: menu and quit" for five seconds after the first 50 pictures.
In this game it stands on the black screen before the Taito logo. Saved states and recorded pictures do not contain it.

**Full screen without a window manager** (from 1.0.1): on an X server that runs no window manager, SDL kept the window at its old size and the picture was cut off, in every version so far.
[fullscreen-guard.patch](../patches/fullscreen-guard.patch) from the Enthusia Professional Racing project (0e98745) draws full screen there as a borderless window of the screen's size. Its test `ps2fullscreentest` starts in full
screen and as a window, switches three times each and compares the sizes that SDL and X report; it passes with and without a window manager (openbox). The controller tests pass as before. This is a test of the window, not of the game.
The game itself was also looked at, at the start of a race on virtual screens: the whole picture is there in full screen at 1600x900 with and without a window manager, and at 1280x800 without one (not looked at with one).
Version 1.0.0 at 1600x900 without a window manager cuts it off at the right and the bottom.

**Faster exact sums for VU0** (from 1.0.1): [vu0-sums.patch](../patches/vu0-sums.patch) adds four lanes at once with plain vector operations. Before, only AVX2 did so; other processors added lane by lane.
The method comes from the R: Racing Evolution project (b5b1ac7), the form for this game and the test `tests/vu0_sums.py` from the Kaido Battle 2 project. Million processor cycles for a picture of the race start, software
renderer without drawing, median of six runs of each on a busy server:

| Processor type | Before | After | Difference in the six pairs |
|---|---|---|---|
| AVX2 | 102.3 | 101.3 | -5.5 to +1.0, within the noise |
| SSE4.1 | 115.6 | 102.8 | -17.2 to -11.2 |
| SSE2 | 122.6 | 108.1 | -16.0 to -11.0 |

- Pictures, sound and memory card are the same as before, byte for byte: 24 pictures of a race start and 50 of the way that saves a name and a garage to an empty card, on all three types, and 45 of a whole quick race on SSE4.1.
- Every VU0 call was also compared with the interpreter: 3,910,309 at the race start and 373,518 on the way to the card, no difference, on all three types. The test of the arithmetic alone passes on them as well.
- Most computers have AVX2 and gain nothing. How much smoother the game feels on an older one was not measured.

**Less work for the vector unit** (from 1.0.2): five patches from the Racing Battle project (80c466e) stand at the end of `patches/order.txt`. The vector programs round toward zero, as the console does, and the processor
itself cleans up tiny numbers, so most of the checks around each result are no longer needed. Three are later MIT changes of ps2-native-recomp, two come from The Fast and the Furious and WRC 3. In
[upstream-vu1-jump-flags.patch](../patches/upstream-vu1-jump-flags.patch) only the place is another one here, and its test case defines a helper that this version lacks. Million instructions a picture, whole game on one thread, software renderer
without drawing:

| Processor type | Race start by day | Start on the hill at night |
|---|---|---|
| AVX2 | 220.8 -> 213.7 (-3.2 %) | 199.0 -> 195.8 (-1.6 %) |
| SSE4.1 | 227.5 -> 220.8 (-3.0 %) | 208.0 -> 204.8 (-1.5 %) |
| SSE2 | 237.4 -> 226.0 (-4.8 %) | 213.5 -> 208.9 (-2.2 %) |

- The vector programs alone need roughly 17 to 37 % less. That comes from samples on a busy server, which vary by several percent between two runs of the same build. No frame rate was measured.
- Cycle counts are the same in all three short scenes, two rows of 90 pictures and five long drives, the sound is the same in the short scenes, and the three processor types draw identical pictures. No program was compiled during the five drives.
- Nearly all pictures differ in single pixels. Compared with the exact interpreter they are closer than before: in the three short scenes 3,600 to 5,500 of the 286,720 pixels of a picture differ on average, before 11,700 to 17,700, and 4 to 12
  differ clearly, before 12 to 43.
- I looked at the eight pictures of all these runs that differ most from before: leaves, railings, edges, and nothing missing or in another place. In 90 pictures in a row, by day and at night, at most 102 pixels of a picture differ clearly, so no
  layers flicker.
- Whole quick race of three laps drawn by the graphics card (Vulkan on Linux), 1.0.1 against this version: lap times, cycle counts and sound are the same. 70 of 75 pictures differ, clearly in 35 pixels on average and in 256 at most. I looked at
  the three that differ most and saw no difference.
- From power-on into the race, after a complete setup from an empty folder: cycle counts and sound are the same, and 34 of 110 pictures differ, clearly in 6 pixels on average and in 70 at most. `tests/quick-race.sha256` holds the new pictures.
- Not tried on Windows or macOS yet.
- The package check now runs the backend's tests of the rounding and of the clean-up; they pass for all three processor types. The backend's test of the generator passes up to the part that needs Node, which was not run.

**Windows: everything ends with the EXE** (for the version after 1.0.2): whoever ended only the EXE, for example in the Task Manager, left the installer, the setup or the game running unseen, and the next start waited for the setup or was refused because of
the game. The EXE now ties everything it starts to itself (`TieTogether` in [Launcher.cs](../packaging/Launcher.cs), from my port of the first WRC, 1c14f6d). `tests/windows_launcher.py` ends the EXE while a made-up installer, setup and game run. On a
Windows 11 PC, 1 of 1, 2 of 2 and 2 of 2 programs went on with the former start program, and none with the new one; the same test passes on GitHub's Windows machine. The real setup and the real game were not tried on Windows. A game that is ended in this way gets no time to finish a save.
When the setup or the game ends by itself, the EXE lets go of the rest first (from R: Racing Evolution, be22391): F1 can open `keys.ini` in the player's editor, which would otherwise be closed with unsaved text. The setup's own job
([tools/together.py](../tools/together.py)) could do the same if the game was played in the same go as the setup; up to 1.0.2 it still can, and `let_go()` now prevents it. Both were tested on Windows 11 with a made-up editor, with and without the fix.

**Setup that keeps talking, second start, closed setup** (from 1.0.2):

- The setup showed one fixed line while it compiled the vector programs and played the race unseen, and another one while it built the translator. It now counts the programs and the pictures of the race (after Initial D Special Stage, 7733ea5) and
  reports every finished step of the compiler after five seconds without news (after R: Racing Evolution). A complete setup from an empty folder with two compile jobs on a busy server took 888 seconds; the longest time without news was 29 seconds,
  and the progress never went back. That was without a graphics card, so the step that prepares the card was hardly tested; it still shows one line.
- A second start while the game runs waited without a word, on Windows for up to 30 minutes, because the start program holds the lock of the setup during the game. It now ends at once with "The game is already running" and code 3, also with
  `--prepare`. A second start during a setup still waits and says so. Tried with the real game on Linux: three kinds of second start were refused within half a second, the first game went on to its end, and the next start worked. The locks were also
  tested on Windows 11, with small programs in place of the game. The refusal comes from the TOCA Race Driver projects (8f30352). I have not seen the message windows of the start programs.
- When the setup is ended by force, its compilers end too ([tools/together.py](../tools/together.py) from the WRC project, e7a758f; Ninja gives each compiler a process group of its own). Ended while it compiled and while it prepared the vector
  programs, on Linux: nothing was left after half a second, and the next setup finished. On Windows, ending only the EXE is not covered; the setup behind it can go on.

**Shaders of unused scales with the old compiler** (from 1.0.2): where Direct3D 12 uses FXC, the start no longer prepares the shaders of the other scales, unless `PS2_PREWARM_ULTRA=1` asks for it. Not in the files of 1.0.1.

I changed the scale in the F1 menu during a race, from 1x to 2x, 3x, 4x, 1x and 3x, once as usual and once with `PS2_PREWARM_STANDARD=0`, which leaves the other scales out in the same way. This was Vulkan on Linux, one run each on a busy server, where the game drew only about 13 pictures a second in both runs:

| | Other scales prepared at the start | Not prepared |
|---|---|---|
| First picture after | 25.2 s | 7.5 s |
| First change to 2x, 3x, 4x | 0.5 to 0.8 s | 5.6 to 6.8 s each |
| Back to 1x, again to 3x | 0.5 s | 0.5 s |

The times of a change count from closing the menu. The game stands still for that long and then goes on; the pictures at every scale look right. FXC and Direct3D 12 themselves were not tried, so how long a change takes there is not known.

**All vector programs in the setup** (from 1.0.1): the setup plays one race and prepared the 22 vector programs that it starts. After such a setup I counted what the game still compiled while playing:

| Drive | 1.0.0 | Now |
|---|---|---|
| Duel in the main race | 1 | 0 |
| Quick race, three laps | 1 (the same program) | 0 |
| Time attack for beginners, time attack downhill, quick race on the hill | 0 | 0 |

- Six other courses from the quick race menu and the options menu needed no further program with 1.0.0 either; they were not repeated.
- The setup now also cuts the programs out of the player's own boot program ([tools/vectors.py](../tools/vectors.py)) and compiles them before the race
  ([vu1-prepare-programs.patch](../patches/vu1-prepare-programs.patch)). 96 are ready afterwards. Four more places are left out: the generator makes no program there, and none of the five drives needed one.
- The 259 pictures of the five drives are the same as with the 22 programs, byte for byte.
- Cost: the step took 200 seconds with four compile jobs, against 249 seconds before with two, one run each on a busy server. With two jobs for both it was slower, about 470 against 320 seconds. The step now uses as many
  jobs as the rest of the setup. The libraries grow from 0.4 to 1.6 MB.
- Whether compiling that one program was visible as a stutter was not measured. The whole setup, from an empty home folder on Linux without a usable graphics
  card, finished in 717 seconds on a busy server with 96 programs ready; the next start loaded all of them, and 110 pictures on the way from power-on into a race match the reference. It was not run on Windows or macOS.
- The check at the end of the step now compares the programs made with the programs loaded. It used to count the places asked for and would have reported a failure here; `tests/test_desktop.py` covers it.

**Slow seconds in the log** (for 1.0.0): [slow-seconds.patch](../patches/slow-seconds.patch) from the Kaido Battle 2 project (b028623) writes a line for every second below 95 % of the speed, with the load of the processor and the
waits for values from the graphics card. Seen with this game on a very busy server. The three patches cost no measurable time: 104 and 99 million processor cycles for a picture of a race on the NVIDIA card, 107 and 115 without them.

**When not all vector programs can be prepared** (for 1.0.0): a slow or busy computer could run into the setup's time limit, and the whole setup failed. It now goes on and says so, and the game compiles the rest while it runs.
It still stops when the game does not draw a single picture. The change comes from The Fast and the Furious (32ee622) with its unit test; it was not provoked with the real game here.

**Linux without build tools:** up to 0.1.2 the setup stopped at once on systems without Clang, such as SteamOS, and left no log. From 0.1.3 `tools/linux_tools.py` fetches a locked set of
packages into the data folder; it comes from the [Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage) project (6bdaf42, MIT), after WRC: Rally Evolved, and was
tried there with a whole setup and only SteamOS's programs in reach. Its six tests run here too. Systems with their own tools use those. The setup now also writes a log.
Tried with this game on 26 December 2026, with every way to the internet closed and the packages taken from a copy: with only SteamOS's programs in reach the whole setup ran in 985 seconds, prepared 22 vector programs and used no header
of the test computer; with the build it is 1.7 GB. The game then ran 2,100 frames in a window on the NVIDIA card and showed its logos, notices, title and opening movie. The same package on a system with its own tools fetched nothing.
From power-on into the race both builds, the one made with the fetched tools and the one made with the system's own, gave the same 110 pictures as the reference.
Known fault in 0.1.3: if the path of the data folder has square brackets, a comma or a colon followed by a blank in it, the build tools cannot be installed. This was found in Initial D and not tried here; it concerns only systems without
build tools of their own. For 1.0.0 the corrected file (c631619) puts the tools into `~/.local/share/game-build-tools` in such a case. On 26 December 2026 it installed the real
tool set for a setup folder in "Games (SD card) & [2]", with only SteamOS's programs in reach and no internet, and compiled the runtime's translator there. The same evening the whole setup of this game
ran in such a folder in 497 seconds, again with only SteamOS's programs in reach and every way to the internet closed: it fetched the tools from a copy, prepared 22 vector programs, and the direct start
ran its 300 frames. The first 30 pictures of the way from power-on equal the reference, and the controller test, built there with the same tools, passes in every layout. That build also held the card and
controller changes then in preparation for 1.0.0. No graphics card was in reach, so the step that prepares it was skipped.
On 27 December 2026 a player on SteamOS with a Ryzen Z1 Extreme, so with Radeon graphics, wrote that 0.1.3 works great. The report does not say how the game was started or which parts were played.
Not tested by the project itself: a real SteamOS, Gaming Mode, a Radeon card, the download in full.

**Folders with brackets, an apostrophe or an ampersand:** up to 0.1.3 the runtime's own small build steps passed such paths to the shell unprotected, and the build stopped.
[any-folder.patch](../patches/any-folder.patch) from the Initial D: Special Stage project (09b598f) protects all eight of them. In "Games (SD card) & [2]"
all 26 files that these steps make were built with the patch; without it the same build stopped with `Syntax error: "(" unexpected`. The patch changes nothing in the compiled program.

**Ending the setup early:** up to 0.1.2 a program that ended only the first process of the setup could leave the unseen game of the preparation running until its last frame.
`tools/together.py` from the sibling project [WRC 3](https://github.com/PipeKnight/wrc-3) (be301a4, MIT) ties the compiler, the preparation and the graphics card step to the setup:
a small watcher on Linux and macOS, a job object on Windows. A test in `tests/test_desktop.py` kills a made-up setup and waits until everything it started has ended; it was run on Linux only.
On Linux a full setup of this game has run to its end with the change. A launcher that ends only the Windows EXE still leaves the setup below it running.

**Writing the memory card:** after a save the runtime copies the whole card for the thread that writes the file. Up to 0.1.3 it did so within one picture. For 1.0.0 the copy is made in 32 parts over quiet
pictures, a change from the WRC: Rally Evolved project (fb5f1d4) in [ps2-native-recomp-z-card-write.patch](../patches/ps2-native-recomp-z-card-write.patch). That project's test for interrupted saves,
failures, retries and slow disks passes with our sources. In this game a new name and garage saved to an empty card gave the same card as 0.1.3, byte for byte, and the same 50 pictures; 1.25 million bytes
of the card had changed. A cold start with that card goes straight to the main race's menu, with the car from the garage. Whether a player notices the difference in time was not measured.

**No sound driver:** version 0.1.0 does not start when SDL finds no usable sound driver, for example with an `SDL_AUDIODRIVER` setting it does not know.
[sound-driver.patch](../patches/sound-driver.patch) lets the game start without sound; the log says so. Its test (`ps2startsdltest`) is part of the package check,
and the game itself ran its first 900 frames that way. A driver without a device already worked: the game then runs by the clock alone.

**Speed of the game's clock:** 1,500 pictures of the opening and menus on the test computer, 25 December 2026; the game's own rate is 60 pictures a second.

| Sound | 0.1.0 | with [silent-clock.patch](../patches/silent-clock.patch) |
|---|---|---|
| a device with an exact 48 kHz clock | 60.0 | 60.0 |
| SDL's dummy device | 60.5 | not measured |
| no device | 61.9 | 60.0 |
| no driver | 63.4 (with sound-driver.patch) | 60.0 |

The dummy device sleeps whole milliseconds, 21 instead of 21.33 for each block, so only tests with it run fast or slow by up to 1 %. Without a device the
game did run too fast: a wait ended up to 1 ms early, and when the next picture was ready before that moment, its wait was left out. The race start, whose
pictures take longer, held 60.0 in both versions. The test is `ps2frameclocktest`. Two of five runs without a device fell to 22 pictures a second for
another reason, the slow uploads below.

At the game's own speed, on a quiet machine with the dummy device, 0.1.0 keeps up with the race start at 1x on four slow cores (0 of 1,134 pictures a step
behind). On two, 958 and 985 of 1,134 were a step behind, by up to 161 ms, partly because the dummy device woke late there; the longest picture took 18.6 ms.

## Not observed

- What happens to the time when the ghost data is not saved.
- Sound by ear, and movie sound.
- Comparison with a console or another emulator. In the countdown each digit
  is drawn four times across the screen ("5555" to "1111"); this may be the original effect.
- Speed on an idle machine anywhere but at the race start. `tools/perf.py` reaches the
  same main memory and cycle count at frame 6750 and 6760 as a normal replay. The rivals are close
  for the first 5 s only.
- A window, wheels, other platforms.

## 30 December 2026: letters in the folder's name stopped the setup on Windows

On Windows, Python reads and prints in the old code page, while the translator names its files in UTF-8. Letters of the data folder's path that do not fit the
code page, such as Ł, or a capital И on a Russian Windows, stopped the setup. Now every Python that the setup starts uses UTF-8 (`-X utf8`), as in
[Rumble Racing](https://github.com/PipeKnight/rumble-racing/commit/0f781df22fc9b02d9cc5dcb29e6263932451702a), where the fault was shown on a real Windows:
the setup without the change failed in a folder with "Ł И", the one with it finished.

The package test now works in a folder with these two letters, too. The game's own sources are unchanged.

Checked on 30 December with the finished files of 2730c84, which replace those of db4a81a:

- Besides the compiled launchers, only `build.py` and `desktop.py` differ from the files checked before, and with them the build date and the Mac app's signature list. The DMG was not opened.
- The EXE under Wine set the whole game up in a folder named "José Ł Ж", with its output in a pipe, and ran 300 frames with the software renderer. The game itself has not run on a real Windows from these files.
- A folder that 1.0.1 had set up was updated in 510 seconds. Memory card, keys, settings and a quick save stayed byte for byte the same.
- 1.0.1 and the updated 1.0.2 loaded that quick save, taken in a race, and drove 420 frames with the same input and the software renderer: the same cycle count. In seven compared pictures 3 to 4.5 % of the pixels differ, nearly all by one
  or two colour steps, and at most 164 by more than 16. In the picture with the most of these I saw no difference.

## 30 December 2026: a folder of the player's choice on Windows, and less left after the setup

Both come from my port of [The Fast and the Furious](https://github.com/PipeKnight/the-fast-and-the-furious). Released with 1.0.3. The game itself has not run with them on a real Windows.

- The choice of the folder: 47 checks passed under Wine 9.0 with a made-up program in place of the game: the first start, later starts, a newer program in another folder, starts with `--data-dir` as RecompLauncher
  makes them, an installation of an older version, moving on the same drive and to another one, and a move that is cut off. A move is refused while the game runs, also when everything that started it has ended.
- On GitHub's Windows machine the same test passed, with folders that cannot be written to and CMake in a folder with brackets as well (f5b5494).
- On GitHub's Windows machine two more tests passed (d1e40c4): the tools that the clean-up deleted were really downloaded again for a new setup, and a setup in a folder with brackets ran to its end with a made-up program.
- The finished EXE of d1e40c4 under Wine set the real game up in a folder named "New place [2] Ł И" in 813 seconds, with 96 programs ready and 443 MB left after the clean-up. The next start loaded all 96 and ran 300 frames.
- A setup that was interrupted in a folder with square brackets goes on now, although every start on Windows runs a copy of CMake of its own there: the build is configured again and the finished objects stay (aad61b9, from my Rumble Racing port). `tests/windows_brackets.py` breaks a build off twice.
- The finished EXE of f5b5494 under Wine, with the real disc: a data folder with a memory card, keys and a quick save of older versions stayed in use in its old place. The setup took 11 minutes; 500 MB remained of it all, 375 of them
  for the compiler and Python. Moved to another drive into "New place [2]", the card, the keys and the quick save were unchanged, a second setup found the game ready, and it ran 300 frames with the software renderer.
  Under Wine, Python does not start when the output goes straight into a file; 1.0.2 does the same there. The download of the tools after a clean-up has not been tried.
- The clean-up, on Linux with the real disc and without a graphics card: the setup took 615 seconds, and the folder of the build has 40 MB afterwards instead of 196. The next setup finds the game ready, and it starts.
- The compiler has to stay for vector programs that turn up while playing. With none of them prepared, the game compiled three libraries during a race from a quick save; the seven compared pictures and the cycle count equal those of 1.0.2.

## Next step

1. Measure two cores at the game's own speed, in a window and above 1x.
2. Decide what the 38 unsupported delay slots are, and compare the countdown and
   `R8.ADS` with another copy of the disc or PCSX2.

## 30 December 2026: display settings in F1

[f1-display-settings.patch](../patches/f1-display-settings.patch) is new and stands on its own, for all my ports; ps2nr has the same page. Released with 1.0.3.

- F1 has a page "Display settings" in the place of the line "Full screen": full screen, window size, VSync, less input lag, show speed. The main menu keeps its length and with it the size of its letters. F11 works as before.
- `keys.ini` keeps the choices as `window_size`, `vsync`, `less_lag` and `show_speed`. `PS2_WINDOW_SIZE`, `PS2_PRESENT_MODE` and `PS2_PICTURE_QUEUE` win over them, and the page then says so. A value that cannot be read is named in the log and left in the file. Without a choice the game starts as before.
- VSync off is the mode Immediate. "On" is the mode that the game picks itself, Mailbox where the system offers it, else Fifo; `--vsync on` stays Fifo.
- `ps2displaysettingstest` checks the values, their order and the texts of the lines; the package check runs it.
- In a window on a virtual screen with an NVIDIA RTX 4000 SFF Ada, with real keys and a small program of my own: VSync changed three times and the mode with it, once through WebGPU and once through SDL; VSync, less input lag and show speed were kept; the next start had the saved mode; a mode set at the start won over the file, and F1 left it alone; the window went from 960x720 to 1280x960 and 800x600, opened at 800x600 the next time, and a saved size larger than the screen was left out.
- The queue set at the start did not win at first: with a saved `less_lag = on` the game ran without waiting pictures all the same. The Fast and the Furious and Bomberman Kart found it; my test had only looked at the file. It is repaired, the log now names a changed queue, and the test reads it there.
- With the real game from a saved race, less input lag on and off: quick save, quick load, full screen, the picture look, the menu, a hidden window and quitting, without a hang. On the NVIDIA card the pictures reached the window through SDL. Through WebGPU, the usual way, the same passed with a Vulkan driver that draws on the processor, at one to two pictures a second. Since then each test checks in the log which way it took. The keys of the page passed there too, with Mailbox and Immediate.
- With the software renderer the machine ends in the same state after 320 frames with two, one and no waiting pictures.
- Not tried: a real Windows PC, a Mac, and a real screen that offers Mailbox. The real game with less input lag through WebGPU on a real card came later, with the finished files of 1.0.3, see above.

**Less input lag** is a choice and off at first. The game lets up to two finished lists of drawing work wait for the drawing thread; with the setting none waits. Measured on a busy server with an NVIDIA card, where drawing was slower than the game:

| Waiting pictures | From the key to the changed picture | Speed with the picture of a race |
|---|---|---|
| 2, as before | 326 ms | 7.0 pictures a second |
| 1 | 266 ms | 6.2 |
| 0, less input lag | 171 ms | 6.2 |

The delay was measured with a small program of my own at about 16 pictures a second, three runs each; the speed from two or three runs each. A computer that runs the game at full speed was not measured yet; there the drawing should keep up, and little should wait in either case.

## 31 December 2026: shared fixes for 1.0.3

**Compilers end with the game** ([stop-compilers.patch](../patches/stop-compilers.patch), from my port of WRC II Extreme, 0c0f0b2). The game compiles vector programs that the setup did not know while it runs. On Linux and
macOS these compilers went on after the game was closed. Now they end with it, also after a crash. The patch also stops them as soon as the window is closed, on every system: in WRC II Extreme a game that waited for one stayed in memory for minutes. Here it ended within four seconds before and after.

I tried it with the real game on Linux, in a window with the software Vulkan driver and with no vector program prepared, so that three compilers were at work:

| End of the game | Compilers left a second later, before | Now |
|---|---|---|
| Window closed | 3 | 0 |
| Window closed, with a copy of the log | 3 | 0 |
| Ended by force | 3 | 0 |
| Crash, with a copy of the log | 3 | 0 |

`ps2exitcompilerstest` checks the same without the game; the package check runs it on all three systems, where Windows has nothing to check. Not tried: macOS with the game.

**The places of smaller texture levels** (a shared fault, found with Tokyo Xtreme Racer 3) do not matter here. In five recorded drives, two time attacks, two Quick Races and a Main Race, the game drew 1.34 billion textured shapes and
never used a smaller level. The patch is left out.

**Vector programs behind empty instructions**, which the search in WRC 1 missed: this disc has none.

**A clean-up that was ended by force** left a small temporary folder beside the game. The next clean-up now deletes it (from WRC II Extreme, 96eb32c). The AppImage is now compared with the files it was made from, and its tools come from releases that do not change
(from Rumble Racing, 6940504).

## 1 January 2027: slow disks (branch next, not released)

A player's report on my port of Tokyo Xtreme Racer Zero led to three questions for every port. Linux, no graphics card, the game drawn by the processor:

- **Does the game still compile vector programs while driving?** No. Only this one edition is accepted, and its setup prepares 96 programs. In the five recorded drives and in three minutes from power-on through the opening film none was compiled.
- **Is the disc read on the game's own thread?** Yes, up to 1.0.3. While a slow or sleeping disk does not answer, picture and sound stand still. That concerns films and loading: in 160 seconds of a Quick Race the game did not read the disc once.
- **Dark shapes on roads,** a rounding fault in the vector unit's ERCPR: this game does not use that instruction, neither in its program nor in five saved states.

[disc-beside.patch](../patches/disc-beside.patch) reads the image on a thread of its own and stays ahead where the game reads on in a row: by as much as the row is long already, 4 MB at most, for up to four rows side by side. If something is still
missing, the game waits as before, so it sees the same as without the patch. It is on in a window; `PS2_DISC_BESIDE=0` switches it off. It is the final form of [ps2nr](https://github.com/PipeKnight/ps2nr) (dfd8b2b), which took the place of
an earlier one from Rumble Racing (d843fe9) the same day. [slow-second-parts.patch](../patches/slow-second-parts.patch) names in the log what a slow second waited for, the disc among it; it comes from my other ports.

**With the final form and the real disc** (1 January 2027, the Linux package of 73a2d1a, drawn by the processor, no window). Pictures every 120th, the race of the second row every 360th; sound is the output of the sound chip. Every compared picture, all compared sound
and the game timing are equal. "The earlier build" is 1.0.3 with the earlier form of this patch, switched off:

| Input | Reader | Disk | Pictures | Sound | Reads that held the game 150 ms or more |
|---|---|---|---|---|---|
| Power-on into a race, 5,800 pictures | off and on | quick | 48 of 48, also against [quick-race.sha256](../tests/quick-race.sha256) | equal | 0 |
| Recorded Quick Race from its saved state | off and on | quick | 9 of 9; 11 of 11 against the earlier build | equal (off against on) | 0 |
| Power-on into a race | off | every 10th read 0.4 s late | 48 of 48 | equal | 58, together 23 s |
| Power-on into a race | on | every 10th read 0.4 s late | 48 of 48 | equal | 35 to 36, together 13 to 14 s |
| Logos, opening film, title, next film, 10,800 pictures | on | every 10th read 0.4 s late | 90 of 90 against the earlier build | not compared | 20, together 8 s |

So the reader changes nothing that the game sees. It helps most in films; on the way through the menus many reads go to a new place, and the first one there still waits.

**Measured before with the earlier form:** from power-on with a memory card and no key pressed (logos, opening film, title, the next film), 10,800 pictures, every 120th compared, with a made-up slow disk. Times are for reads that held the game for 150 ms or more:

| Disk | Patch | Same pictures | Reads that held the game | Together |
|---|---|---|---|---|
| quick | on | 90 of 90 | 0 | 0 |
| every 10th read 0.4 s late | off | 90 of 90 | 418 | 170 s |
| every 10th read 0.4 s late | on | 88 of 88 | 34 | 12 s |
| every read 0.15 s late | on | 86 of 86 | 282 | 44 s |
| every 20th read 1.5 s late | on | 88 of 88 | 24 | 31 s |

My time limit ended the last three runs shortly before the end. An earlier form of the patch told the game "not yet" when a read came late; with it the opening film stopped at its first picture for good, so it is not used.
The server was busy and the game ran below full speed, which gives the reading thread more time than on a quick computer. In a window on the busy server the patch switched itself on and the game ran, but only 15 seconds of the game passed, too few to show a gain.

The package check runs `ps2discbesidetest` on all three systems, once plain and once as on a busy computer (`late`), and `ps2secondpartstest`; they passed (b0c9c95, 297e463). Neither needs the game. Not tried: a real sleeping hard disk, and the game with this patch on Windows or macOS. The first read at a new place, and a pause longer than what was read ahead, still hold the game up.

**A slow computer no longer loses its setup to a time limit.** Up to 1.0.3 the setup ended the unseen race after one hour in all, even if it was still moving; the game then compiled the missing vector programs while playing. Now every new picture,
vector program or line in the log counts, and only an hour without any of them ends it. The short test starts at the end of the setup follow the same rule, with ten minutes for the game and three for the graphics card. Found in my Tourist Trophy
port. Checked with a made-up runner and clock: a race of two hours passes, one that stands still is ended an hour after its last picture. Not tried on a computer that is really that slow.

## 1 January 2027: a start window on Windows (branch next, not released)

Started without options, the Windows program now shows one window instead of the choice of a file: disc image, full screen, resolution, VSync, controls and graphics interface. It remembers them in `start.txt` in the game's folder.
"As set in the F1 menu" gives no option, so the choice in the game's menu counts. It can be switched off; `--settings` or Ctrl held at the start brings it back. An image that is not there or is another game is named in the window, which stays open.
Starts with options, those of RecompLauncher among them, never show it and do not read `start.txt`.

`packaging/StartWindow.cs` is the file of my [WRC II Extreme](https://github.com/PipeKnight/wrc-2-extreme) port (7babe47), unchanged; `Launcher.cs` hands it the names and the list of settings. It offers only what `tools/desktop.py` knows, which a unit test checks. This port has no
switch for 16:9, so the window has none. `tests/windows_folder.py` uses the window as a player would, and the package run keeps a picture of it. The Windows job of the package run passed with 73a2d1a, and the picture shows every text whole. Not tried: the window with the real game behind it.

**Auto for the resolution waits for the compiler** ([auto-compiling.patch](../patches/auto-compiling.patch), from my TOCA Race Driver 3 port). Auto starts at 2x and goes to 1x if the graphics card is too slow. Vector programs that are still being compiled run in a slow way,
and Auto took that for a slow card and stayed at 1x until the game was closed. Now such pictures do not count. Here the setup prepares all 96 programs that are known, so this mostly helps where it could not finish them. The limit, 200 slow calls a picture,
was measured in TOCA Race Driver 3 only. `ps2autoscaletest` checks the rule without the game; the package check runs it on all three systems. Not tried with this game.

## 2 January 2027: steering wheels (branch next, not released)

A player reported ([issue 3](https://github.com/PipeKnight/battle-gear-3/issues/3)) that F6 does not let a wheel be set up when the EXE is started. That is right for every version up to 1.0.3: the key was looked at only with `--controls wheel`, a plain start never has that
option, and nothing said so. RecompLauncher did not offer the layout either. With the option the steps stood in the window's title, asked for L1, R1, Circle, Cross and Start and left out L2 and R2, which are the gears here.

[wheel-page.patch](../patches/wheel-page.patch) is the page *Steering wheel* of my Enthusia Professional Racing port (1a9b4eb). Without the wheel layout F6 now opens F1, *Settings for the next start*, at the controller layout. The choice goes into `keys.ini`; `--controls` wins over it, and between the
start window and the game the later choice counts. The page has 15 lines for this game (`WHEEL` in `tools/desktop.py`), named for key pattern A. The pedals still move the right stick. This game does not tell the engine when the player drives, so a line always does its button.

| Test, no wheel and no game needed | Result |
|---|---|
| `ps2wheelpagetest`: many kinds of made-up wheels and pedals, among them ones that never rest or hold a button down | 48 checks, 0 failed |
| `ps2padtest` with the wheel layout: general lines and this game's, pedals as buttons and on the right stick | 77, 70, 74 and 67 checks, 0 failed |
| `ps2startsettingstest` | 0 failed |
| Unit tests: which choice counts, and that the older one in `keys.ini` is replaced | passed |

Not tried: a real wheel. Force feedback is not there; the disc has Logitech's wheel driver (`LGDEV.IRX`), which the game's own forces would come through.

## 2 January 2027: "interlaced" (branch next, not released)

A player wrote that the picture is interlaced and should be progressive ([issue 2](https://github.com/PipeKnight/battle-gear-3/issues/2)). The game draws 224 lines for each field and moves every second one by half a line, see "Text on two fields" above. The window mixes the two
fields where the picture stands still and shows the newest one alone where it moves. Pictures of the window at 128 km/h, on a software Vulkan driver, with an engine whose field code is that of 1.0.3:

| Scale | Still parts (instruments, lettering) | Moving parts (road, rails, other cars) |
|---|---|---|
| 1x, the default up to 1.0.3 | complete | 224 lines: coarse steps, half a line higher or lower in every other picture |
| 2x | complete | 448 lines, without these steps |

Nobody got 2x without choosing it. [auto-by-default.patch](../patches/auto-by-default.patch) makes Auto (2x, and 1x if that is too slow) the default of a player who has chosen no resolution. `--scale`, the launcher's choice and the one in the
F1 menu win, and with `--api software` nothing changes. `ps2autoscaletest` and a unit test check the rule. Not tried: how it looks in motion on a screen, and how long a slow graphics card takes to get back to 1x in this game.

The player then sent a log from 4x and 6x ([issue 4](https://github.com/PipeKnight/battle-gear-3/issues/4)), so the default was not what they saw. Following pictures of the window at 3x and 4x, and a list of everything the game draws for one picture, show three more causes:

| What a player sees | Cause | State |
|---|---|---|
| Letters and the running time flicker at every scale | The game squeezes 16 lines of a letter into 8 lines of a field without filtering. Each field had every other line of a letter, also at 4x | Repaired with [squeezed-art.patch](../patches/squeezed-art.patch). Two following pictures at 3x show whole letters. Started with the changed drawing program in an engine of 1.0.3, not yet with the finished package. `ps2squeezedarttest` passed on GitHub on 2 January 2027 at 1x, 2x and 3x, on Linux, Windows and macOS: 15 or 16 of 16 lines in one field, 8 at most without the patch |
| At 6x and 8x everything that moves is visible twice | Above 4x the window kept two fields and mixed them everywhere | [field-motion-ultra.patch](../patches/field-motion-ultra.patch) keeps four there too. Unchanged since Enthusia Professional Racing 1.0.5, which has it. Seen at 6x in Tokyo Xtreme Racer Zero, not in this game, and **no automatic test covers it**: the software driver has no room for four fields at 6x. A software driver with room for 128 MB has the old fault at 4x as well |
| The road has half the lines one expects, at every scale | The game draws its 3D picture with 448 lines and then shrinks it into 224 for the field, before it draws the instruments and letters over it | **Open.** `full-picture.patch` of my Enthusia port shows the large picture, but would leave out the instruments; it has to learn to draw them on the large picture too |

An earlier version of this section said that the game does not shrink a larger picture. That was wrong.

**6x instead of 4x** costs 2.25 times as many pixels. In the player's log (GeForce RTX 3070 Ti) 4x held 60 and 6x gave 31 to 44 pictures a second, mostly 35, without a wait for the card's values. One race picture at 4x takes 15 drawing
steps, ended only by full buffers and uploads, and the drawing is 86 % of the work on a software driver. So no needless cuts as in Enthusia were found, and the mipmap patch from there does not help: the game drew without mipmaps. Not measured: this on a real card.

## Before the next version

The draft of its text is [RELEASE-1.0.4.md](RELEASE-1.0.4.md). `NEXT` in `tools/package.py` is still 1.0.3. What the real disc has to show, first without a graphics card. **The first three rows passed on 1 January 2027** with the package of 73a2d1a; a version that changes more has to repeat them:

| Check | Passed when |
|---|---|
| Recorded inputs: power-on into a race (5,800 pictures) and the recorded race (from its saved state to picture 6,600), disc image read beside the game and not | **Passed.** Every compared picture and the sound chip's output are equal, and the race equals that of the earlier build |
| The same way from power-on with every 10th read 0.4 s late | **Passed.** Pictures and sound equal; fewer reads hold the game up than without the patch |
| Setup from an empty folder with the finished Linux package | **Passed** in 677 seconds with four compile jobs: 96 vector programs ready, the next start loads all of them, the files of the build are gone, 55 MB are left |
| A start with every choice of RecompLauncher and of the start window | **Passed** on 1 and 2 January 2027 with the package of 73a2d1a, on Linux without a graphics card: the ten choices of the launcher and 16 of the start window, 1x to 4x, Auto, VSync, full screen, Vulkan. A wrong file is refused. Direct3D 12 exists only on Windows and was not tried |
| Update of a folder that the published 1.0.3 set up | **Passed** on 2 January 2027 with the package of 9467bee, Linux. Memory card, changed keys, settings and two quick saves stay byte for byte, 96 vector programs are ready. A quick save of 1.0.3 goes on for 420 pictures in both versions with the same cycles, the same sound and 7 of 7 equal pictures |
| The finished EXE under Wine: start window, folder, setup, second start | The chosen settings reach the game, and the second start finds it ready; a wrong disc is refused in the window. **Not done:** the server has no Wine now. GitHub's Windows machine covers the start window, the folder and the hand-over with a made-up program in place of the game |
| The finished package in a window, started without options like a double-click | **Passed** on 2 January 2027 with the package of 9467bee, Linux, drawn by the processor with Vulkan: it starts at 2x; F6 opens the controller layout; with "Steering wheel" chosen there, the next start keeps it and F6 opens the page Steering wheel, which says that no wheel is plugged in |

These need a graphics card or a Windows PC, and are not repeated if they cannot be done: the game in a window with real key presses, changing the scale while driving, and the speed. The patches since 1.0.3 measure the drawing of the picture but do not change it.
