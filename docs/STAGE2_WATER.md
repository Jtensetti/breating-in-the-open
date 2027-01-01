# From the spring to the sea · Stage 2.4

30 December 2026 · [Production order](ETAPPER.md) · [Ground audit](STAGE2_GROUND.md) · [Island crossings](STAGE2_ISLES.md)

## Follow the water

From the title screen press **F8**, **Tab**, then **R**. Each press of **R** visits the next point on a course. Fly along it with **WASD** and the mouse. **C** switches the terrain colours. **Home** returns to the landing. Use **Left** and **Right** to change places and **1**, **2**, **3** to switch between ground, sky and the Underfold. **Esc** returns to the title. This survey uses the streamed world without loading or moving a traveller.

| Place | What to look for |
|---|---|
| Candlewick Reach | Follow Wickwater from the ridged blue ice to its estuary. On the island above, the lee collects a smaller pool. |
| Ovenbird Harbour | The Scald rises beside a mineral seam. Cycle past the estuary to see the separate lava channel. Look below for the flooded hearth of the Cold Kiln. |
| Copper Basin | Follow the spring into the Dye Pan. Fresh water collects in a closed hollow beside the salt country. |
| The Ember Bowl | The old axle road passes above Axlewater. Below the bowl, molten rock follows the Clinker Ring. |
| Larkwood and Wispwater Fen | The Log Pool and Wispwater spread into peat. Try turning on the soft bank, then compare the gravel near the faster water. |

In play at **Kite’s End**, start between the stepping stones near (120, 307). The current divides at the spring. Each arm leaves the island at 1.15 m/s. Follow one down with the wing. Each curtain reaches a separate pool, deep enough to swim. Step out on the sloping apron. Wind moves the spray across the impact pocket.

On the surface, follow the Pip from the Hollow Pear to Windfall Cove. Wade out from the towpath below the bridge, release the controls and watch the bank. Step farther in to feel the current strengthen. Freeze the path of a floating chip with the ice scoop. When the ice melts, the chip can leave the edge again. On Sawtooth Quarry, compare the neck under the bridge with the broad pools at each end.

## How the water fits the terrain

| Layer | Survey of the outer world |
|---|---|
| Reach | 4,920 water sources feed 7,666 sections, including continuations after confluences. The water runs for approximately 16,723 km. There are 816 drops and five separate lava channels. |
| High Drift | 1,032 perched streams and pools across 1,468 islands. 369 islands have glacial tongues. The other 436 islands without surface water drain through their keels. |
| Underfold | 273 courses. Seepage, brine and meltwater supply 185. Another 64 are geothermal and 24 carry lava. Sixteen courses follow the rock and working history of named chambers. |

The first twenty surface courses have surveyed bearings beside the landings, passes and work sites. Elsewhere the original relief sets the divides. Exposure, altitude and accumulated runoff determine which hollows feed streams. A branch can only enter another at the same position and level. The next descent must be lower. A hollow can retain a lake or fen. Coastal runs must open into salt water. The 305 sea, 2,865 lake and 1,471 fen counts describe terminal sections. Two courses can enter a shared basin.

The [drainage network](../karna/src/varld/expanse/reach/waters/drainage.rs) is independent of tile order. The upper course, the lower bed and the ice shelf use the same [profile](../karna/src/varld/expanse/reach/waters.rs). The Underfold keeps the previous rock datum, so a stream cut on the surface cannot move the mine beneath it. The eight home rivers, the 39 earlier island springs and the split brook on Kite’s End are separate from the outer totals.

## What changes during play

- Water slows at the banks. Depth increases the pull up to the transition to swimming at 1.1 m. A deck or a sheet of ice supports the traveller above it. Offshore currents weaken near the beach.
- Glacial tongues have low grip. An ember on snow leaves a wet patch for 12 seconds. Water can be collected there or frozen again. A hot spring thaws an immersed traveller or creature. Ice on the hot water lasts three seconds.
- Cold seals exposed lava for nine seconds. Water raises steam, followed by three seconds of crust. Cooled rock protects a crossing and cannot supply embers. A high jump or a raised walkway also clears the heat.
- The [host](../server/src/sim/nature.rs) owns these temporary changes. Recovery after a save uses the local waterline. The renderer follows the same current and keeps the layers separate. Local spray, steam and sparks follow the motion setting. The effects mixer positions running water, falls, springs and lava in space.

- Fresh water rises after rain. The [swell](../karna/src/kropp/ground.rs) adds up the last five minutes of rain over the place, plus an afternoon of snowmelt where the climate is cold, and never passes 0.35 m. Underground water follows ten minutes later. The sea does not move. Ground below the swollen level counts as water for feet, fire and frost, and the client lifts the surface by the same amount.
- The year has thirty days with a wet and a dry half. More showers reach the ground in the wet half and grass yellows in the dry one.

The beds, glacier outlines and lava corridors stay fixed. The game does not simulate seasonal glacier growth, changing reservoir volumes or lava spreading into new terrain.

## Verification

The regular Rust suites passed 608 tests across core, client, server and integration targets. A parallel launch hit a busy port. The server suite passed serially, including the four Kite’s End scenarios and sixteen active save, restart and multiplayer cases. The following commands reproduce the split suite and two additional long routes.

```sh
cargo test --frozen --workspace --exclude server
RUST_TEST_THREADS=1 cargo test --frozen -p server
cargo test --frozen -p karna --lib continental_waterlines -- --ignored --nocapture
cargo test --frozen -p karna --lib every_outer_island_on_foot -- --ignored --nocapture
```

- The [continental test](../karna/src/varld/expanse/reach/waters/tests.rs) sampled 8,245,854 bed contacts. The interval along each section’s axis is at most 2 m, or 0.5 m at the twenty named courses and five neighbouring fissures. It found no dry centreline, uphill step beyond 1 mm, reversed current or water and lava overlap. A separate test checks each connection and 70 m beyond each sea outlet.
- The [shoreline test](../karna/tests/shoreline.rs) checked 118,510 contacts. All 1,468 low island routes worked both ways on foot and on Copperjaw. The 15 previously known exceptions on direct climbs remain.
- Godot 4.8 headless checks passed for the [water survey](../spel/prov/soundings.gd) with 65 ground, 40 sky and 32 underground stops. The survey checked a streamed mesh on each layer. Waterline passed 467 checks, river shoal 131 and atlas 12,382. The relief survey passed on all layers.
- The universal Mac archive passed signature and structure checks. Its headless client passed 1,225 interface, eight pace and nine tool checks. The mixer test confirmed distance attenuation, left and right positioning, mute and expiry. Human listening and rendered inspection of foam, ice, mist and glow remain open.

## Cross-section audit · 30 December 2026

The original descent test followed each centreline. A second survey across the banks found three defects that a centreline pass could miss.

- Ice ended abruptly on ungraded rock. The worst step was about 42 m over a two-metre interval. A graded shoulder and shared transitions at junctions and fans removed 5,011 steps over 2.4 m across 449,341 tested intervals. The passable-bank check tests grades on the upper stretches. It does not claim that every side of every gorge is climbable.
- At steep falls the mathematical water profile could put a traveller 75 cm away from the visible surface at a bank. Movement, save recovery and contact now use the triangle underfoot. A repeat sweep across 2,336,736 surface points found zero wet/dry disagreements, down from 747. The [bank test](../karna/tests/fall_contact.rs) checks the camera-independent water plane, material and thermal state. The same correction closed 156 liquid contact discrepancies underground. Both exits were usable at all 249 underground water basins.
- Water on the edge of a hot fissure raised steam but the protective crust could disappear too early. The host checks the footprint of the affected cell on the correct layer. The client uses that same rule to draw cooled rock.

The 8,245,854 centreline samples passed again after regrading. These tests cover the physical and geometric rules. They do not measure final lighting, motion or the sound mix.

## Keep open during vegetation work

Protect the two impact pockets, stream beds, dry exits, mouths, cargo paths and ice approaches. Use the existing peat and bank materials to place wetland plants. Preserve the open line between the ice toe and spring, and leave the steam visible where a path approaches a hot seam.
