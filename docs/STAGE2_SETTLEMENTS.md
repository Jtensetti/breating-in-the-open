# Veyr · Streets and thresholds

31 December 2026 · Stages 2.6 and 2.7 · Protocol 11

## An hour in the ports

Start at the title screen with **F8** and **B**. Use **G** to stand at the first entrance. Walk with **WASD** and look with the mouse. **Shift** speeds up the walk. **Up** and **Down** move between examples of each trade and building height. **Space** sets the camera inside and then cycles through the floors. Walk the stairs to see the route between them. Press **G** again to fly.

| Place | Structures | What to follow |
|---|---:|---|
| Candlewick Reach | 184 | Follow the inside runner around the sled turn, past the winter stores, back to the keep. Look from the forge through the window at the opposing frontage. |
| Pelican's Table | 219 | Start on the palace balcony and find the high point of the processional street. Follow the long point of the compass rose through the seed market. Compare the shop counter with the room above. |
| Ovenbird Harbour | 226 | Walk from the cooling channels between the animal yards and furnaces to the old drying racks. The high return flight needs clear air beyond the roost. |
| The Split Quay | 253 | Find the twenty-metre spar measure, then trace the two straight haul roads. Look for the crossings kept clear of new foundations. |

**Left** and **Right** change settlements. **1**, **2** and **3** open the Reach, High Drift and Underfold lists. **V** hides vegetation, **H** hides the caption, **B** returns to the terrain survey and **Esc** returns to the title. This survey never signs in or moves a saved character. For collision, riding, gliding or a saved visit, enter the world in normal play.

Try a shorter visit at Larkwood. Walk from the barn to the nursery. At The Last Orchard look for the empty section of the old wheel, then follow the abandoned rows. In the Underfold, the last eight stops lie between the surveyed chambers. A traveller at The Wick Test has a forge, tents and a monument. Splice Yard stores its stock under cover.

## 2.6 · Plans

The survey covers 20 surface locations, 20 island sites and 24 underground stops. The [street plans](../karna/src/varld/towns/places/districts.rs) specify street bends, widths, local trades, open turning space and the order in which work gets frontage. The [surveyor](../karna/src/varld/towns/places/survey.rs) fits the plots to the terrain. Eight small field plots use working rows, stumps, trellises and grafts at two farming settlements. Existing roads, wet ground, galleries and landing approaches constrain the siting.

| Use | Count | Use | Count |
|---|---:|---|---:|
| House | 727 | Shop | 170 |
| Barn | 78 | Forge | 24 |
| Inn | 28 | Stable | 19 |
| Hall | 10 | Tower | 25 |
| Castle | 5 | Palace | 2 |
| Ruin | 41 | Monument | 24 |
| Tent | 139 | Dungeon entrance and chambers | 9 |

The 1,301 plots have 26.07 km of lane segments, including frontage approaches. The four ports account for 882 structures. The other 419 include villages, farms, isolated roofs, camps and ruined sites. They share architectural components. The same house does not get a fresh random layout on each visit.

The [survey book](../karna/src/varld/towns/places/survey.txt) fixes the accepted positions for all clients and hosts. After editing a plan, run `cargo test -p karna --lib write_town_survey -- --ignored --nocapture` and inspect the resulting diff before rebuilding. Retain the tests for the original terrain and journeys. A changed position or use needs a review of its seed before attaching a permanent occupant.

## 2.7 · Buildings

[Plans in metres](../karna/src/varld/towns/architecture.rs) describe each wall, opening, floor and flight in a frame facing the street. Normal floors are 3.4 m apart. Eight regional palettes and building traditions influence pitch, overhangs, roof forms, beams and signs. A palace has a porch with an upper doorway. A stable needs room for a mounted turn. A forge needs space around its anvil and hood. A counter divides the stock from the shop floor. The dungeon chambers have a vestibule and branching approaches.

The client and host use the same positions and solid parts. A pitched roof uses stepped collision under its sloping mesh. The [street renderer](../klient/src/streets.rs) assigns each mesh to one 32 m block inside a streaming tile. Overlapping blocks can find the same wall for physics. Near the player, openings, stairs, furnishings and street surfaces are present. The two coarser views retain less detail. Floors and landings that are already clear survive reload. A save inside new masonry receives a clear floor or a way back to the street.

Doors stand open. The new shop stock, working tools and furnishings have no transaction, crafting or seat controls. These rooms provide space for the population and daily work in 2.8 and 2.9. The nine dungeon sites establish scale and routes. Encounters and full instances remain in stage 3.

## Checks

- Run `cargo test --frozen --workspace --no-fail-fast` for standard geometry, terrain, material, save, client, server and multiplayer regressions.
- Run `cargo test --frozen -p karna --lib -- --ignored walk_every_surveyed_threshold approach_every_fixture every_outer_island_on_foot --nocapture`. The controller visits 1,277 entrances, goes up to the highest floor and returns, including both palace balconies. The 24 monuments have no interior. A Bellowram visits all 19 stables, nine with a second exit. The separate reachability test checks 7,061 fixtures on a 1/6 m grid. It measures room to approach within 0.60 m.
- The cut list records 14,617 window openings, 1,864 doorways including inner partitions and 467 stair flights. The client checks rays against the drawn triangles. The road test covers 4.1 km mounted on the four main streets and eight underground stops.
- Open `res://prov/towns.tscn` in Godot to exercise the index, streamed mesh bounds at street height on each layer, changing floors and restoring the previous camera. Repeat with `groves.tscn` and `relief.tscn` for earlier survey controls.
- The first regression pass found a cottage on the Wispwater peat pocket and a forge in the departure path at Ovenbird Roost. Foundations now avoid the peat there and the return flight has a 15 m clear strip. Both historical tests passed again without changing their thresholds.

These are automated checks. A rendered walk with a person is still needed to judge wayfinding, room lighting, visibility at each detail transition and frame pacing in a crowded port.

## Mac test build · 31 December 2026

`Veyr-2.7-Settlements-macOS.zip` contains the universal Godot 4.8 runtime, a fresh resource pack, the rebuilt client extension and server. The local signature covers both architectures. The ZIP has SHA-256 `63241ebf75d8cae6d12ea117a57f160185b84dbe6d7edd1cf0c16057e16a13e3`.

The workspace passed 656 regular tests. Four of the 29 opt-in tests ran separately, including the 1,468 island approaches and 8,245,854 bed contacts. The extracted app passed 1,225 client checks and eight pace checks on Apple Silicon. A clean local profile measured 4.97 km/h walking, 8.96 jogging and 23.87 sprinting. The archive inspection verified both CPU slices. Intel execution is untested.

The release executable accepts the normal client tests but disables scene overrides. Godot 4.8 loaded the extracted resource pack and matching extension to exercise the settlement, vegetation, geography, atlas, water, shoal and waterline test scenes headlessly. All reported zero assertion failures. The editor reported an ObjectDB snapshot folder error during import and export. Forced shutdown also reported live WAV references. The client tests and a menu visit using normal shutdown finished without that warning.
