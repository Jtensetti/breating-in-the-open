# Forests, wind and the roots below · Stage 2.5

31 December 2026 · [Production order](ETAPPER.md) · [Water and ice](STAGE2_WATER.md) · [Controls](HJALP.md)

## Take the timber road

In the title survey press **F8**, **Tab**, then **V**. Switch layers with **1**, **2** and **3**. Press **G** to look from eye level. **R** follows a watercourse. **V** at a sounding takes the canopy away while keeping the water in view. **Home** clears both overlays. The survey is a camera. Enter play for physical contact.

| Stop | What to look for |
|---|---|
| Larkwood | A gap in the crowns at the first fork. Follow the old skid road, look across to the sorting shelf, then turn back to the outcrop. Fallen logs lie on supported ground. |
| Sky Larch | Fir stands shelter behind the ridge. The stream, landing and lower way break up the tree line. |
| Larkwood’s Roots | Water and peat feed tall caps in the chamber. The old hauling route stays open. |
| The Last Orchard | Stumps and broken stems still trace planted rows. Brambles catch along the old rows. Birch has moved into the gaps. Look for the remains of the shelter belts on Apple Pip above. |
| Wispwater Fen | Alder gives way to sedges and cotton grass at soft banks. Look for lily pads and lotus in slack water. Compare the braking distance on soaked litter with the firm road. |
| Copper Basin and the Ember Bowl | Look for a palm or reed on a sheltered fresh bank. Follow the agaves out onto sand, or follow sulphur blooms across the sheltered ash to the bare rock at a fissure. |

## A cut in the woods

In normal play, face a birch within reach and left-click for each strike. Two light blows and a heavy finish give the cutter two wood. A pause of two world seconds breaks the sequence. A neighbour can step through the gap. If a trunk carried shelf fungi they go with it. A low stump is a record of the cut and has no collision. Collect a fallen log from either end. Harvest the tall caps below ground in the same way.

| Material | World minutes until it can return |
|---|---|
| Giant mushroom stem | 3 |
| Alder or birch | 4 |
| Pine, fir or palm | 5 |
| Snag or fallen log | 6 |
| Oak | 7 |

The [host](../server/src/sim/coppice.rs) waits if a walker, rider, creature or active fire obstructs the return. The resource comes back at full size. The timer follows the world clock, so time spent outside a paused private world does not count.

- The [address](../karna/src/varld/ecology/coppice.rs) stores position including height. A cut in the valley leaves the island and caves alone.
- Only active cuts have entries in the [world book](../server/src/hjarta/coppice.rs). [Workers](../server/src/nod/coppice.rs) replay unexpired cuts on reconnect and relay changes near each player. Upgrade clients, workers and host together for protocol 10.
- The [renderer](../klient/src/groves.rs) rebuilds the affected timber batches. It reuses the rest of the tile. The same cut persists through travel, changes of detail and loading a save.

## How it grows

- [The Reach](../karna/src/varld/ecology/reach.rs) uses connected fields for the composition and extent of stands, with the same classification for the ground tint. Broadleaf, mixed and needle woods open into glades. The water and soil surveys control bogs, skerries, snow, ash and riparian growth. The bed under a plant is the collision triangle. A log needs two supported ends. Ferns and heath gather in uneven clumps, especially around dead timber.
- [The High Drift](../karna/src/varld/ecology/drift.rs) keeps a seed pattern in the wind frame of each island. Of 1,468 outer islands, 1,286 carry woody growth. The island sweep counted 307,201 placements including 65,334 live trees. These are counts across generated islands, not the number resident on a client.
- [The Underfold](../karna/src/varld/ecology/roots.rs) favours damp silt, minerals and fissures. Low luminous growth leaves both exits of the water pockets accessible. Fallen timber near a shaft comes from the work above.
- The [shared placement rules](../karna/src/varld/ecology.rs) keep one owner per root on 32 m cells. The host resolves collisions near moving bodies. There are 34 [plant and ground cover forms](../klient/src/modeller/ecology.rs). Coarse tree silhouettes follow the visible surface. The original home chart keeps its object IDs and harvesting rules.
- The [new understory](../karna/src/varld/ecology/mosaic.rs) uses stable patches across streaming boundaries. Fourteen forms grow on land, on inland water, on island shelves and in caves. The fifteenth, bracket fungi, follows the host trunk. The fine layer is visual and loads only at near range. It adds no collision or harvest checks.
- Bluebells share canopy gaps with bracken. Heather breaks up exposed ridges. Iceflowers trace colder slopes. Underground, bright ferns follow damp ground while crystal fans mark mineral beds. Pads need shallow, slow water at the centre and around their edges.
- [Wind](../spel/skuggor/figur.gdshader) bends the crowns above their rigid bases. Soft plants part around the player. A bloom moves with its stem. Pads, bracket fungi and mineral growth stay fixed.
- A wet leaf bed reduces grip by up to 23 percent. Ferns and reeds reduce pace by up to 9 percent on foot and 4.5 percent mounted. The strongest patch wins. Packed tracks, ice and raised decks take precedence.

## Fields and figs

Around the towns of the wet west, [tillage](../karna/src/varld/ecology/tillage.rs) lays out blocks of 96 by 63 metres in strips of rye, beans, roots and fallow. A block is ploughed or left wild as a whole. Its hedges hold the only trees. The client draws crops with the grass buffer, in rows 1.25 metres apart.

South of them, wet western air meets ash soil. Figs with buttressed feet and air roots stand over palms and bracken. Felled figs give timber and return after seven minutes.

## What to check after changes

The initial crown envelope crossed 25 of 160 rays around the twenty passes. Low growth now takes the place of tall crowns along those views. All 160 rays passed on the next sweep. The [sight test](../karna/src/varld/expanse/prospect/tests.rs) checks the two approaches, both shelves, the hollow and the landmark on the way home. The existing relief test still checks the hidden foot of the hill.

Six eye-level geometry previews of the skid trail at Larkwood showed long stretches of bare verge. The second pass grouped ground cover around nurse logs and damp patches. In the same 352 m square, fern clumps rose from 195 to 1,614 while all 519 live trees stayed in place. These previews used the streamed terrain and models with approximate lighting. Final grass, wind, shadows and the transition between detail levels still need a rendered playthrough.

Run `cargo test --frozen --workspace`, then `cargo test --frozen -p karna --lib -- --ignored every_outer_island_on_foot continental_waterlines`. The [streaming tests](../klient/src/terrang/growth_tests.rs) compare independent host and worker queries across the tile seam and all three layers. In Godot, run `res://prov/groves.tscn` with the matching client library. It checks the masks, keys and populated meshes in the camera frustum. It cannot assess how a forest reads in motion or under final lighting.

## Checks for the second pass

The [patch tests](../karna/src/varld/ecology/mosaic.rs) sample the twenty outer sights and their waterways. They compare 24 whole plots with 96 smaller plots visited in reverse order. The [live session test](../server/tests/wayside/expanse.rs) starts two players beside the same Larkwood birch. It checks both views, both inventories and the ledger after restarting the world. The [reconnect test](../server/src/nod/coppice.rs) drops the link and verifies two frames carrying 513 active cuts and no expired ones.

Twelve CPU geometry views across nine localities checked the placement of pads, shelf fungi, flower patches and cave beds. Reducing small plant geometry took the densest cave sample from 586,782 triangles to 313,786. These counts describe the sample, not the frame rate of the game. Wind, bending near the rider and changes at the edge of the near range still need a graphics-on ride.

## Verification on 31 December 2026

- The workspace suite passed 644 tests. Of 26 opt-in tests, two were run separately. All 1,468 outer island routes passed both on foot and mounted. The waterline sweep passed all 8,245,854 bed contacts.
- The headless renderer returns a default transform and colour from individual instance getters. The [survey](../spel/prov/groves.gd) now reads positions and wind flags directly from the packed buffer. Repeated runs found vegetation in all three views. The survey stops at the first occupied frame, so counts vary with streaming order.
- Headless Godot passed the terrain, atlas, water, shoal and vegetation surveys. The universal Mac archive passed 1,225 client, 9 tool and 8 pace checks. This build uses a local signature. The graphics session did not deliver a frame, so the rendered ride remains open.

## Regression pass on 30 December 2026

- The final headless survey found occupied mesh batches in the view at Larkwood, Sky Larch and the cave below. It preserved the camera when showing or hiding vegetation and restored the original masks on exit.
- The same client passed the 137 water survey stops, 467 waterline checks, 131 river shoal checks and 12,382 atlas checks.
- With vegetation active, the island controller completed 1,468 low routes out and back on foot and again on Copperjaw. The 8,245,854 bed contacts along the continental channels passed again.
