# Veyr · Streets and thresholds

1 January 2027 · Stage 2.7.3 · Streets in the port wards · Protocol 14

## From a winter loft to the last graft

Press **F8**, **B**, then **J**. The first nine views keep their original order. Continue to Rescue Line and walk under the crossing. Stairs on both sides reach the passage. At Thimble Wood Gardens the drying frame faces the planted rows. At A Last Graft a pulley hangs from the roof above a kitchen plot. At Winter Grain the loading hatch spans two deeds. At Water Above the Stalls a copper outlet marks a shared reservoir. The Relay Loft closes the circuit at dusk. There are 18 views. **N** changes the light and **Space** visits the floors.

Eleven individually built passages cut 22 upper doors into the original port streets. Seven have roofs. Look for the storm shutter left down on the lee side, the repairs where the boatyard reused a keel, and the conduit over the lamp shops. Away from the old streets there are 4,242 more structures above side alleys. Two facing walls determine the angle and taper of each addition. Old corbels support 1,664 granaries, 388 flues, 1,728 cisterns and 462 drying lofts. These are solid extensions with space to pass beneath. Only the eleven passages carry a route between staircases.

## Land and work

The 64 original sites retain their addresses. Twelve new surface districts extend from existing paving across 2,121 km of routes including approaches. Their 38,563 buildings bring the atlas to 40,159. In the six port wards, houses stand in rows along paved streets. Within 600 m of the centre, 55 to 60 percent of the street sides have a house beside them. The [street test](../karna/src/varld/towns/repetition.rs) requires at least half. The new survey follows turning lanes, side branches, returns to older paths, courts with unequal wings, scattered farmsteads and single roofs. Soil, grade, water, protected sightlines, existing fields and the space to enter a building all affect the result. The four local climate weights influence finishes, roofing and trades. The planted rows of 5,716 new kitchen plots follow the actual terrain.

| New setting | Domestic floors | Beds |
|---|---:|---:|
| Market streets and rooms over shops | 20,131 | 100,452 |
| Courtyard wings | 6,130 | 30,607 |
| Farmsteads | 8,099 | 40,517 |
| Hamlets | 16,857 | 84,485 |
| Crofts | 1,453 | 7,334 |
| **Total** | **52,670** | **263,395** |

A household has a hearth, a table and three to six individual beds. The survey counts only the new furnished premises. A counting house, laundry, net loft, bakery, dairy, seed store or one of six other trades occupied each of the 31,971 working floors at the time of the survey. Those counts are capacities.

### Houses for the street

About one hall in five now gives its ground floor to everybody nearby. Each has one large object opposite the door, so a traveller can tell what it is from the threshold: a slate, a range with two cauldrons, a wall of shields, a pipe organ or a wall of name boards.

| Use | Floors | Who is there |
|---|---:|---|
| School | 350 | Two teachers and up to six pupils aged 6 to 14 |
| Watch house | 357 | The watch, with barracks upstairs |
| Common kitchen | 367 | Cooks, and soup across the counter |
| Song house | 405 | Players and instrument makers |
| Wake house | 377 | Those who keep the names of the dead |
| Dormitory | 240 | Six lodgers a floor, over a school |
| Barracks | 260 | Six beds a floor, over a watch house |

One in twelve halls with more than two floors keeps a single trade on every floor and carries the sign Works. The outer towns now hold 266,395 beds, 249,668 work positions, 42,182 visitor positions and 2,100 school seats. Of 197,459 grown residents, 145,989 have a bench of their own, and 1,376 pupils have a seat. The [room test](../karna/src/varld/towns/architecture/tests.rs) counts them and the [households](../karna/src/varld/towns/architecture/households.rs) decide which hall is which. The older towns have none of these houses yet.

Use [towns::atlas](../karna/src/varld/towns.rs) for streaming, or `outer()` for the new leases. The stable address is the building seed, floor and slot. The [station layout](../karna/src/varld/towns/architecture/households.rs) supplies both the actual piece of furniture and a place to stand beside it. From the centre of a floor, move along local Z first, then X. Resolve a saved key with `destination`. The client and host must be updated together. The original island and underground registers retain their ordinals.

[The shift planner](../karna/src/varld/towns/errands.rs) operates on one district at a time. `commutes` finds the nearest job, which several neighbours may prefer. `pair_workplaces` reserves each station at most once in a proposed shift. The latter produces 230,691 distinct pairs, 123,926 within 100 m. Median distance is 91.8 m and the longest is just under 430 m. Distances include indoor approaches, stairs, entrances and surveyed route segments. This is a network calculation. Walking every commute with a simulated resident remains open.

## Repeating the survey

- Run `cargo test --frozen -p karna --lib varld::towns -- --nocapture` for the floor, approach, joining, capacity and original street checks.
- Run `cargo test --frozen -p karna --lib -- --ignored --nocapture walk_all_outer_thresholds walk_every_surveyed_threshold approach_every_fixture errands` to take the controller to the top floor and back, check old fittings and measure both workplace policies.
- Run `cargo test --frozen -p klient --lib modeller::towns -- --nocapture` to check rendered openings and three levels of detail. Exercise the survey with `godot --headless --path spel res://prov/towns.tscn`.
- For survey edits only, `cargo test --frozen -p karna --lib write_growth -- --ignored --nocapture` runs the [offline generator](../karna/src/varld/towns/places/survey/growth.rs) and writes `growth.bin` and `gardens.bin` in the places directory. These little-endian files store accepted positions and sorted garden marks. Keep them together. A fresh survey can change addresses. Review the saved keys and camera marks before publishing.
- Run `cargo test --frozen -p server --test wayside thimble_wood` to enter from the lane, walk to a specific bed, save there and walk back after the host restarts.

## Cityscapes 2.7.1 · Original survey · Protocol 12

## A short walk at dusk

From the title press **F8**, **B**, then **J**. At Lantern Cut, look across the narrow street to find the same merchant’s seal on a hanging cabinet and the shop below. Press **N** to see it in daylight. This changes only the preview. **J** again brings the camera up to the windows of the Cloth Steps. The next stop looks up at the Copper Exchange. Enter with **Space** and climb the stair past the glazed workrooms, or use **Space** again to go up one floor at a time.

The [first nine stops](../klient/src/streets/lookouts.rs) continue through the Court of Pearl, Chandler Row, the Lookout at The Split Quay, Needle Lane, Weighhouse Street and the Azure Drum. Each point uses the actual doorway and local axes of the selected building. The original 2.7.1 route wraps after the second court.

## An hour in the ports

Start at the title screen with **F8** and **B**. Use **G** to stand at the first entrance. Walk with **WASD** and look with the mouse. **Shift** speeds up the walk. **Up** and **Down** move between examples of each trade and building height. **Space** sets the camera inside and then cycles through the floors. Walk the stairs to see the route between them. Press **G** again to fly.

| Place | Structures | What to follow |
|---|---:|---|
| Candlewick Reach | 219 | Follow the inside runner around the sled turn, past the winter stores, back to the keep. Look from the forge through the window at the opposing frontage. |
| Pelican's Table | 300 | Start on the palace balcony and find the high point of the processional street. Follow the long point of the compass rose through the seed market. Compare the shop counter with the room above. |
| Ovenbird Harbour | 251 | Walk from the cooling channels between the animal yards and furnaces to the old drying racks. The high return flight needs clear air beyond the roost. |
| The Split Quay | 276 | Find the twenty-metre spar measure, then trace the two straight haul roads. Look for the crossings kept clear of new foundations. |

**Left** and **Right** change settlements. **1**, **2** and **3** open the Reach, High Drift and Underfold lists. **V** hides vegetation, **H** hides the caption, **B** returns to the terrain survey and **Esc** returns to the title. This survey never signs in or moves a saved character. For collision, riding, gliding or a saved visit, enter the world in normal play.

Try a shorter visit at Larkwood. Walk from the barn to the nursery. At The Last Orchard look for the empty section of the old wheel, then follow the abandoned rows. In the Underfold, the last eight stops lie between the surveyed chambers. A traveller at The Wick Test has a forge, tents and a monument. Splice Yard stores its stock under cover.

## 2.6 · Plans

The survey covers 20 surface locations, 20 island sites and 24 underground stops. The [street plans](../karna/src/varld/towns/places/districts.rs) specify street bends, widths, local trades, open turning space and the order in which work gets frontage. The [surveyor](../karna/src/varld/towns/places/survey.rs) fits the plots to the terrain. Eight small field plots use working rows, stumps, trellises and grafts at two farming settlements. Existing roads, wet ground, galleries and landing approaches constrain the siting.

| Use | Count | Use | Count |
|---|---:|---|---:|
| House | 828 | Shop | 354 |
| Barn | 78 | Forge | 24 |
| Inn | 28 | Stable | 19 |
| Hall | 13 | Tower | 32 |
| Castle | 5 | Palace | 2 |
| Ruin | 41 | Monument | 24 |
| Tent | 139 | Dungeon entrance and chambers | 9 |

The 1,596 plots have 29.79 km of lane segments, including frontage approaches. The four ports account for 1,046 structures. The other 550 include villages, farms, isolated roofs, camps and ruined sites. They share architectural components. The same house does not get a fresh random layout on each visit.

The [survey book](../karna/src/varld/towns/places/survey.txt) fixes the accepted positions for all clients and hosts. After editing a plan, run `cargo test -p karna --lib write_town_survey -- --ignored --nocapture` and inspect the resulting diff before rebuilding. Retain the tests for the original terrain and journeys. A changed position or use needs a review of its seed before attaching a permanent occupant.

### The 22 new streets

The [six plans](../karna/src/varld/towns/places/survey/quarters.rs) retain the original 1,301 addresses. Each street has two independently written sequences of tenancies and heights. The survey closes the last fraction of a metre between sites, including the small rounding errors near the edge of the continent. All 241 adjoining pairs meet. Party walls have no side windows. The 1.15 m entrance strips leave a clear route between the opposing doors. A full walk along the streets, junctions and tower approaches in both directions covers 6.59 km.

| Address | New work | What changes at eye level |
|---|---|---|
| Candlewick Reach, The Split Quay, Pelican’s Table, Copper Basin and The Salt Ledge | 148 attached houses and shops on 12 streets | Stepped and curved parapets, half timber, pitched gables, low hips, striped canvas, shutters, trade signs and stone setts |
| Ovenbird Harbour, Pelican’s Table and Copper Basin | 137 addresses on 10 lamp streets | Basalt paving, grates, lanterns and projecting signs with locally drawn glyphs. Colour spill uses the existing pool of eight lights. |
| Copper Basin and Pelican’s Table | Seven towers of 8 to 13 storeys and three halls | Bracing, projecting metal bands and fins outside a continuous line of solid glass. Inside, desks and worktables leave a clear path to the next landing. |

## 2.7 · Buildings

[Plans in metres](../karna/src/varld/towns/architecture.rs) describe each wall, opening, floor and flight in a frame facing the street. Normal floors are 3.4 m apart. Eight regional palettes and building traditions influence pitch, overhangs, roof forms, beams and signs. A palace has a porch with an upper doorway. A stable needs room for a mounted turn. A forge needs space around its anvil and hood. A counter divides the stock from the shop floor. The dungeon chambers have a vestibule and branching approaches.

Both courts now have a large ribbed dome, four smaller corner crowns, arched vestibules, inlaid entrance piers and a balcony above the gate. Sandstone and blue-green tile distinguish the inland court from the pale stone at the port. The curved profiles use overlapping collision volumes. At The Split Quay and Ovenbird, selected local towers, halls and shops have lifted eaves.

The visual study used the 72 plates in the design branch and the project’s local reference sheets. The Städer series informed the tower frames, palace proportions and adjoining gables (3831–39, 3847–50, 3855–63, 3870–77). The Asien series informed lantern height, narrow sign faces and eaves (3775–90). All geometry, lettering and materials are built for Veyr. No source photographs ship with the game.

The client and host use the same positions and solid parts. A pitched roof uses stepped collision under its sloping mesh. The [street renderer](../klient/src/streets.rs) assigns each mesh to one 32 m block inside a streaming tile. Overlapping blocks can find the same wall for physics. Near the player, openings, stairs, furnishings and street surfaces are present. The two coarser views retain less detail. Floors and landings that are already clear survive reload. A save inside new masonry receives a clear floor or a way back to the street.

Doors stand open. The new shop stock, working tools and furnishings have no transaction, crafting or seat controls. These rooms provide space for the population and daily work in 2.8 and 2.9. The nine dungeon sites establish scale and routes. Encounters and full instances remain in stage 3.

## Checks

- Run `cargo test --frozen --workspace --no-fail-fast` for standard geometry, terrain, material, save, client, server and multiplayer regressions.
- Run `cargo test --frozen -p karna --lib -- --ignored walk_every_surveyed_threshold approach_every_fixture every_outer_island_on_foot --nocapture`. The controller visits 1,572 entrances, goes up to the highest floor and returns, including both palace balconies. The 24 monuments have no interior. A Bellowram visits all 19 stables, nine with a second exit. The separate reachability test checks 10,792 fixtures on a 1/6 m grid. It measures room to approach within 0.60 m.
- The cut list records 19,390 open window bays, 1,104 solid glazed bays, 2,541 doorways including inner partitions and 1,138 stair flights. The client checks rays against the drawn triangles. The road test covers 4.1 km mounted on the four main streets and eight underground stops.
- Open `res://prov/towns.tscn` in Godot to exercise the index, streamed mesh bounds at street height on each layer, changing floors and restoring the previous camera. Repeat with `groves.tscn` and `relief.tscn` for earlier survey controls.
- The first regression pass found a cottage on the Wispwater peat pocket and a forge in the departure path at Ovenbird Roost. Foundations now avoid the peat there and the return flight has a 15 m clear strip. Both historical tests passed again without changing their thresholds.

These are automated checks. A rendered walk with a person is still needed to judge wayfinding, room lighting, visibility at each detail transition and frame pacing in a crowded port.

## Mac test build · 2.7.1 · 31 December 2026

`Veyr-2.7.1-Cityscapes-macOS.zip` contains the universal Godot 4.8 runtime, updated resource pack, client extension and server. SHA-256 `ddf8d47e8cf36ad0ddb6f5717c3b57b3d9165d4c7c640a7b684b23e4daefce92`.

- The workspace returned 615 passes and 47 failures in tests that need a local socket. The sandbox denied local binds. A direct server launch returned OS error 1 on this archive and the previous 2.7 build. All 130 client library tests passed. Four opt-in sweeps ran separately and passed, including 1,468 island approaches and 8,245,854 bed contacts.
- The highest two exchange buildings initially obstructed a saved flight 45 m above the ground floor. The rooftop plant now stands to one side. The original host reload test passed unchanged. The new glider check covers ten deck centres and 240 points overhead.
- All buildings passed the three mesh budgets. The measured means were 3,038, 221 and 33 triangles. A separate test checks that each of the 1,104 panes contributes six transparent vertices and the frame stays opaque.
- The unpacked app passed signature and two-architecture checks. The client launched headlessly on Apple Silicon. The client suite passed 264 checks before the local host timeout. The pace run also stopped at local login. Intel execution, a full session and real-time graphics remain unverified.
- Godot 4.8 exercised the extracted pack and extension in the settlement, vegetation and relief scenes with zero assertion failures. A further camera pass found streamed buildings at all nine views, coloured lights at both lamp streets and transparent batches at the exchange. Visual studies used an independent rendering of the game meshes with separate lighting.
- The environment reported a system certificate lookup warning. Import and export also logged snapshot directory and null editor image errors. The menu test forced to stop after 150 frames retained four object references at shutdown.

## Previous Mac test build · 2.7 · 31 December 2026

`Veyr-2.7-Settlements-macOS.zip` contains the universal Godot 4.8 runtime, a fresh resource pack, the rebuilt client extension and server. The local signature covers both architectures. The ZIP has SHA-256 `63241ebf75d8cae6d12ea117a57f160185b84dbe6d7edd1cf0c16057e16a13e3`.

The workspace passed 656 regular tests. Four of the 29 opt-in tests ran separately, including the 1,468 island approaches and 8,245,854 bed contacts. The extracted app passed 1,225 client checks and eight pace checks on Apple Silicon. A clean local profile measured 4.97 km/h walking, 8.96 jogging and 23.87 sprinting. The archive inspection verified both CPU slices. Intel execution is untested.

The release executable accepts the normal client tests but disables scene overrides. Godot 4.8 loaded the extracted resource pack and matching extension to exercise the settlement, vegetation, geography, atlas, water, shoal and waterline test scenes headlessly. All reported zero assertion failures. The editor reported an ObjectDB snapshot folder error during import and export. Forced shutdown also reported live WAV references. The client tests and a menu visit using normal shutdown finished without that warning.
