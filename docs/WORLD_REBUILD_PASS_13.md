# The Long Rein

29 December 2026 · [Game source](https://github.com/Jtensetti/breating-in-the-open/commit/398351b189bbfe6432519e1af4fe730fd76564ab) · [Player guide](HJALP.md) · [Road measurements](STAGE2_ROADS.md#time-on-the-road)

## A loaf warm enough to crackle

Walk up to a Brindlehorn and press E. Give it six metres of steady travel before asking for a gallop. At Old Kettle, find Pella Bridle with the bread basket by the stable. She wants to know if a second load of bread can reach the yard while the crust still crackles. Ride between the cloths down towards the village and come back up through the nearer pair. The taller pole carries two cloths and belongs on your left. Speak to Nella or try cooking yourself.

The eight keepers remember a mounted pass made before taking work. You can visit the coast first. The village keeper has another opening line if you finished their counterpart's errand. Home stretches need the right direction. Coastal stretches can be ridden either way. A sideways pass, a stopped mount or a traveller outside the cloths earns no credit.

| Village | Work at home | Coastal counterpart | What to look for |
|---|---|---|---|
| Old Kettle | Pella Bridle, Crusts for the road | Dory Blackcap, Clinker Hill | The climb from the Ash Tables and the casks in Ink Yard |
| Brindlewick | Cam Sluice, The wet saddle | Tib Netmaker, The Reed Exchange | The Jury Pens and the flags below the bridge |
| Crow's Rest | Venn Two-Coats, A runner short | Ona Mitten, The High Moor | The tower by the firs and the fork outside Watchman’s Rest |
| Reedle | Moss Tiller, The dry wager | Jory Canvas, The Salt Steps | The first tower, then the inn road or the outer track |

## The other layers

Nell and two Brindlehorns have a sheltered lane on Bellwether Downs. In the Underfold, leave the Crown Walk for the salt seam under the Green Lid. Hobb Flint and two Copperjaws live by the glowing seam. Whistling works again above ground, out of combat.

On the Crooked Loom, the western road now climbs both shoulders of the orchard and dips to the level of the Tally Rest doors. A walking test follows the old press road to the landing and back. The two large islands keep finer terrain around slopes, roads and water while using fewer triangles on open ground. On the surface, the two hunters above the Whale Steps moved beyond the new High Moor district.

## What changed on the road

The Old Kettle to Greasewater simulation covers about 2.72 km. With sprint held the Brindlehorn took 652.0 seconds on the previous build and 306.5 seconds on this one. The traveller on foot took 822.1 seconds in both. The new ordinary ride took 376.4 seconds. Walking up quietly no longer leaves the animal locked to a walk. Galloping costs more strength on loose ground. Collisions remove speed into a wall while preserving motion along it.

The Brindlehorn and Bellowram use one stride clock for legs, saddle and hoofbeats. The camera follows saddle height. The eight keepers have separate hand props at both drawing distances. The other animals retain their own leg layouts.

## Further review

The hosted return test starts from a disposable save with a bond. A second player sees the rider but receives no credit. After the host is restored the rider calls the animal again and rides the return leg. A separate payment test exercises abandonment, missing evidence, the wrong keeper and a repeated hand-in.

The next playtest needs a person starting without a bond or directions. Watch whether they find the stable, read the cloths at speed and choose to follow the road. Check the hoof animation and camera on a rendered Mac run. The technical tests do not establish how this feels or close stages 2–5.

## Verification

The local Mac archive for this source is `Veyr-Stage-2-The-Long-Rein-macOS.zip`. Its SHA-256 is `72fd0ff3fd8170d1dffcfd94a6fd4c8bd363d7890df7e9ab29c7d8b858a0aa12`. The universal application and its embedded server passed verification after unpacking. The signature is local and ad hoc.

- Core 161, client 85 and server 157 unit tests passed. The two optional server surveys were excluded from that count. The three foundry and seven travel integration tests passed.
- The separate population run checked unique spawn ownership and cell placement. Of 46,624 fixed placements across the three layers, 1,278 can be spoken to, including the 55 job keepers. There are 17,072 ordinary tamable animals. These counts describe the whole world before streaming. They exclude transient encounters and do not measure dialogue variety. Review herd density on the Reach, which accounts for 16,780 of the animals.
- All eleven hosted scenarios passed during development. The final embedded server passed the two-client appearance and restored ride scenarios again. The packaged client passed all eight pace and 22 journal checks using isolated worlds. One interim run measured 21.25 km/h on foot during the sprint window. The final measured value was 22.99 km/h with the same 24 km/h target and tolerance.
- Headless Godot exercised all 112 doors, 125 arrival combinations, the river shoal, charts and conversations. Some test scenes reported live ObjectDB instances on shutdown. No rendered review, frame pacing measurement or public release is implied.
