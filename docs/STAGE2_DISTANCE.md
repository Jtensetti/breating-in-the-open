# Long journeys in Veyr

The straight Old Kettle approach in these earlier measurements has since given way to the [foundry road and the ridge](STAGE2_ROADS.md). The route, travel speeds and population changed together. Use the newer figures for travel planning.

Tested on macOS arm64 on 28 December 2026. See [W-11](WORLD.md), [T-01–05](TEKNIK.md) and [goal P](GOAL.md).

## Travelling the coast

From Old Kettle, take the trail to The Bellfoundry. At the gate, turn along the mountainside towards the lighthouse. Follow the lights across the strait into Greasewater. Two paths leave the market for Whetstone and The Ash Tables. The lower quay reaches into a saltwater inlet. To continue, follow the coast to Kilnsea or Ladles, or catch the updraft between the two lights north of the square.

[The twelve districts](../karna/src/varld/ytter.rs) follow W-09. Four stone causeways cross the old shoreline. The coastal road bends through passes and along low embankments, past camps and watchtowers. Each port has its own paths to two named workplaces. The town centres contain 77 buildings, five to ten per port. [Harbour architecture](../klient/src/modeller/hamnhus.rs) draws on upturned hulls, taut sailcloth and glazed kiln lids. The client instances meshes at two levels of detail and dyes the fabric in local colours. Buildings have closed walls and no playable interiors yet.

### Extent and limits

This historical survey covers the 8 × 8 km home chart within the [current 800 × 800 km world](STAGE2_GEOGRAPHY.md). Land fades into the ocean at a radius of 3,800 m. Sampling the surface once per 16 × 16 m square gives about 30.13 km² of land above sea level when viewed from above. Roughly 6.33 km² lies inside the old 1,450 m radius and 23.80 km² outside. This estimate includes mountains, skerries and hard-to-reach terrain. It excludes the sea, sky islands and The Underfold.

* [World generation](../karna/src/varld.rs) preserves surface heights out to 1,360 m, then blends the old coastline into the new terrain. A 65 × 65 height field from Kust, using seed 5729 and generator version 1, shapes the major landforms. Roads, outposts and local relief use world coordinates. The Underfold mirrors the outer coast too.
* [Terrain workers](../klient/src/terrang.rs) build 128 m tiles around the player. The client can now load tiles beyond the former range of −13 to 12. Physics still uses 32 m chunks and a 2 m grid. The map, renderer and collision system share a height function. The client simplifies distant geometry.
* [The server](../server/src/nod.rs) wakes residents in their actual 64 m cells. It tracks ownership separately in a 48 × 48 grid. Beyond 768 m along either axis, four cells share one slot on that axis. Beyond 3,840 m, the owner of the last slot covers the open sea. A busy port therefore offers less precise load balancing than the centre.
* Sighs and felled trees retain their old IDs. New fixed coastal objects have their own range starting at `0xe2000000`. New clan bases must leave routes, squares and workplaces clear.

Before the quest journal, the floor of The Underfold rose near the old map boundary. When loading a character saved before that change beyond 1,360 m in The Underfold, the server adjusts their height if the new ground would leave them buried or more than three metres above it. The horizontal position and inventory stay intact. Saves with journals retain their full position, including jumps and falls.

### Reproducing the tests

```sh
cargo test --locked -p karna varld::ytter::prov -- --nocapture
cargo test --locked -p klient -p server yttre -- --nocapture
```

| Game code test | Result on Mac |
|---|---|
| Old Kettle to Greasewater via The Bellfoundry | 2,718.4 m via the ridge road, previously 2,705 m |
| Four dungeon gates across the strait to their ports and back | 4 × 4,700 m |
| Circuit of all twelve ports with return trips along all 24 branches | 44,335 m without repositioning between legs |
| Market square to quay end and back | 12 × 144 m, with at least 1.5 m of water 34 m beyond each quay |
| Client | Shared tile edge checked against physics, charted straits and squares, map scales, normals and triangle budgets for 24 building meshes |
| Server | Simulated older character records in memory. Login and simulation find the same owner for saved positions and new towns. Legacy saves near the former edge of The Underfold load at ground level. |

The on-foot tests run `kropp::steg` at the default 9 km/h jog with the game's fixed time step and steering towards waypoints. Distances measure planned routes in the map plane, including return journeys where indicated. Each step must keep ground contact and avoid lava. No jumps or flight are allowed. The tests prune the physics cache regularly. They do not model other players blocking the path or measure network traffic, frame rate or visual quality.

## Separate long-distance experiments

[Adress](../karna/src/adress.rs) represents positions as signed region indices and exact local millimetres. Each region spans 1,024 m. The code subtracts positions before converting the difference to floating point. Rooms and altitude layers are independent. [Kust](../karna/src/kust.rs) uses integer arithmetic to generate the same relief regardless of arrival order. The test uses seed 5729 and generator version 1. The generator rejects unknown versions and reserves a crossing along each shared edge. Reference heights in The High Drift and The Underfold belong to the same landscape as the surface.

[Horisont](../karna/src/horisont.rs) keeps nine map sheets. Each holds 33 × 33 samples spaced 32 m apart. Moving across one side reuses six sheets and builds three. A diagonal move reuses four. If the next region exceeds the address range, the original sheets remain intact. This synchronous calculation runs in the experiment. The game still uses its own rendering loop.

```sh
cargo test --locked --release -p karna
cargo build --locked --release --example langresa
mkdir -p build
target/release/examples/langresa >build/ut.bin
target/release/examples/langresa baklanges >build/hem.bin
cmp build/ut.bin build/hem.bin
```

[The experiment](../karna/examples/langresa.rs) moves a map window 127 steps from its starting point in eight directions across all three layers. It repeats from a starting point one billion regions away along each axis of travel. The longest continuous diagonal map traversal is 183.9 km. The remote starting point exercises address arithmetic. No player travelled that distance.

| Measurement | Outbound | Return |
|---|---:|---:|
| Map sheets generated | 24,816 | 24,816 |
| Edge pairs checked, 33 height samples per pair | 12,288 | 12,288 |
| Peak active sheets | 9 | 9 |
| Height data, bytes | 39,204 | 39,204 |
| Peak resident memory of the test process, bytes | 1,851,392 | 1,851,392 |
| Elapsed time in seconds | 6.243 | 6.211 |

Two fresh processes produced 294,912 identical bytes covering crossings, heights, surface slopes and sea levels. Other tests ran on the development machine during timing. Memory readings came from `wait4` on macOS and exclude Godot, the game server, save files and graphics.

## Remaining work

1. Extend the routes into more regions using stable addresses. Test the whole journey with players on different nodes. The game protocol still uses local floating-point positions and the outer coast marks the end of generated land.
2. Shift the origin for the camera, physics, sound and network interpolation together. Replace the fixed ownership grid with sparse records. Check for frame stalls and collision errors during region changes, including falls.
3. Persist versions, changes, bridges and cargo at stable addresses. Test a copy of an older world and measure the cost of visiting a thousand regions.
4. Give travellers more routes, local work, visible traces and reasons to return. Three groups should be able to travel at the same time, compare routes and recognise each other's changes. Goal P remains open.
