# Open checks

The current version is 0.1.3. Nothing here is accepted yet. [STATUS.md](STATUS.md) records what was observed.

| Check | Pass condition |
| --- | --- |
| Menu | The title screen and the main menu respond to the pad without a memory card. |
| Downhill time attack | The car stays on the road over crests, repeated hairpins behave the same on identical input, the run finishes and the finish time is recorded. |
| Saves | The recorded time survives a full exit and reload from a memory card. |
| Rendering | HUD, mirrors, shadows, night and rain courses match a reference at 1×; then 2×. |
| Movies and sound | Movies, music, engine and speech play in sync without underruns, measured on an idle machine. |
| Controls | Classic pad, partial and full pedal pressure through the guest pad protocol, wheel and pedals. |
| Packages | Windows x64, Linux x64 and macOS arm64 from one commit; setup from a disc on each system; a game started by hand from the package. Windows: one player reports that 0.1.3 works ([issue 1](https://github.com/PipeKnight/battle-gear-3/issues/1)); macOS: no report yet. |
| RecompLauncher | The launcher runs the profile, and the published card shows every feature that applies. On 26 December 2026 it showed 3 of 4; the fourth, Straight to Game, is claimed from 0.1.4. |
