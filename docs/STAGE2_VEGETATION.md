# Forests, wind and the roots below · Stage 2.5

30 December 2026 · [Production order](ETAPPER.md) · [Water and ice](STAGE2_WATER.md) · [Controls](HJALP.md)

## Take the timber road

In the title survey press **F8**, **Tab**, then **V**. Switch layers with **1**, **2** and **3**. Press **G** to look from eye level. **R** follows a watercourse. **V** at a sounding takes the canopy away while keeping the water in view. **Home** clears both overlays. The survey is a camera. Enter play for physical contact.

| Stop | What to look for |
|---|---|
| Larkwood | A gap in the crowns at the first fork. Follow the old skid road, look across to the sorting shelf, then turn back to the outcrop. Fallen logs lie on supported ground. |
| Sky Larch | Fir stands shelter behind the ridge. The stream, landing and lower way break up the tree line. |
| Larkwood’s Roots | Water and peat feed tall caps in the chamber. The old hauling route stays open. |
| The Last Orchard | Stumps and broken stems still trace planted rows. Birch has moved into the gaps. Look for the remains of the shelter belts on Apple Pip above. |
| Wispwater Fen | Alder gives way to rushes at soft banks. Compare the braking distance on soaked litter with the firm road. |
| Copper Basin and the Ember Bowl | Look for a palm or reed on a sheltered fresh bank. Follow the thistles and charred stems towards the ash, then the bare rock at a fissure. |

## How it grows

- [The Reach](../karna/src/varld/ecology/reach.rs) uses connected fields for the composition and extent of stands, with the same classification for the ground tint. Broadleaf, mixed and needle woods open into glades. The water and soil surveys control bogs, skerries, snow, ash and riparian growth. The bed under a plant is the collision triangle. A log needs two supported ends. Ferns and heath gather in uneven clumps, especially around dead timber.
- [The High Drift](../karna/src/varld/ecology/drift.rs) keeps a seed pattern in the wind frame of each island. Of 1,468 outer islands, 1,286 carry woody growth. The island sweep counted 307,201 placements including 65,334 live trees. These are counts across generated islands, not the number resident on a client.
- [The Underfold](../karna/src/varld/ecology/roots.rs) favours damp silt, minerals and fissures. Low luminous growth leaves both exits of the water pockets accessible. Fallen timber near a shaft comes from the work above.
- The [shared placement rules](../karna/src/varld/ecology.rs) keep one owner per root on 32 m cells. The host resolves collisions near moving bodies. The client batches 19 [plant forms](../klient/src/modeller/ecology.rs) at three distances and grounds coarse silhouettes on the visible surface. The original home chart keeps its object IDs. Outer vegetation is static. Cutting and persistent regrowth of these new plants are outside this pass.
- A wet leaf bed reduces grip by up to 23 percent. Ferns and reeds reduce pace by up to 9 percent on foot and 4.5 percent mounted. The strongest patch wins. Packed tracks, ice and raised decks take precedence.

## What to check after changes

The initial crown envelope crossed 25 of 160 rays around the twenty passes. Low growth now takes the place of tall crowns along those views. All 160 rays passed on the next sweep. The [sight test](../karna/src/varld/expanse/prospect/tests.rs) checks the two approaches, both shelves, the hollow and the landmark on the way home. The existing relief test still checks the hidden foot of the hill.

Six eye-level geometry previews of the skid trail at Larkwood showed long stretches of bare verge. The second pass grouped ground cover around nurse logs and damp patches. In the same 352 m square, fern clumps rose from 195 to 1,614 while all 519 live trees stayed in place. These previews used the streamed terrain and models with approximate lighting. Final grass, wind, shadows and the transition between detail levels still need a rendered playthrough.

Run `cargo test --frozen --workspace`, then `cargo test --frozen -p karna --lib -- --ignored every_outer_island_on_foot continental_waterlines`. The [streaming tests](../klient/src/terrang/growth_tests.rs) compare independent host and worker queries across the tile seam and all three layers. In Godot, run `res://prov/groves.tscn` with the matching client library. It checks the masks, keys and populated meshes in the camera frustum. It cannot assess how a forest reads in motion or under final lighting.

## Regression pass on 30 December 2026

- The final headless survey found occupied mesh batches in the view at Larkwood, Sky Larch and the cave below. It preserved the camera when showing or hiding vegetation and restored the original masks on exit.
- The same client passed the 137 water survey stops, 467 waterline checks, 131 river shoal checks and 12,382 atlas checks.
- With vegetation active, the island controller completed 1,468 low routes out and back on foot and again on Copperjaw. The 8,245,854 bed contacts along the continental channels passed again.
