# Stage 2.1 · The shape of Veyr

30 December 2026 · Current playable extent, 8 km by 8 km. This pass covers The Reach, The High Drift and The Underfold inside that square. The distant coast studies in the design atlas remain expansion proposals. The sea continues past the survey boundary.

## Inspect the ground

Choose **Terrain** on the title screen or press **F8**. Use **1 / 2 / 3** for ground, sky and underground. The arrow keys cycle through the 21, 180 and 18 viewpoints respectively. On the first screen, press **Left** to see the mouth of Split Shade. Fly with WASD, look with the mouse, climb with E, descend with Q and hold Shift for speed. Home returns to the selected point. H hides the caption. Esc restores the menu.

The camera uses the live terrain streamer, one neutral shader and separate visibility layers for ground, islands and cave floors. It hides water and scenery, so the bottom of Merrowen is visible. The viewer stays offline and has no player collision. Return to normal play to test walking, climbing, swimming and landing on the same geometry.

## What to look for

| Place | Landform and test |
|---|---|
| Skeld | Look across the western saddle towards the horns. Walk beneath the low roof at Ice Window (−244, −896). |
| Kharoven | Read the broken rim from the centre of the caldera. Compare its low outlet with the two shoulders. Cinder Throat is at (247, 874). |
| Merrowen | Trace the separated skerries and the sound between them. The Sounding Arch opens near (−1092, 330). |
| Tavara | Cross the pan and turn towards the two scarps. The wash passes through both. Split Shade sits at (866, −178). |
| The Common and twelve outer districts | Follow the folds between the homes. Compare the salt floor of the Ochre Reach with the orchard bank, the cliffs of Cairnfall and the peat shelves. |
| The High Drift | Twelve outward chains and the inner group have different ridges, indentations and shelves. 162 islands changed. The surveyed initial islands and special approaches keep their profiles. |
| The Underfold | Cross the ridge beneath the strait through one of twelve saddles. Each outer basin has two exits. Six additional hollows or shelves extend towards the interior. |

The old ground datum remains available beneath the new relief. Cutting a ridge on the surface therefore leaves established underground floors in place. The four cut floors use the two-metre collision lattice even in distant tiles. Each rock roof uses the same dimensions for triangles, climbing, landing, sight and collision. The roof blocks are deliberately simple at this stage. Existing village, gate, road and landing locations remain in use.

## Checks

Run from the repository root with the project toolchain.

```sh
cargo run --frozen -p karna --example geography
cargo test --frozen -p karna -p server --lib --bins
cargo test --frozen -p klient --lib
cargo test --frozen -p server --bin server count_post_filter_population -- --ignored --nocapture
python3 -B tools/textprov.py
godot --headless --path spel res://prov/relief.tscn
```

The last command requires the matching client extension. The survey runs the real menu, changes layers, checks that geometry arrives, visits each camera transform and restores the original material and session state.

The 16 m grid returned 250,000 samples per floor. The surface ranged from −20.57 to 125.33 m and the Underfold from −725.68 to −530.00 m. About 30.81 km² was above sea level. The largest connected group of samples occupied 29.53 km² and included the four homes, Leth and all twelve ports. This is a geometric estimate. Inland water and cliffs can still interrupt a walk. Separate movement tests cover the four causeways, coastal journeys, twelve return flights, cut floors and roof landings. The sky check sampled 63,360 points across all 180 islands.

The first run also caught two stale Graft Court checks. The orchard transect crossed a graded street. Its mirror on the opposite bank gives 14.66 m relief under the original limits. The barter test now checks the Graft Exchange explicitly as the 33rd counter.

These checks cover the geography pass. Paths and crossings come next. At walking speed, review the approach to each narrow cut from both ends, particularly the sight line under Ice Window. Full visual sign-off and the remaining stage 2 outcomes stay open.

## Mac test record

The geography pass is complete for the playable square at `6a7d1aec05e05978aec5c86997f8b343cccf5e15`. The local universal Mac test package has SHA-256 `bf9c6674b6f8ef51218976be686336efab367160595dde15831403cc13c8f5b4`. Its client, extension and server carry arm64 and x86_64 slices. The ad hoc signature and archive structure passed after unpacking. Playthroughs ran on Apple Silicon.

| Exercise | Result |
|---|---|
| Rust suites | 181 core, 87 client and 162 server tests passed. Both optional server surveys passed separately. |
| Packaged server | 12 Wayside checks passed, including riding, reconnecting and restoring from older worlds. |
| Fresh profiles from the ZIP | Pace 8/8, White Fleece 7/7, journal 22/22 and origins 39/39. |
| Godot 4.8 headless | 2,970 arrival checks and 10,534 atlas checks passed. The survey loaded all three layers and cycled through the 219 camera transforms. |
| Visual review | The native window could not open in the build session. Internal software renders used the two-metre surface, the actual roof dimensions and simplified lighting. Live GPU rendering and frame times remain unverified. |

The export template disallows a scene override. The survey fixture ran against the exported pack in the Godot editor binary. A test-only change after packaging uses the normal game shutdown to stop audio playback before the fixture exits. That rerun passed with the exported extension and no leaked audio instances. The playable code is unchanged.
