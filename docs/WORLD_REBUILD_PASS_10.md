# Pass 10 · From spring to sea

29 December 2026 · [Game source](https://github.com/Jtensetti/breating-in-the-open/commit/8d70bba372a4e2b50bb1f9f0e43ced3cc03d586b) · [Player guide](HJALP.md) · [Milestones](ETAPPER.md)

## A walk through Tern Orchard

Start in White Pippin. Take the road west towards Windfall Quay. An orchard hand in Pearwood can tell you why the quay has that name. Before you cross the bridge, turn upstream. The stream begins in a hollow just past the bend. Turn round there and keep to the bank beneath the bridge. At the second sharp bend the woods open into grassland. A narrow strip of bank runs out into the cove. From the mouth at Windfall Cove you can swim beyond it and look back at the coast.

![The Pip between The Hollow Pear and Windfall Cove, with the road from White Pippin and the woods around Pearwood](stage2/tern-orchard.png)

The plot samples the game's ground height, surface material and woodland type at two-metre intervals. Tree and deadwood marks come from the original terrain cells before harvesting. Colours describe the ground under a stand even where a building occupies a clearing. The solid course reaches the same mouth as the coast chart. Dashes show the rest of the swim. The game itself has a different map. Zoom in twice on its coast view for named springs, mouths and bridges.

## Eight connected watercourses

| Region | Spring | Watercourse | Crossing near | Mouth | Swim to open sea |
|---|---|---|---|---|---:|
| The Velvet Fens | Sedge Eye | The Bobbin | Pennyreed | Eelgrass Mouth | 760 m |
| Kerrith Sound | Split Shell Spring | Shuttle Beck | The Wind Court | Whistler Inlet | 873 m |
| Cairnfall | Hammer Spring | The Adze | High Trestle | The Long Fan | 948 m |
| The Porcelain Hills | Blue Clay Seep | Milk Run | Cracklewick | The Porcelain Delta | 838 m |
| Tern Orchard | The Hollow Pear | The Pip | Pearwood | Windfall Cove | 790 m |
| The Low Republic | First Well | The Little Vote | The Reed Exchange | Counting Sands | 673 m |
| Gannetglass | The Lens | Needle Thread | Needle House | Green Shingle | 697 m |
| The Thawing March | The Ice Door | Meltwater | The Blue Moraine | Whitewash Bay | 665 m |

The last column measures the full water profile including the offshore section. Each course has a rock bowl or seep, a bend before the bridge, a reach below the town and a widening outlet. The [river profile](../karna/src/varld/rivers.rs) drives the cut in the ground, the water mesh, swimming depth and the direction of the current. Flow follows a fixed bed. These are eight authored routes with generated bends. Tributaries, erosion, rain-fed floods and changing courses remain open.

Leave a continuous dry bank to the tidal reach. Test the deck from both ends, then enter the water and swim underneath. Keep the floor, rail and bed separate. A steep drop in the early Adze profile briefly put a swimmer into free fall. Easing the drop fixed it. At Cairnfall the new spur now joins the pass below the boarding houses, preserving the quarry and the old switchback.

## Ground and canopy

Equal plots beside Saltmirror, Pearwood and High Trestle showed about 0.4 m, 14.6 m and 107.7 m of relief in the terrain survey. These readings describe the three sampled slopes. They do not measure the height range of an entire province.

[Woodland](../karna/src/varld/woodland.rs) changes with moisture, height, ground cover and broad patches of cool and warm ground. A walk can go from alder and other broadleaf trees to mixed growth and dark firs, emerge into a glade, then meet peat pools, rushes and hummocks. Low rock breaks the inner strait away from the causeways. Stumps and fallen trunks have collision. Look for exposed roots, shelf fungi, cut rings and leaves among twigs. Gather wood from a fallen trunk with **Q**.

Soft peat cuts target speed to 78% on foot and 62% under a rider. Packed roads, bridge decks and frozen crust keep the ordinary pace. A rider has a reason to take a slightly longer route.

## Through the doors

Follow the second work road beyond any of the twelve ports. In Cairnfall take the spur on the high pass. Each new settlement has a hall, shop, smithy, stable, cottage, cook tent and inn. Look for the Palace of Wells at Saltmirror, the Bell Castle at High Trestle and the Frost Keep on the Blue Moraine. The four starting villages each have a smaller court with three services.

Dismount and use **E** on either side of the door. The server waits nine seconds before closing and leaves the door open while anyone occupies the threshold, even if a different server worker controls that traveller. Reach the far counter before trading. A shop wants five Breeze, a hall wants three Timber. A forge or a fire opens crafting. A stable restores a resting traveller out of combat. It cannot grant a bond. Large buildings currently offer a single accessible hall. The new doors belong to these 96 interiors. Older scenery keeps its old behaviour.

Each new settlement has a grazer and three people who can talk without adding work to the journal. Three more live at each of the four village courts. Off-road packs use the existing hostile species and their patrol and return rules. Swifts, moths and other small flocks are local scenery. They appear in all three layers. The new landforms and buildings in this pass are in the Reach.

## Choosing a home

| People and craft | Home | Faction | Later lead |
|---|---|---|---|
| Ramfolk smith | Old Kettle | The Hearthbound | Ember tongs at a forge |
| Finfolk diver | Brindlewick | The Merefolk | An orange shoal by the pump |
| Owlkin scout | Crow’s Rest | The Skeld Watch | Two signal landings |
| Jackalfolk rider | Reedle | The Stormkin | A strap tested on a ride or in rising air |

Choose **Appearance → People and craft**. You can change your home, leave a teacher waiting or begin at Kite’s End. Pledging remains a separate decision. The four callings change the local silhouette, home suggestion and journal leads. They share the tool system. There are no class skill trees or ancestry bonuses here. Your own appearance is saved locally. Other players still see the standard traveller wearing your equipment.

Tap **X** before the last few strides towards a wild Copperjaw. Reach for a flank or the rear with **E**, walk a short distance and let it stop. **E** dismounts and **V** calls a bonded mount. A Brindlehorn is easier. A Skerrick takes two people, a Bellowram five. The first helper approaches from behind. A gentle trimmed glide can put the last rider in the saddle after the helpers are in place. A jump or dive fails. A full-speed approach still counts as a rush if you switch to walking at the last instant. There is no separate crawl control.

## Verification

The full Rust workspace passed 358 tests. These include swimming all eight channels to sea, walking one dry bank of each to the tidal reach, taking the twelve new road spurs out and back, checking all 96 doors, trying the 28 exchanges and paying for goods, testing a remote occupant in a doorway, and catching mounts alone and with helpers. The first run exposed a collision with the old Cairnfall routes. All five affected checks passed after the road correction.

Godot 4.8 on Apple silicon passed 2,392 building checks, 2,771 arrival checks and 9,790 chart checks headlessly. The building fixture tests the drawing data with a supplied door state. Rust tests cover the server's actual state. The desktop tools passed 67 tests. The English text and building checks also passed.

The [geometry study](https://github.com/Jtensetti/breating-in-the-open/blob/1ac5c260/docs/art/geometry.webp) and supplied references guided the contrast between low tents, projecting roofs and large halls. The survey is a plot of simulation data. Rendered views, frame pacing, town sightlines and the readability of debris at riding speed still need a separate Mac review. On a shared host, try dismounting on a bridge, leaving and returning beside another rider. The previous four-pillar result belongs to [Pass 09](WORLD_REBUILD_PASS_09.md).

The universal Mac ZIP passed payload and signature checks. [Recorded routes](stage2/mac-spring-20261229.txt) passed for the four village starts (39/39), the harbour flight and spring bridge (4/4) and the island mill trade, indoor reload and exit (9/9). The harbour pilot crosses an existing sky bridge. The eight new crossings have separate movement tests in the Rust simulation.
