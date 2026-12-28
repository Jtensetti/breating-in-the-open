# The High Drift in Stage 2

## From Reedwake to The Hem

The first landing north of Kite’s End offers two kinds of lift. While the grates are quiet, stand beside Fen’s cooking pot, jump and keep the wing open. Stay above the coals until you can see across The Hem. Turn east and aim for open grass, away from the hearth. For the climb to Cinder Fold, use the pressure wave through the grate.

A tended fire produces a narrow column of hot air. At the centre of a standard hearth the air rises at 7.6 metres per second. A glider sinks relative to that air. Lift fades towards the rim at 2.6 metres and the top at 18 metres. Smaller fires have shorter columns. Walking over the same ground leaves both feet down. An island fire has no effect on a traveller below it.

## First flight west

From Kite's End, pass the brook and the campfire to reach the grate on the east side of the village. Wait for the updraft. Hold jump to deploy the wing and steer back towards the grate as you gain altitude. At about 420 meters, turn west and glide over the village towards the quarry. Aim for the southern shore, clear of the next updraft. If you approach too high, fold the wing for a steeper descent and give yourself room to open it again before landing.

The quarry has a working forge. The next island to the northwest has a beacon with a brass ring around its lens. From there the route continues past Lark's Bench to the coast. You can also start from any of the twelve coastal harbors. Look for a grate 18 meters north of the center of the square.

## What's in the sky

- The 176 islands have fixed positions. Their outermost centers span 5,376 meters on each axis, including open air.
- Twelve main routes and twelve connecting routes share 184 distinct legs. Players can leave a charted route at any point.
- Cooking fires on 107 islands give steady lift. Sparks, pale ash and curling air rise above the same hearth that supplies embers and heat for cooking. These are tended, permanent fires. A fire you light in grass can spread or be put out.
- Every island has at least one vent. Another 103 grates sit near the southern shores of larger islands. The pressure wave drives the wind. Pilots have to balance altitude, stamina and crosswinds.
- Quarry stone at Spindle Reach. Gather timber and berries at Pearfall. Cinder Fold has Frostglass and Far Loom has copper ore. The northern and southern routes also supply these materials for forges and cooking fires. The 31 Frostglass deposits and 29 ore deposits use the same strike sequence, harvest and regeneration rules as stone.
- Ridges, snow, ash, moss and sand share elevation and material data across rendering, footing and downhill sliding. Buildings have solid walls and climbable roofs. The forge works from outside.

## Implementation notes

[The island registry](../karna/src/varld/skargard.rs) defines routes, landforms, vent positions and stable object IDs. The first 19 islands keep their indices. Existing objects retain their save keys. New structures and deposits have separate ID ranges. The server and chart read the same coordinates.

[Movement](../karna/src/kropp.rs) looks up nearby islands in a spatial grid. [Terrain workers](../klient/src/skargard.rs) prepare an island when the client requests the tile containing its center. The island unloads with its tile. A change in detail level replaces the meshes. Distant islands omit grass. [Beacons, stables, forges and houses](../klient/src/modeller/luftgard.rs) share meshes across instances.

The server now looks up the height of the burning island when fire spreads. Previously, a fixed elevation of 330 meters stopped fire spreading at the western quarry. A regression test reproduces this at 352 meters and checks that the ground below stays clear.

## Verification

```sh
cargo test --locked -p karna --lib skargard
cargo test --locked -p klient --lib skargard
cargo test --locked -p server --bin server eld_vid_stenbrottet
godot --path spel -- hav harvest onward ut=/existing/screenshot/directory
```

The Godot test needs a built client and server and a fresh local profile. Omit `onward` to stop after the first leg. The `harvest` option requires the pilot to break a rock and receive two stones. The test starts from the menu, uses keyboard and mouse events, measures altitude and verifies that the pilot lands on the correct island without taking damage.

On December 28, 2026, the [western route test](stage2/mac-hav-20261228.txt) ran on macOS with a fresh profile, a local server and Godot 4.8 in headless mode. Both landings and the quarry harvest passed all six checks. The original northern route passed all three of its checks. Headless runs provide no screenshots or frame timings.

The movement test simulates **380 flights** at 30 steps per second with the standard wing. It covers every charted leg in both directions and the twelve ascents from the coastal harbors. Each leg starts with full stamina, four seconds into the pressure wave. These results establish the range of individual flights. Continuous journeys along all routes under different weather and equipment conditions still need testing. Separate checks cover clearance at quest givers, building sites and vents, resource IDs, mesh seams, elevation and streaming.

Some outer islands share worksite layouts. They need more local stories, residents, events and distinctive silhouettes. Buildings have no interiors yet. The islands form a finite, authored area. Further work includes longer continuous flights, performance measurements on more machines and a closer visual match to the [Kite's End concept](art/kites-end.webp).
