# The High Drift in Stage 2

**For a first trip west, launch from the east side of Kite’s End.** The grate beside the orchard gives you room to climb above the village before you turn towards Sawtooth Quarry. You can make the crossing with your starting wing, without choosing a people or accepting a job.

## First flight west

1. Choose **Kite’s End** as the starting point for a new traveller. Press **M** and select **Isles**. The list starts with the nearest islands. Hover over **Sawtooth Quarry** to see the local occupation and elevation. Select the name for a compass bearing, or select it again to clear the bearing.
2. Follow the path north from the market and cross the brook. On the far bank, turn right past the cooking fire. Look for a round grate on the eastern side of the island, about 23 metres east and 5 metres north of the island centre. On the chart, zoom in until the span is 1,000 metres or less. Arrows mark grates and stitches suggest crossings.
3. Rest over the grate until the air starts rising. Jump with **Space** and keep it held in the air. Make small corrections to stay over the grate as you climb. The pressure cycle lasts a minute. If the gust is already fading, let the next one build.
4. Climb roughly 90 metres above the village, to about 420 metres elevation. Turn west and slightly south. The landing is about 205 metres away. Aim for open ground on the **south side** of the quarry, between the southern grate and the centre. Ease off the direction keys before you reach it. If you are too high, release **Space** briefly to descend and hold it again well clear of the ground.
5. Walk north from the landing, staying just east of the central grate. The lower pool lies on your right. Follow its western bank uphill to a timber footbridge. Cross to the eastern bank and face north to see where the water emerges from the rocks.

For the next crossing, return to the central grate west of the lower pool and fly northwest to **The Brass Eye**. From there, the western route follows **Lark’s Bench**, **Basket Ferry**, **The Dip**, **Frogwater**, **The Bobbin** and **The Upper Belfry** before continuing towards the coast.

## Reading the wing

In source builds after First Landings, stand at the edge of a cooking fire and ease towards the pot. Watch the white chevrons beside your shoulder. One means the air is rising too slowly to sustain an ordinary glide. Two mark a stronger column. Three appear in a strong gust. The grate can go quiet while the fire still lifts you.

Hold **Space** to jump and open the wing. Watch the centre of the little brass wing above the chevrons. It points up as you climb, flattens near level flight and dips as you descend. Try leaving the column at speed. The chevrons vanish before you lose the last of your upward momentum. If you see three chevrons and the wing still dips, check the stamina feather and ease out of a dive.

## Keel fires

Lean over the edge of any island. Two to six fires burn on timber shelves 2.4 metres below the turf, spaced unevenly around the rim. Heat gathers under the overhang, where the rock narrows, and that warm air carries the island. Larger islands burn more fires. None sits under the middle. Soot darkens the stone above each one, a davit on the turf lowers the fuel, and a stack of split logs waits on the boards. The wood comes up with the balloons that call at the quay. A sledge drags it round the rim to a roofed store beside each davit.

A keel fire is an ordinary hearth. You can step down to it, light a staff there and climb back. Its column rises past the turf at 7.6 metres per second, so a wing that misses the landing can turn along the cliff and try again. The [rules](../karna/src/varld/skargard/keel.rs) and the [shelves](../klient/src/skargard/keel.rs) read the same positions.

## What to try at the quarry

The spring runs about 18 metres from the north shoulder to the lower basin, dropping 2.45 metres along the way. Try crossing it three ways.

- **Walk over the channel.** The timber deck is just over 6.6 metres long and 2.1 metres wide. The wood supports your weight while water runs underneath. Both ends are open.
- **Wade through the shallows.** Step in downstream of the bridge. Pause in the narrow channel and feel the current carry you towards the basin. It slackens along the banks and in the broad pools. You walk more slowly in the deeper parts of the pools. Wading can put out burning creatures.
- **Make a crossing.** Bring cold with you. For example, take the ice scoop to the Frostglass on the north side of Cinder Fold. Press **Q** before mining the crystal. On returning to the quarry, select the scoop. Aim at exposed water and **right-click** to freeze a patch. The ice supports your feet above the current. To fill the water bottle instead, step off the deck, look down at open water and press **Q**. Try the bottle on burning grass.

Look for the broken tooth on the long saw between two stacks of dressed stone. Three short cuts mark each block. Follow the offcuts set into the grass, cross the wooden bridge and pick up the trail again on the way to the forge. Ask Beck about his father with **E**. He offers one **Stone** for two **Berries**. You can also strike a loose quarry rock with the left mouse button until it breaks. The harvest gives two stones. The quarry has a working smithy.

## Other ways out of Kite’s End

The [chart](../spel/skript/karta.gd) covers **176 named islands**. Twelve harbour routes and twelve shorter connections share 184 distinct crossings. The outermost island centres span 5,376 metres on each axis, including the open air between them. You can leave a route at any point.

| First stop | A reason to land | Harbour islands reached along this branch |
|---|---|---|
| Reedwake | Ask Renn why the loose threads on Fen’s apron stood straight up over her pot. | Sailmaker’s Loft, Fern Basket, The Snow Sieve |
| Sweetheel | Bramble sends the heel of every loaf to the bell tower. | The same eastern crossings as The Hem |
| The Hem | Mim left a hole in a torn sail until a rook’s chicks could fly. | Bowstring, Rain Jar, Stone Kite |
| Dumpling | Kitto learned what happens to a sealed dumpling on the climb from Old Kettle. | Painted Lip, Soot Garden, Cistern Nine |
| Sawtooth Quarry | Follow the spring uphill, then ask Rilla at The Brass Eye where the beacon’s brass ring came from. | The Wicker Ark, The Upper House, Sun Lens |

**Short flight in still air.** From Reedwake, stand beside Fen’s cooking pot and open the wing just above the coals. Stay with the rising sparks, then turn east towards The Hem. At a standard hearth the air rises at 7.6 metres per second in the centre. Lift fades towards a radius of 2.6 metres and a height of 18 metres. Smaller fires have shorter columns. For the higher climb north to Cinder Fold, wait for the pressure wave at the grate.

**From the ground.** Each [coastal harbour](STAGE2_DISTANCE.md) has a launch grate 18 metres north of the square’s centre. At Old Kettle the western lift takes you to Little Kettle. The eastern lift goes down to The Flour Vault once you’ve chosen a people. Use **E** at a station.

## Things the workers kept

Look on both sides of Mim’s [patched sail](../klient/src/modeller/island_trades/hem.rs). She stitched a dark rook into the red repair. The nest on the shelf still has a feather in it. At [Reedwake](../klient/src/modeller/island_trades/reedwake.rs) you can see daylight through four burns in Fen’s apron. Two older repairs have held. The needle is still threaded. At [Dumpling](../klient/src/modeller/island_trades/dumpling.rs) a burst parcel spills its berries onto the plate. Look down at the two on the upper tray to see what Kitto changed.

The [cooking fires](../klient/src/modeller/hearth.rs) now have a pin on each side of the iron pot and a curved bail slung from the tripod. The soot gives way to a copper lip above the broth. Ash and sparks separate around the pot before rising above it. The same solid fuel, wind and lift rules apply.

The new workplace mesh check caught a gap under the saw and a handle that stood two centimetres above the old collision top. A pair of wooden jaws now holds the saw across the stone stacks. The corrected handle and collision top both reach 1.80 m. The mesh checks for The Hem, Reedwake, Dumpling and Sawtooth Quarry count 744, 784, 898 and 540 triangles respectively. The two hearth models use 604 and 852. Inspect them in motion at both detail levels. These changes postdate the archive 31 journeys.

## Across the gap

Ask Hollis **Who lives across the gap?** by the market brook. Turn the brass sight from The Hem to Sawtooth Quarry. The kite moves from northeast to west. Its red notch stays north, like the one set into the bridge deck. At the quarry, ask Beck about Kite’s End to hear how he and Hollis chose north.

All 176 island workers know the people at the other ends of their charted crossings. The figures give horizontal distance between island centres and the difference in base elevation. They leave out the wind, the shape of the bank and the height you need to clear the trees. The neighbouring worker's offer tells you what to pack. Only the worker standing with you can trade.

**Back** returns to the conversation. **Mark on compass** replaces your bearing with the chosen island. Open **M → Isles** to follow the same destination on the chart. Listening leaves your old bearing in place.

## Local work and promises

Every island has a named worker, a short account of something that happened there and a physical clue to the trade. A worker may be walking a short round near the stall. Approach and press **E**. Choose **See you** to leave, or take the displayed offer while you are close. Listening costs nothing and leaves your journal and compass alone.

| Worker | What they remember | What you can exchange |
|---|---|---|
| Hollis, Kite’s End | A bell made with the last bronze in a ladle | 4 Berries for 1 Ore |
| Lettie, Pearfall | Fruit left on the last tree for the crows | 1 Timber for a portion of Berries |
| Nolan, Pigment Well | The rust-red cloth that coloured the spring | 2 Berries for 1 Mere Reed |
| Rilla, The Brass Eye | A family wedding gift fitted to the beacon | 4 Berries for 1 Frostglass |
| Della, Lark’s Bench | A cart too wide for its owner’s front door | 2 Berries for 1 Timber |

Other residents have optional [journal requests](../karna/src/uppdrag.rs). At Mothwake, Orris Flax wants news from both The Widow’s Comb and Pearl Button. Sal Veer at Pip wants to see whether a wing could take the shorter route. Climb in rising air on the wing and visit either Salt Pan or The Pin. For **A pie for nobody**, meet Joby Wren at Turnspit. Inspect the place setting on Breadboard, then visit the roost at Briar Hook or speak to June Crabtree at Pearfall. You can discover clues before anyone asks.

## Terrain and settlements

- The [island registry](../karna/src/varld/skargard.rs) preserves the first 19 indices. Ridges rise behind Kite’s End’s orchard, leaving the brook, market and launch approaches clear. Later islands have sheltered valleys, broken ridges and exposed rock. Snow, ash, sand, moss and grass affect footing and downhill sliding.
- Every island has a grate. Another 103 grates sit near southern shores. Tended cooking fires give steady lift on 148 islands. Grass fires can spread and go out.
- **37 islands** have [flowing springs and bridges](../karna/src/varld/skargard/springs.rs), including all twelve harbour islands. Flour Run, Pigment Well and Frogwater are other early places to look. Kite’s End has its own brook. The [client](../klient/src/skargard/springs.rs) refines the terrain mesh along the banks, draws split boards and brass bindings up close, and places wind-responsive sedges and low stones around the pools.
- The [building survey](../karna/src/varld/sky_houses.rs) covers 368 houses, 124 stables, 81 smithies and 131 towers, plus the six [mills at Kite’s End](../karna/src/gard.rs). You can walk through their doorways, turn inside and come back out. Floors, walls, counters and lintels share the playable space with the outside world.
- The [story collection](../karna/src/island_life.rs) uses 16 kinds of [workplace scenery](../klient/src/modeller/island_trades.rs). Brindlehorns, Copperjaws, Gullumps and Skerricks share the islands with the workers. Spindle Reach has a stone heap and no grazing area. Cinder Fold has Frostglass and Far Loom has Ore. Across the archipelago there are 31 Frostglass deposits and 29 ore deposits.
- [Terrain workers](../klient/src/skargard.rs) load each island with the tile holding its centre. Distant meshes simplify banks and bridges and omit grass. The [server](../server/src/innehall/islands.rs) uses world time to resume local rounds as cells wake. It simulates nearby movement and reactions, including animals fleeing along a safe path. The chart has a finite extent and the settlements reuse building plans.

## Reproducing the checks

Run the Rust checks from the repository root.

```sh
cargo test --locked -p karna --lib skargard -- --nocapture
cargo test --locked -p karna --lib island_life -- --nocapture
cargo test --locked -p karna --lib sky_houses -- --nocapture
cargo test --locked -p klient --lib skargard -- --nocapture
cargo test --locked -p server --bin server island_ -- --nocapture
cargo test --locked -p server --bin server eld_vid_stenbrottet
```

The individual flight checks cover 380 departures, including all 184 charted crossings in both directions and twelve launches from coastal towns. The [continuous journey test](../karna/src/varld/skargard/journeys.rs) keeps the same traveller and clock for twelve return trips from Kite’s End, totalling 542 flight legs with shared stretches repeated. A separate diversion misses The Rookery and turns towards lower Salt Lantern. These tests run the movement simulation at 30 steps per second. They do not measure graphics performance or the behaviour of a crowded server.

For the Godot checks, use a matching client and server build, a fresh local profile for each run and an existing screenshot directory.

```sh
godot --path spel -- hav harbours ut=/existing/screenshot/directory
godot --path spel -- hav harvest onward ut=/existing/screenshot/directory
godot --path spel -- islander ut=/existing/screenshot/directory
```

The [western flight test](../spel/prov/hav.gd) with `harbours` takes the pilot across the bridge on foot to the east bank. With `harvest onward` it breaks a quarry rock, checks the inventory and continues to The Brass Eye. The [earlier six-check Mac log](stage2/mac-hav-20261228.txt) covers the harvest and both landings. The [market visit](../spel/prov/islander.gd) checks the option to leave, a barter with Hollis, entry into a mill and a return to the same traveller indoors with the goods. For the rest of the controls, see the [player guide](HJALP.md).
