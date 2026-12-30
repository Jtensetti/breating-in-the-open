# Stage 2.1 · The shape of Veyr

30 December 2026 · The [world](WORLD.md#w-02--one-map-at-three-heights) is a single 800 × 800 km square. It includes the sea. Ground, sky islands and underground share the same 640,000 km² footprint. The home chart remains 8 × 8 km at its original scale.

## The outer world

The [Reach](../karna/src/varld/expanse/reach.rs) has four navigable channels. Follow the cold northern crossing to Candlewick Reach or turn east towards the benches above Pelican’s Table. South of Ovenbird Harbour, a fault cuts through volcanic rims. Beyond the Split Quay in the west the ground rolls into wooded country. The outer sites mark terrain for later construction. Harbour names describe planned landing sites.

The [High Drift](../karna/src/varld/expanse/sky.rs) contains 1,468 outer islands along the crossings and inland spurs. The server and renderer share the rims, stepped crowns and cliff profiles. The 180 established home islands retain their identities, settlements and trade routes. The outer islands have geometry and collision. Their individual stories, transport and inhabitants remain to be built.

The [Underfold](../karna/src/varld/expanse/deep.rs) has 16 outer sites and 20 graded connections. Four galleries leave the central area, cross under the sea and rise towards the ports. An outer circuit connects the far corners. Differences in the bedrock invert large surface features. A common address alone never creates a lift or shaft.

## Inspect the ground

Choose **Terrain** on the title screen or press **F8**. **Tab** switches between the home and world stops. In the outer world, use the arrows to choose one of 20 places. Press **1 / 2 / 3** to inspect ground, sky and underground at the same XZ. Try **The Cold Anvil**, **The Bellows** and **The Hammer Scar** at (−350, −340) km. Press **M** to point the camera at any location. Dots mark vertical comparisons. The ordinary **World** chart lets a traveller set a compass bearing.

The home chart retains 21 ground, 180 sky and 18 underground views. Press **Left** at the first ground view to see Split Shade. Fly with WASD, look with the mouse, climb with E, descend with Q and hold Shift or Ctrl for speed. Home returns to the selected point. H hides the caption. Esc restores the menu.

The camera uses the live terrain streamer, one neutral shader and separate visibility layers for ground, islands and cave floors. It hides water and scenery, so the bottom of Merrowen is visible. The viewer stays offline and has no player collision. Return to normal play to test walking, climbing, swimming and landing on the same geometry.

## Reading a pass at eye level

Use **F8 → Tab → G** at the title screen. **Left / Right** change the viewpoint. **1 / 2 / 3** hold the survey address and switch layers. The island approach begins on the windward side of the landing. **G** follows the selected floor at 1.65 m. It stays on the island at an edge. **Home** resets the view. The camera is a way to inspect the shapes. It has no body or stamina.

Begin at Candlewick Reach. The stone on the skyline should stay in sight while the lower area disappears behind a shoulder. Climb to the crest. Look for both shelves and turn back to pick out the spur above the landing. Reset and follow the low side around the shoulder. Try the same exercise in the low salt crust of Copper Basin and the broken rim of the Ember Bowl. Use **H** to remove the caption.

* On the Reach the [passes](../karna/src/varld/expanse/prospect.rs) add local spurs and short folds to the continental relief. On level ground, the survey should still show the long flat horizon between outcrops.
* The High Drift has eight families of outlines. The lower flank leads to the same basin as the steep route. An island's rim, deck and overhang share vertices between the client and the movement code.
* Sixteen Underfold chambers sit off the main passages. Four surface skerries have no corresponding chamber. Changing layers there shows the underlying geology.
* Beyond normal streaming, the client can draw outer ranges to 12 km and island silhouettes to 18 km. The ground mesh samples the height field on a fixed 96 m grid and runs one background job at a time. The island pass uses up to 96 hulls. Neither pass changes the local simulation radius. A foreground cliff can still hide a distant landmark.

## Regional contrast

At the 2 km sampling radius, Copper Basin varies by less than 4 m. Harp Spine varies by more than 55 m, and Larkwood by more than 20 m. The crater at the Ember Bowl rises above 80 m while its northern breach reaches below sea level. The local two-metre collision grid still governs footsteps. These differences are a baseline for road grades and drainage in the next passes.

## Home chart landmarks

| Place | Landform and test |
|---|---|
| Skeld | Look across the western saddle towards the horns. Walk beneath the low roof at Ice Window (−244, −896). |
| Kharoven | Read the broken rim from the centre of the caldera. Compare its low outlet with the two shoulders. Cinder Throat is at (247, 874). |
| Merrowen | Trace the separated skerries and the sound between them. The Sounding Arch opens near (−1092, 330). |
| Tavara | Cross the pan and turn towards the two scarps. The wash passes through both. Split Shade sits at (866, −178). |
| The Common and twelve outer districts | Follow the folds between the homes. Compare the salt floor of the Ochre Reach with the orchard bank, the cliffs of Cairnfall and the peat shelves. |
| The High Drift | Twelve outward chains and the inner group have different ridges, indentations and shelves. 162 islands changed. The surveyed initial islands and special approaches keep their profiles. |
| The Underfold | Cross the ridge beneath the strait through one of twelve saddles. Each outer basin has two exits. Six additional hollows or shelves extend towards the interior. |

The old ground datum remains available beneath the new relief on the home chart. Cutting a ridge on the surface therefore leaves established underground floors in place. The four cut floors use the two-metre collision lattice even in distant tiles. Each rock roof uses the same dimensions for triangles, climbing, landing, sight and collision. The roof blocks are deliberately simple at this stage. Existing village, gate, road and landing locations remain in use.

## Checks

Run from the repository root with the project toolchain.

```sh
cargo run --frozen -p karna --example geography
cargo test --frozen -p karna -p server --lib --bins
cargo test --frozen -p klient --lib
cargo test --frozen -p karna --lib every_outer_island_on_foot -- --ignored --nocapture
cargo test --frozen -p server --test wayside expanse::
cargo test --frozen -p server --bin server count_post_filter_population -- --ignored --nocapture
python3 -B tools/textprov.py
godot --headless --path spel res://prov/relief.tscn
godot --headless --path spel res://prov/atlas.tscn
```

The two Godot scenes require the matching client extension. The survey runs the real menu, changes layers, checks that geometry arrives, visits each camera transform and restores the original material and session state.

Across the whole square, one point at the centre of each 1 km cell gave 406,934 samples above sea level and 233,066 at or below it. The resulting 63.6% estimate includes inland basins above sea level. The surface sample ranged from −74.91 to 121.63 m and the Underfold from −758.28 to −471.39 m. Narrow features can fall between samples. These measurements do not establish walking distances or population density.

On the home chart the 16 m grid returned 250,000 samples per floor. The surface ranged from −20.57 to 125.33 m and the Underfold from −725.68 to −530.00 m. About 30.81 km² was above sea level. The largest connected group of samples occupied 29.53 km² and included the four homes, Leth and all twelve ports. This is a geometric estimate. Inland water and cliffs can still interrupt a walk. Separate movement tests cover the four causeways, coastal journeys, twelve return flights, cut floors and roof landings. The sky check sampled 63,360 points across all 180 islands.

The first run also caught two stale Graft Court checks. The orchard transect crossed a graded street. Its mirror on the opposite bank gives 14.66 m relief under the original limits. The barter test now checks the Graft Exchange explicitly as the 33rd counter.

## Geography review before routes

The previous height and save checks allowed a sight line to show the entire destination at once. The comparison below replays the same authored approaches on the earlier field at `3147dce` and the corrected field.

| Surface test | Earlier relief | Revised relief |
|---|---:|---:|
| Upper face visible while the foot and two lower shelves are concealed | 0 / 120 | 120 / 120 |
| Both shelves, the hollow and the return spur visible from the crest | 11 / 20 | 20 / 20 |
| The same four features visible from the lower side | 12 / 20 | 20 / 20 |

The first row covers 20 approaches, three lateral offsets and two heights. One uses standing eyes. The other uses the default walking camera at full boom. The test samples three points across each feature and checks the grid and diagonal edges of the two-metre collision surface. The two later rows measure a standing traveller after each choice. At the Sunken Crown a separate client regression checks the actual transition between a 2 m and a 4 m mesh on low detail.

On all 1,468 outer islands a sampled line from the approach passes behind the shoulder, a summit stays visible, and the basin becomes visible from both routes. A separate connectivity test links all 497 groups by the range of their horizon models. It measures geometric range only. It cannot guarantee a clear view over terrain, through weather or past the local skyline.

The movement controller covers two approaches at 20 ground sites, 20 sky landings and 16 underground chambers. All 112 outward routes and 20 ground returns reach their waypoints. The direct route requires climbing on 10 ground approaches, all 20 named sky approaches and all 16 chambers. The others have gentler terrain. These are targeted checks rather than a traversal of every part of the world.

The longer controller run covers both lines on every outer island. All 2,936 arrivals succeeded. Each of the 1,468 detours stayed walkable. The short approach triggered a climb on 1,454 islands and a walk on 14. This includes the 20 sky landings above. The test starts on the windward side of each island and stops in its basin. Travel between islands is a separate question.

## Live review and the first trails of 2.2 · 30 December 2026

The Mac build of `902c825` opened on the desktop. In the offline survey at Candlewick Reach the far summit showed above the shoulder. The climbing face briefly filled the view, then the hollow and two low ridges appeared from the crest. The other three harbour approaches, the island and chamber above and below Candlewick, and all four home openings were inspected. These were developer camera checks. The walking camera follows the floor without a collision body.

The original home test stopped just beyond each roof. At Ice Window the floor rose from 46 to 90 m between 40 and 60 m along the cut. The longer controller test required a climb. Ice Window now bends west around the southern horn. Split Shade descends from the high bench to the lower wash. Both use the same local grade for collision and rendering. The client keeps tiles along the bends on the two-metre grid even at low detail.

The first 24 ground trails cover 4,418 m in plan. Four pass through the home cuts. At 20 outer landfalls the worn line follows the lower way around the shoulder, leaving the scramble bare. In ordinary play the trails clear grass and spare a running mount the soft-ground stamina surcharge where it applies. In the survey they show as lighter clay. A visible trail grants no speed bonus.

* The geography example checked 8,883 dry centreline samples. The controller completed 48 journeys on foot and 48 with a Copperjaw, covering both directions on every trail. These tests start at each trailhead.
* The client checked all three detail levels along the home cuts. At Split Quay it matched trail weights across the tile seam and checked that the corresponding cave had none. The revised Godot survey and 12,382 atlas checks passed headless. One survey run warned of two objects at shutdown. A verbose rerun finished cleanly.
* Review the revised bends and the trail contrast in a rendered build. Crossing frame times, a return journey without a map and independent player observations remain open. The local trails do not connect the whole continent. Pass 2.2 still needs longer links, bridges, sky and underground approaches, and recovery after missing a crossing.

## Ridge and sight line build · 30 December 2026

Playable revision `902c825ffce8fadcd712d5c2bbe8c75f6553d345`, universal Mac archive SHA-256 `dbd488ee2d87128215bf95cca7200caff184660c216f9f0f66998b0176f03d0b`. The follow-up adds the exhaustive controller test and this record. The test only changes code compiled under `cfg(test)`.

* Passed 203 core, 95 client and 163 server checks, plus both optional server surveys. The game copy check found no errors. The source atlas completed 12,382 checks. The archived game pack and extension passed the Godot 4.8 headless survey, including 60 eye-level transforms and the switch back to the menu.
* The packaged server passed all 13 Wayside checks on Apple Silicon. One restored a traveller on each of the three floors at (−350, −340) km, then walked, saved and restarted. Intel code and the local signature were checked after unpacking.
* The first pace trial measured 28.15 km/h over the sprint window and passed 7 of 8 checks. Two independent fresh profiles on the same archive passed 8 of 8 with 24.77 and 23.32 km/h. The sprint target remains 24 km/h. The cause of the outlier remains open.
* Software projections of the terrain helped identify repeated silhouettes. The native window exited with code 134 in the build session. Direct comparison with the visual references in a live window remains outstanding.

## Earlier shared world test record

Build `aa09b57081caa39f4fec4c7698c0c2328d0bc8e4` · macOS archive SHA-256 `9cdd5909c0148cb2e4555ae0b731234902b1491cc6e3e41745d3bef95f3680e7`. The client, extension and server include Apple Silicon and Intel code. The local signature and structure passed after unpacking. Runtime tests used Apple Silicon.

* The regular Rust suites passed 196 core, 90 client and 163 server tests. Both optional population and ward checks passed. The English text check covered 798 labels.
* All 13 Wayside checks passed against the packaged server. For the outer test a temporary save places the same traveller at (−350, −340) km before each leg. Walk four metres across a 32 m chunk boundary on each layer, stop, restart the server and compare the saved position. Travel to the region itself is outside this test.
* The exported content and extension ran under Godot 4.8 headless. The survey loaded all three layers at (−350, +340) km, jumped to an arbitrary point, exercised the square limits and restored the menu. The atlas passed 12,382 checks and arrivals passed 2,970.
* Fresh profiles from the ZIP passed all four starting journeys (39/39), movement and stamina (8/8), White Fleece (7/7) and the journal (22/22).
* Graphical review of the running build, frame pacing on long crossings, and a continuous home-to-edge journey remain open. The terrain blockout establishes the extent for 2.2. Routes and landing access across the outer world still need work.

## Earlier home chart test record

The first 8 × 8 km home chart pass ran at `6a7d1aec05e05978aec5c86997f8b343cccf5e15`. The local universal Mac test package has SHA-256 `bf9c6674b6f8ef51218976be686336efab367160595dde15831403cc13c8f5b4`. Its client, extension and server carry arm64 and x86_64 slices. The ad hoc signature and archive structure passed after unpacking. Playthroughs ran on Apple Silicon.

| Exercise | Result |
|---|---|
| Rust suites | 181 core, 87 client and 162 server tests passed. Both optional server surveys passed separately. |
| Packaged server | 12 Wayside checks passed, including riding, reconnecting and restoring from older worlds. |
| Fresh profiles from the ZIP | Pace 8/8, White Fleece 7/7, journal 22/22 and origins 39/39. |
| Godot 4.8 headless | 2,970 arrival checks and 10,534 atlas checks passed. The survey loaded all three layers and cycled through the 219 camera transforms. |
| Visual review | The native window could not open in the build session. Internal software renders used the two-metre surface, the actual roof dimensions and simplified lighting. Live GPU rendering and frame times remain unverified. |

The export template disallows a scene override. The survey fixture ran against the exported pack in the Godot editor binary. A test-only change after packaging uses the normal game shutdown to stop audio playback before the fixture exits. That rerun passed with the exported extension and no leaked audio instances. The playable code is unchanged.
