# The lost casting

28 December 2026 · [Start in Veyr](STAGE2.md) · [Flight and riding controls](HJALP.md) · [Performance and streaming](STREAMING.md)

A cart came out of Old Kettle with a wheel already bound in strips of canvas. It never made the bend. The crew tried to finish the pour beside the road. Look down the bank from the broken mould. At the end of the run lies a bell that could never have been hung.

The player can follow that story backwards from the foundry. A team punched three orange diamonds into a dark plate on the cart, the mould and the bell. One clue is enough to attract attention. Two connect the work sites. The third tells you whose bell was lost. There is no quest state to activate, completion toast or prescribed order.

## Back in Old Kettle

Stand under the west legs of the great kettle and look up towards the three orange diamonds. The village alarm has an empty socket. Nella has hung her pan alongside it.

If the clapper cracks in The Bellfoundry, look for a clay impression bound with blue straps. A little wooden arm now strikes the rim of the pan. An intact delivery takes the pan down, even if somebody else made the delivery. A clear bronze stroke carries down the road. Ask Joss at the yard about the result. The next cycle returns the empty socket.

The [alarm](../spel/skript/sodra.gd) follows the shared clock, with a stroke every 43 seconds after a delivery. Returning to hearing range gives no immediate stroke. Reduced motion holds both arms still and preserves the sound. The [headless survey](../spel/prov/rigging.gd) checks 113 poses per arm against the turned meshes. The two spherical heads came within 0.1 mm of the rims at contact and the little mallet cleared the bowl by 14.9 mm. One pan and one bell request reached the audio system during the boundary test. Check the square from the road with the graphical client and listen from the bakery on the next visit. The gallery below predates the alarm.

## Look over the ridge or go round

The old direct approach gave the gate away long before the player reached it. The [cart road](../karna/src/varld/foundry.rs) now leaves room for a different choice.

- **Beyond the village**, the high point of the foundry gives a bearing towards the coast. Its spire belongs to the building. A separate hanging bell marks the entrance.
- **Above the bend**, an eroded ridge conceals the door. The abandoned haul line crosses the top on foot, over 25 m from the cart road. The view down to the workyard and a Sigh on the taller spur reward leaving the road.
- **Along the verge**, smaller heaps interrupt the outline of the grass. The cart, the mould and the cracked bell have [individual meshes](../klient/src/modeller/spill.rs), dry foundations and solid bodies. A dark strip of cooled metal descends from the mould to the bell and interrupts the fuel bed. A living fire can still lift a wing.
- **Back at the road**, the workshop comes back into view. Its open arch lets the camera follow the player past the entrance. The player can enter, leave for Greasewater or return with a different view of the same evidence.

The shared route controls surface material, slopes, obstacle clearance, travel and the placement of work parties. The one historic road link still owns the same supply slots. Breaking it into turns must not renumber sources in another district. A new Sigh is appended after the older discoveries.

## Seeing a landmark

The [geometry survey](../klient/src/sightlines.rs) places a standing eye 1.6 m above the actual ground. It transforms the built gate triangles using their placed scale and orientation, removes back faces, takes 8,192 deterministic area-weighted samples per station and tests the gate against itself. From the remaining points it counts those visible over the native 2 m terrain triangles. Testing every grid and diagonal crossing avoids stepping through a thin ridge. Eight hidden box corners would be insufficient to reject a central opening.

| Distance from Old Kettle | Upper portion of the gate | Foot of the gate | Whole gate by exposed surface |
|---|---:|---:|---:|
| 70 m | 100% | 0% | 40.2% |
| 130 m | 0% | 0% | 0% |
| 170 m | 100% | 34.8% | 68.8% |

These figures concern the doorway mesh. The tall workshop behind it can remain visible. Distances follow the road from the village centre. The camera test starts at the traveller’s doorstep and can arrive a few metres to one side. Surface area differs from a percentage of screen pixels. Camera direction, visual LOD, other architecture, tree cover, weather and living actors can all change what is actually legible.

The [cross-country test](../karna/tests/foundry.rs) walks the old line with quantised inputs, checks the view from the crest, samples the ground around all three objects and follows the height of the spill. Travel can expose the same clue from different directions. Turning the camera to inspect it proves that it can be seen from there. It cannot tell us whether someone noticed it spontaneously.

## From the actual Mac camera

The pictures below come from the running game at 1280 × 720, with the regular follow camera and HUD. The traveller started at Old Kettle with an empty journal. The [camera route](../spel/prov/coast.gd) saves one picture on arrival and another after a deliberate look. Times and positions vary slightly between runs. Open an image to inspect the marks at native resolution.

| Looking towards the workshop at 70 m | Looking towards it again at 130 m |
|---|---|
| ![The distant foundry breaks the skyline left of the spur](stage2/foundry_070.png) | ![The ridge masks the entrance behind a passing worker](stage2/foundry_130.png) |

| On the road at 104 m | Going round at 170 m |
|---|---|
| ![A tipped cart on the left verge, its maker’s plate facing the road](stage2/road_104.png) | ![A roadside fire and grazing animals appear before the workshop](stage2/road_170.png) |

At 208 m the choice is easy to miss. Straight ahead, two columns of smoke draw the eye towards the gate. The dark line in the bank on the right leads back to the casting bed. Looking across it from the road showed that grass had grown through the mould.

![Straight ahead at 208 m with the casting bed on the right](stage2/road_208.png)

| First inspection at 208 m · archive 27 | Revised inspection at 208 m · archive 28 |
|---|---|
| ![Flowers cross the maker’s plate](stage2/mould-before.png) | ![A worn track reaches the split mould. Short stubble leaves the plate in the clear](stage2/foundry_208.png) |

The crew’s foot traffic now flattens the grass between the road and each work site. The three plates are larger. The meadow still carries fire, while the cooled spill interrupts it. A [terrain test](../klient/src/terrang.rs) builds three near tiles and checks the stubble, the edge of the slag and the surrounding meadow. The marks still reward a close inspection.

| Straight ahead at 256 m | Turning towards the end of the spill |
|---|---|
| ![A Copperjaw crosses the road with the workshop ahead](stage2/road_256.png) | ![A matching plate on the rejected bell, just behind the Copperjaw](stage2/foundry_256.png) |

A grazing Copperjaw briefly competes with the bell for attention. The animal is free to move. The [approach at 235 m](stage2/foundry_235.png) and the [entrance from inside the arcade](stage2/road_360.png) keep the gate in context. The [entrance prompt](stage2/foundry_372.png) appears inside the arcade. The arches and bells carry the workshop silhouette. [D1](plates/D1.webp) and [K1](plates/K1.webp) still have more activity at different heights, finer masonry, deeper shade and stronger reflected light. K1 depicts the working chamber beyond the entrance.

## What lives between places

The [regional crews](../server/src/innehall/roads.rs) and [the spaces between them](../server/src/innehall/roads/lanes.rs) have 642 named residents, 870 grazing mounts and 475 hostile bodies at 1,117 potential sites. On the islands the separate walking test covers 176 traders, 126 other workers and 244 animals. A named worker can have a round and a place to work without offering a job. The journal has 31 named contacts.

The [wilderness](../server/src/innehall/roads/wild.rs) generates groups when a cell is needed. A complete survey tallied an additional 14,105 animals and 1,369 enemies across 6,384 cells. There are at most six extra bodies in a wild cell and nine extra in a road cell. The totals describe potential spawns across the map, never a promise to animate all of them at once. The movement probes exercised all 1,512 new friendly roadside bodies, all 546 island bodies and a separate 400-cell sample of roaming wildlife.

Take the inland shoulder of the road from Hullfast towards Pillowbank to meet a pair of Stiflings. Other patrols watch the approach to Winter Ferry from Needle Port and the bend from Easting towards Salt Hoof. Eight tested bends allowed passage on the opposite verge and a hostile response when the traveller closed in.

On unmarked land, 4,048 of 5,225 sampled points have a potential friendly sighting within 35 m, compared with 768 on the first pass. At 55 m the count rises to 4,843. Market lanes already had good coverage. There the 35 m count went from 450 to 474 of 476.

### How long does the road feel empty?

The [sight check for residents and fauna](../server/src/innehall/roads/visibility.rs) advances real bodies through the 2.72 km journey from Old Kettle past The Bellfoundry to Greasewater. It casts from the traveller’s eyes, including saddle height, to a standing target 1.2 m above each initial spawn. Hostiles do not count. The comparison uses the same terrain for both populations.

| Pace | Longest gap at 35 m with the first crews | With crews and herds between stops |
|---|---:|---:|
| Walking | 84.37 s | 15.30 s |
| Jogging | 46.83 s | 8.47 s |
| Sprint and recovery | 35.57 s | 6.43 s |
| Copperjaw | 35.17 s | 6.40 s |
| Brindlehorn | 30.13 s | 5.50 s |

At walking pace the 35 m sight check succeeds on 98.4% of ticks, up from 63.2%. At 55 m all five paces have coverage throughout this route. This is potential contact in any direction at starting positions. It does not account for a herd moving away, the player looking elsewhere or grass hiding a small animal. Keep quieter places off the roads. Do not equate constant encounters with interest.

## Time on the road

Measured in the [movement test](../server/src/sim/riding.rs) with the same obstacles, stamina and recovery rules. These are elapsed simulation times rounded to a second, before the time spent finding a mount, fighting, trading or stopping to look.

| Traveller | Walk / ordinary / rush in km/h | Ordinary trip | Holding sprint |
|---|---:|---:|---:|
| On foot | 5 / 9 / 24 | 18 min 07 s | 13 min 42 s |
| Brindlehorn | 6 / 26 / 45 | 6 min 16 s | 5 min 07 s |
| Copperjaw | 6 / 21 / 34 | 7 min 46 s | 6 min 31 s |
| Gullump | 6 / 16 / 26 | 10 min 11 s | 8 min 33 s |
| Skerrick | 6 / 20 / 30 | 8 min 09 s | 7 min 04 s |
| Bellowram | 10 / 23 / 39 | 7 min 06 s | 5 min 50 s |

An unhurried walk takes 32 min 35 s. A fresh traveller on foot can sprint for about six seconds. A bonded animal can hold its ordinary pace while recovering strength. A gallop spends 11 points per second on firm ground and 16 in loose sand, ash, snow or water above the fetlocks. A packed lane or deck through soft ground saves strength. Holding sprint alternates bursts with recovery. The three large temporary rides walk at 10 km/h, travel at 12–15 km/h and rush at 25 km/h.

The five ordinary mounted speeds above apply after the bond forms. The first steady trot is limited to 14 km/h. Mounting and dismounting both clear a quiet walk. Press X again when bringing an animal through a gate.

The last few metres of an approach matter. A quiet walk past a grazer on its own round no longer triggers flight. A second traveller running up, a swing or a flame can spoil the approach. A Brindlehorn needs six metres of riding. A Copperjaw needs a gentle approach from the side or rear, sixteen metres and a stop. A Gullump accepts an eight-metre walk or swim. On a Skerrick, two people take opposite sides before an eight-metre glide and soft landing. A Bellowram needs five people around it, then a twenty-four metre walk and a halt. The last person to take hold rides. Ordinary catches are still quick. The longer progression of the rarest bonds remains open for Stage 3.

### Flight

[Measured after input quantisation](../karna/tests/travel.rs). In still air the ordinary wing travels horizontally at 57.6 km/h and the Skerrick at 96 km/h. Trimming slows either to 37.8 km/h. Neither holds altitude in still air. Folding the wing gradually sheds updraft lift. A sustained dive reached 162.5 km/h in still air and 191.3 km/h with the strongest following pressure wave. Those are total speeds. Seven seconds of diving cost 97.4 and 107.7 metres of height respectively. A traveller needs space to pull out. Wind and the choice of mount determine the speeds here.

### Reproduce

Run from the root of the repository.

```sh
cargo test --frozen -p karna --test foundry
cargo test --frozen -p karna --test travel -- --nocapture
cargo test --frozen -p klient sightlines -- --nocapture
cargo test --frozen -p server --bin server old_kettle -- --nocapture
cargo test --frozen -p server --bin server innehall::roads -- --nocapture
```

See [desktop tests](../tools/desktop/README.md) for the real camera, the long journey in a fresh profile and save recovery.

The project’s design notes, selected chapter and storyboard previews from the [walking reference](https://youtube.com/playlist?list=PLCbt5xk1qhp6UcuBN6YD0_dati9rhFHf0) and the [open-world reference](https://youtu.be/BmXxCdsyVP0) informed the questions about cadence and sightlines. No travel times were inferred from those previews. All measurements above are from Veyr.
