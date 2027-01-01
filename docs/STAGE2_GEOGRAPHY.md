# Stage 2.1 · The shape of Veyr

30 December 2026 · The [world](WORLD.md#w-02--one-map-at-three-heights) is a single 800 × 800 km square. It includes the sea. Ground, sky islands and underground share the same 640,000 km² footprint. The home chart remains 8 × 8 km at its original scale.

## The outer world

The [Reach](../karna/src/varld/expanse/reach.rs) has four navigable channels. Follow the cold northern crossing to Candlewick Reach or turn east towards the benches above Pelican’s Table. South of Ovenbird Harbour, a fault cuts through volcanic rims. Beyond the Split Quay in the west the ground rolls into wooded country. The first four ports now have working tracks and equipment. Settlement buildings remain to be placed.

The [High Drift](../karna/src/varld/expanse/sky.rs) contains 1,468 outer islands along the crossings and inland spurs. The server and renderer share the rims, stepped crowns and cliff profiles. The 180 established home islands retain their identities, settlements and trade routes. Twenty named outer islands have landing paths. Transport links and inhabitants remain to be built.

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

## Stage 2.2 · From the quays to the hinterland · 30 December 2026

At the first four outer stops turn towards the sea, away from the high landmark. Follow the worn surface to the work site. Switch to the upper layer for the landing track, or the lower layer for the road inland. Switching layers here is a survey tool. A shared chart position does not provide in-game transport.

These routes use [ES-15](ENVIRONMENTAL_STORYTELLING.md#es-15--beyond-the-last-known-harbour) and the rescue years in [L-02](LORE.md). The trade ties in the table are proposed reasons for the layouts. The current build places the tracks, the equipment and the crossing. It does not simulate deliveries or working crews.

| Port and conditions | What to look for | Who would use the route |
|---|---|---|
| Candlewick Reach · pack ice and fog | Three stranded buoys mark the old haul. The sled track turns inland around the new cove and passes two upright repair cradles on the sheltered bank. | Crews from Winter Ferry need the sound buoys before they risk a crossing. Below, the stretcher trail widens where the slate gallery has room to change bearers. |
| Pelican’s Table · dry salt coast | A bundled spar rests above the beach. Downhill a wedge of yellow seeds collects at the six pockets sewn into the working sail. | Windfall Quay can use the seed stock. Two polished lanes in the salt below show where carts bring cloth back. |
| Ovenbird Harbour · volcanic coast | A broken axle lies below the broad bends. Higher up, damp hems hang on wheeled racks at two cracks. Watch the steam change sides before jumping into the lift. | Varnhold can supply replacement ironwork. Inspectors below widen the path over low seams of fractured basalt. |
| The Split Quay · wet reef | Follow the matched ironwork across the 26 m timber gangway or take the longer bend around the inlet. If you fall off the seaward edge, follow the shingle up either bank. | The quay needs replacement beams. Long timbers from Larkwood scour the centre of the silt track. |

In normal play the two Ovenbird columns alternate with the world pressure cycle and fall quiet at the pauses. Each column has a limited radius and height. The gangway is fixed at low water for this pass. Rafts now sail between the twelve ports on a fixed timetable. Tidal access, moving the gear and world changes after a player's intervention remain open.

### Underfold roads

The four roads reuse the existing graded passages. Worn ground tapers at the bare rock of each junction. The 16 shorter branches turn towards the hidden shelves, with space for a stretcher exchange, a heat inspection or a loaded turn. A mount spends less effort on packed ash while the ground is dry.

| From below the port | Inland destination | Plan length | Jog | Copperjaw |
|---|---|---|---|---|
| The Snuffed Wick | Broken Strings | 125.79 km | 13.98 h | 5.99 h |
| The Salt Knife | The Inverted Cup | 153.11 km | 17.01 h | 7.29 h |
| The Cold Kiln | The Clinker Ring | 142.52 km | 15.84 h | 6.79 h |
| The Joined Keels | Larkwood’s Roots | 161.14 km | 17.90 h | 7.67 h |

These are one-way times measured in simulation ticks at the normal gait, without sprints, fights or stops. Even the shortest crossing takes six hours on a trained mount. A routine job would need a nearer destination. When placing service stops, look for the wide carrier bays below the northern ridges, the cart lanes in the salt, the heat checks along the southern fault and the timber turns beneath the forest. The full haul could pass between crews.

The geography example measures 582.56 km along the four curves in two-metre steps. The 41 local tracks add 6.39 km across the three layers. The local count includes the cart detour, 20 windward descents into island hollows and 16 chamber branches. The 24 earlier pass trails are separate.

### Repeating the checks

* Run `cargo run --frozen -p karna --example geography` to check the alignments. Run `cargo test --frozen -p karna --lib -- --include-ignored` for the controller journeys. Each long test steers one body to the inland chamber and back, then repeats on a Copperjaw. These trials start at the junctions, at fixed world time, with no network or other travellers.
* At Split Quay test the walk and the ride on both alignments. The recovery test steers off midspan and swims out on each side. The floor beneath the boards stays submerged. In the terrain viewer, the eye follows the deck while the neutral shader exposes the bed.
* The client checks the worn tracks against the collision grid and the original island triangles. The Godot relief scene visits all four ports and checks the streamed work meshes and the eye height over the gap.
* Run `cargo test --frozen -p server --test wayside expanse::` for the network round trip. A temporary world starts the traveller on one bank. The test walks to midspan, restarts the server, walks to the opposite bank and verifies the next login. A second test repeats the save check on all three layers at a distant address.
* The lower quay approaches and the outer circuit now continue these four roads. See the route checks below. Long multiplayer frame pacing and independent wayfinding still need a separate playthrough.

## Stage 2.2 · The coast exit and the long roads · 30 December 2026

At [Pelican’s Table](WORLD.md) a line of broken shells leads out of a salt shaft onto dry sand. The two turns hide the water from the ladder. At Harp Spine the slate cutters left splints and timbers. In the Ember Bowl the inspection crew bent their gallery twice to keep grit off the rungs. Each route has a walkable gallery at each end. **E** crosses the vertical span. None has a chart pin.

Six home freight stations, four new outer depots and the three ladders follow W-08. Enter through Old Survey first. Opening a local catch from below lets other travellers use that crossing until the cycle ends. The escape direction always works. Client and server now use protocol 8. Older JSON saves start with no catches released and no remembered shelter.

* In the controller, all three routes passed both ways. The beach test checks the material, dry footing ten metres out and water beyond. The packaged server restored the shared bolt and the lower refuge after a restart with two travellers.
* On 20 underground roads, 180 recovery tests found a stop within the previous two kilometres and checked the return to that stop. They inject the last visit. The network test records an actual visit. Marked shelters limit the cost of a loss. The long travel times below still matter.
* Across 540 simulated approaches on foot and on two mounts, each of the 20 passes kept the summit and the low trail in frame while hiding the destination. The road test counts visible work, wayposts and the flooded gap on the causeway. At Split Quay the deck now spans 8.6 metres across. Ovenbird has a tested ascent, abort and return. The other island approaches still need equivalent flight trials.
* With 500 local clients using one, four and ten freight lifts in separate runs, each run produced 500 distinct standing positions. Everyone remained at full health after a minute of simulated waiting and all positions survived restart. Repeat with `AUDIT_N=500 cargo test --frozen -p server --test wayside quays::freight_crowd_survives_unloading_and_restart -- --ignored --nocapture --test-threads=1`. This measures loopback traffic starting at usable lifts. First access through Old Survey and sustained arrivals over a network still need testing.
* The universal Mac build started headless on Apple Silicon. All four packaged restart probes, 513 regular Rust unit tests and 12,382 atlas checks passed. A test-only change after packaging lets the last menu transition settle for two frames before quitting. Three consecutive headless geography runs then finished without audio warnings. Visual legibility in a running window and frame times remain open. Archive SHA-256 `00c9b4714bb4620dfa866d2fa8854dc686d76766caacd9d7d78404cf4691595c`.

## Stage 2.2 · From the lifts to the outer circuit · 30 December 2026

### Reading the ground

In the title screen terrain survey use **Tab** to move out to sea, **G** to stand at the approach and **C** to alternate grey relief and terrain colours. Walking, riding, falling and swimming use the normal controller during play. The survey camera follows the same ground without running that controller.

At each of the 20 outer passes the low way now continues from the hollow to one or both shelves. The ribs that hide the destination on approach still break the skyline when returning. The shortcut up the face stays bare. These layouts interpret [W-09 to W-11](WORLD.md) and [ES-15](ENVIRONMENTAL_STORYTELLING.md). The jobs below explain the physical traces in this build. Actual crews, cargo deliveries and seasonal changes remain later work.

| Approach | Local history and ground | Consequence on the way back |
|---|---|---|
| Candlewick Reach and Harp Spine | Rescue crews hauled the old anchors over the ice before the cove took over buoy repairs. Scoured slate interrupts the snow. | Look for paired runner marks and the wide bend where the bearers change over. A single path ends at the listening shelf on the Singing Floes. |
| Pelican’s Table and Copper Basin | Sailcloth catches seeds above the salt coast. Dry pods build a combustible wedge below the sail. The loading turn in the pan stays wide. | Follow the spar drag to the shore. In the basin, the loaded turn meets the crust before the shaded shelf. |
| Ovenbird Harbour and the Ember Bowl | Mineral crust remains over both cracks when the steam pauses. The broken axle lies below the rack run. | Follow the twin grooves down from the drying slope. A single inspection trail ends on the fracture in the bowl. |
| Split Quay and Larkwood | Ropes scored both halves of the former landing. The long timber loads need a wider turn than the crossing on foot. | Match the anchor marks or follow the cart bend to the other bank. In the forest, the long bends lead to the sorting shelf. |

The relief and the ground share the same directional weights. Around a named landfall its local exposure takes precedence, fading out across the neighbouring slopes. A cold landing can carry snow at sea level. The western fens retain peat near water. Altitude, wind and shelter control deposits in the Drift. The 20 surveyed islands carry working traces. Smaller satellites share the local climate and keep their natural low approaches.

### Leaving the old chart

The four ramps begin at existing lower lift landings. They skirt the working yards, pass through the old coast rim and meet the original curved gallery at the chart boundary. The 20 main roads consist of four to the ports, four inland, four to the outer coasts and eight around the perimeter. Every outer chamber has at least two ways out. Short working branches may still end at a shelf.

| Lower quay | Port | Inland | Coast | Two adjacent corner chambers |
|---|---|---|---|---|
| Hullfast | The Snuffed Wick | Broken Strings | Summer Steps | The Hammer Scar and The Three Prongs |
| Easting | The Salt Knife | The Inverted Cup | The White Shelf | The Three Prongs and The Hooked Rift |
| Greasewater | The Cold Kiln | The Clinker Ring | The Black Curtain | The Hooked Rift and The Pith |
| White Pippin | The Joined Keels | Larkwood's Roots | The Lantern Pool | The Pith and The Hammer Scar |

From the old chart boundary to the first port, a Copperjaw takes 4.01–5.52 hours each way at its ordinary gait. The shaft lies another 2–3.5 km back along the ramp. For the first short hauls, use the change of bearers at Hullfast, the loaded turn at Easting, the inspection bend at Greasewater and the timber bend at White Pippin. The later shelter pass adds stops between ports. Jobs along these stretches remain open.

### Repeating the checks

* Run `cargo run --frozen -p karna --example geography` for the alignment lengths. The local tracks use half-metre samples. The main roads use two-metre chords.
* Run `cargo test --frozen -p karna --lib -- --include-ignored`. One set of journeys starts at a working lift, crosses the old rim, travels 180 metres along the next gallery, turns round and checks that the lift accepts the returning traveller. The long journeys start at the junctions and carry one body along each full road and back on foot, then repeat on a Copperjaw. The 1,468 island checks start at the windward landing, follow the low way to the basin and return in both modes. They also attempt the direct ascent on foot.
* Run `cargo test --frozen -p klient --lib` to compare terrain tiles, including all arms at junctions, with the collision grid. Run `cargo test --frozen -p server --test wayside expanse::` for restarts on the gangway, at all three heights and on the cinder inspection road beyond The Hooked Rift.
* The road trials steer by known points. They do not measure free navigation, a single online trek across the continent or flight between islands. An address shared between layers does not unlock a lift.

### Distance and travel time

On 30 December the survey measured 4,561.04 km of main gallery centreline across 20 roads. The four ramps add 10.90 km. Local routes include 44 dry trails, five harbour tracks, 20 sky paths and 16 chamber branches. The controller completed the main roads in both directions at a jog and on a Copperjaw. On all 1,468 outer islands it made the low approach and return in both modes. The direct approach required climbing on 1,454 of them.

For the slower trial, the controller held the walk button from each lower lift all the way to its first port and back. The clock counts simulation ticks without stops. Distances are one way in plan.

| Lower lift | First port | km | Walk out (h) | Walk back (h) |
|---|---|---:|---:|---:|
| Hullfast | The Snuffed Wick | 86.21 | 17.24 | 17.24 |
| Easting | The Salt Knife | 119.44 | 23.89 | 23.89 |
| Greasewater | The Cold Kiln | 103.64 | 20.73 | 20.73 |
| White Pippin | The Joined Keels | 97.84 | 19.57 | 19.57 |

A theoretical 800 km level walk takes 160 hours at the game's 5 km/h walking pace. Jogging at 9 km/h is a separate input mode. The square includes sea, so its width alone cannot predict a cross-world itinerary.

The packaged Mac server restored travellers on the Split Quay deck, at three elevations at one address and on the Hooked Rift cinder road. The terrain survey and the 12,382 atlas checks reported zero failures.

## Reading the first bend · 30 December 2026

In the Mac terrain survey of `1192571`, the low trail at Candlewick Reach and The Split Quay left the frame at eye level. Each trail turned 67° from the line to the crest. From above, the same cone marked the way back at all four harbours.

The 20 outer passes now lead towards the first fold before the trail follows the contour. The start, camera bearing, scramble and sheltered destination stay in place. The return landmark follows the local rock. Look for a fractured blade at Candlewick, a stepped shelf at Pelican’s Table, a broken cinder rim at Ovenbird and a rounded spur at The Split Quay. Copper Basin keeps a low salt crust.

The 24 dry trails now measure 4,482.5 m in plan across 9,031 samples. The sight test checks the actual surface five and seven metres ahead. The client samples the wear on the drawn triangles from four to eight metres. The return test compares 63 points on each harbour outcrop after removing scale and bearing. The ridge must still hide the hollow and reveal it from both upper approaches.

The rebuilt Mac client was inspected at 1280 × 720 in the neutral terrain view. From eye level the worn foreground runs right at Candlewick and The Split Quay, left at Pelican’s Table and Ovenbird. The summit remains above the intervening shoulder at Candlewick. From above, the four return landmarks have distinct outlines and both ways across the inlet are visible at The Split Quay. Near the feet the trail is still faint, particularly at Pelican’s Table. Check it again with ordinary ground materials, water and vegetation. The offline camera cannot establish how easily an unfamiliar player will find the route.

Universal Mac archive SHA-256 `7d80da723bc9206037d9e2e8b8eb9ff34e269c09eeb3fe6850b645a636cfd41c`. Both architectures were packaged. The rendered check ran on Apple Silicon.

## Live review and the first trails of 2.2 · 30 December 2026

The Mac build of `902c825` opened on the desktop. In the offline survey at Candlewick Reach the far summit showed above the shoulder. The climbing face briefly filled the view, then the hollow and two low ridges appeared from the crest. The other three harbour approaches, the island and chamber above and below Candlewick, and all four home openings were inspected. These were developer camera checks. The walking camera follows the floor without a collision body.

The original home test stopped just beyond each roof. At Ice Window the floor rose from 46 to 90 m between 40 and 60 m along the cut. The longer controller test required a climb. Ice Window now bends west around the southern horn. Split Shade descends from the high bench to the lower wash. Both use the same local grade for collision and rendering. The client keeps tiles along the bends on the two-metre grid even at low detail.

Before the first bends changed, the 24 ground trails covered 4,418 m in plan. Four pass through the home cuts. At 20 outer landfalls the worn line follows the lower way around the shoulder, leaving the scramble bare. In ordinary play the trails clear grass and spare a running mount the soft-ground stamina surcharge where it applies. In the survey they show as lighter clay. A visible trail grants no speed bonus.

* The geography example checked 8,883 dry centreline samples. The controller completed 48 journeys on foot and 48 with a Copperjaw, covering both directions on every trail. These tests start at each trailhead.
* The client checked all three detail levels along the home cuts. At Split Quay it matched trail weights across the tile seam and checked that the corresponding cave had none. The revised Godot survey and 12,382 atlas checks passed headless. One survey run warned of two objects at shutdown. A verbose rerun finished cleanly.
* Review the revised bends and the trail contrast in a rendered build. Crossing frame times, a return journey without a map and independent player observations remain open. The first 24 local trails left the longer links and bridge recovery for the port build.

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

## Terrain viewer for builders

Run the project from the Godot editor or its command line. On the title screen, choose **Terrain** or press **F8**. An exported game has neither the button nor the key. This opens a free camera without connecting to a server or loading a traveller. The same terrain appears in plain grey with fixed light. Buildings, plants, people and water surfaces are hidden. The dry view lets you trace the bed beneath a lake.

* **B** opens the settlement survey. **Left / Right** change places and **1 / 2 / 3** change layers. **G** takes you to the street or back to the skyline. Walk with **WASD** and look with the mouse. Use **Up / Down** to visit different buildings. **Space** takes you inside and cycles through the floors. Use **V** to hide trees, **H** to hide the caption or **B** to return to the terrain. **Esc** closes the survey.
* In the settlement survey press **J** to step through nine street and rooftop views. Start at Lantern Cut after dark, visit the Cloth Steps, then look up at the Copper Exchange. **N** changes the local preview lighting. At the exchange, **Space** enters the lobby and twelve more presses reach the thirteenth floor. Press **G** to fly out over the market.
* **C** switches between grey relief and the colours of the nearby ground. Compare the two rows of buoys at Candlewick or look for the double wheel marks at Ovenbird. The colour setting follows you between layers until you close the survey.
* **Tab** switches between the home chart and the outer world. Pick one of twenty outer locations with **Left / Right**. Switch layers to look up or down at the same location.
* **V** shows the vegetation and water at an outer location. At Larkwood, switch between the valley, Sky Larch and the roots below. Use **R** to follow the flow with the canopy in view. **Home** clears both overlays. The living world shows vegetation automatically.
* At an outer landmark press **G** for eye level. Use **WASD** and the mouse, hold **Shift** to move faster. Go over the ridge or follow its lower end, then turn around to find the return landmark. **Home** resets the view. Press **G** again to fly. This camera follows the ground without simulating stamina or climbing.
* **M** opens a relief of the 800 × 800 km world. Choose a dot to see all three layers there, or click anywhere to move the survey camera. A patch of open sky can be empty. Press **M** again to close the relief without moving.
* **1** opens The Reach, **2** The High Drift and **3** The Underfold.
* **Left / Right** cycle through places. On The Reach, start with **Left** to look along Split Shade beneath the rock. **Home** returns to the current viewpoint.
* Look with the mouse. Fly with **WASD**, use **Q / E** to descend or rise and hold **Shift** to cross a valley quickly. **Ctrl** adds a second speed boost.
* **H** hides or shows the controls. **Esc** returns to the title. Choose **Play on this computer** for walking, climbing and landing with normal collisions.

During play, the **World** tab shows the same extent and lets you set a compass bearing. **Leth** marks the way home. Zoom in on the regional charts for roads and individual settlements. The normal map keeps your traveller in place.
