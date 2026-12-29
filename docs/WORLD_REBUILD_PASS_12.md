# The twelve sea gates

29 December 2026 · [Game source](https://github.com/Jtensetti/breating-in-the-open/commit/0486f34e550e6a36b2255dd45ae629c1160dd122) · [Player guide](HJALP.md) · [Review](STAGE2_ACCEPTANCE.md)

![Coastal survey of Veyr with the ward, cargo yard and pack in each district](stage2/ward-atlas.svg)

## A place for the next animal

The big roof gives the bearing. Between the bridge and that roof a side track ends in a load of local goods. At ground level you have to choose an end of the load to walk around. A person working there will tell you why the load is there. You can listen and walk on. There is no assignment.

The coast chart adds the twelve yards at a width of 640 metres. Zoom back out and the compass keeps your choice. The terrain colours on this plate are schematic. Positions, including pack starts, come from the world axes. The animals move.

| Ground and ward | Landmark | Work, dress and visible trace | Local riders and wildlife | Where the danger goes |
|---|---|---|---|---|
| Pack ice at The Whale Steps | The Antler Keep | Skeld rope hauler in a lined hood. Folded sailcloth lashed to runners. | Skerricks, snow insects | Beamer on high ground west of the keep |
| Peat at Pennyreed | The Weavers’ House | Merefolk trapper under a woven brim. Empty creels by the causeway. | Gullumps, darters | Bellower along the low margin |
| Cliffs of The Wind Court | Court of the High Rope | Stormkin with bundled spars. Rope drums carry a different coloured turn on each reel. | Skerricks, swifts | Beamer on the exposed shoulder |
| Salt pan at Saltmirror | The Palace of Wells | Stormkin herder with a crook. Shade cloth covers a traveller’s load. | Brindlehorns, coppers | Grudgeback in a lower hollow |
| Ravine at High Trestle | The Bell Castle | Hearthbound stone carrier in a work apron. The last blocks bear no names. | Copperjaws, moths | Grudgeback below the ridge |
| Clay at Cracklewick | The Glazier’s Hall | Hearthbound kiln worker with bellows. Reject bowls serve as feed vessels. | Copperjaws, coppers | Grudgeback beyond the glazed street |
| Clinker Hill’s ash terraces | The Red Foundry | Hearthbound cooper with a maul. The fishers bring the soot in casks. | Copperjaws, moths | Grudgeback below the works |
| Dry flats at Cistern Row | The Hall of Cisterns | Merefolk water carrier with a cork line. Seams in the cloth mark the leaking cargo. | Gullumps, darters | Bellower below the cisterns |
| Hilly orchard at Pearwood | Pearwood Lodge | Stormkin picker with fruit basket. Six shoots grow from one fallen trunk. | Brindlehorns, moths | Grudgeback uphill beyond the lodge |
| The Reed Exchange on wet ground | The Commons | Merefolk basket worker in a reed hat. Ferry crews keep traps by the court. | Gullumps, darters | Bellower by the waterline |
| Glass cliffs at Needle House | The Glass Spire | Stormkin rigger carrying spars. Look for rope drums behind the glare. | Skerricks, swifts | Beamer on the far shelf |
| Glacial basin at The Blue Moraine | The Frost Keep | Skeld hauler in winter layers. The sledge has been hauling boats. | Brindlehorns, snow insects | Grudgeback on the low side of the moraine |

These are working communities. A player's birthplace, appearance and later pledge remain separate decisions. The [district records](../karna/src/varld/wards/districts.rs) assign the trade, local mount, load and flying wildlife. The [surveyed patrols](../server/src/innehall/roads/commons.rs) take the far side of the settlement. Their starts sit outside the protected square, away from the animal routes. Other parts of the wilderness still use the existing terrain-based population system.

The [offline field atlas](../tools/cartography/README.md) expands these locations into twelve local sheets. It samples the real ground instead of the broad colour fields on the overview. The extra street residents and animals on the sheets already lived there. The numbers below count only the additions.

## Following the work

At Peat Landing the first layout gave the second Gullump no full, clear route inside a single cell. Both lanes now fit. At Graft Hollow a walker tried to climb the lip of the orchard road. The graded spur now joins the terrace. Walk the short way around the load and ride back around its far end. The load blocks a sight line at one metre and leaves both ends open. A quiet approach still matters when you come around the end. Skerricks and Copperjaws retain their own handling rules. The Brindlehorns remain approachable on the first outing.

There are twelve new speakers here, twenty-four tameable animals and thirty members of twelve patrols. Each yard hosts a flock of small creatures. Only the nearby flock needs to be drawn. The cargo takes one nearby surface. Neither the insects nor the stacked goods grant loot. The warm and cold colours of the buildings come from the existing regional palettes.

On a different route, try keeping up with a chip of ice on Meltwater. The seed husks, ice and wakes have a continuous path through eight rivers. A bend has the same height as the swimming surface. The timing follows the current in eight intervals per leg, slowing in the spring pool and again at the sea. One batch follows the nearby river. Reduced motion freezes it. These are visual tracers. They do not model collisions with player-made ice, and the apples caught in the Pearwood net remain local signs of a repair.

## The two other layers

**The High Drift.** On the Crooked Loom, a short cleft and a higher haul road both reach the quarry. Two survey stones mark the buttresses. Follow the swifts onto the ledge where the workers sort stone. Two workers, two Brindlehorns and eleven objects follow the old entries in the island register. A rider can still reach the old press.

**The Underfold.** The high and low approaches to the Long Cell now connect to Iris Spool and Silas Flint. The Dry Gauge spur reaches Nella above the Inkwell. Their tools distinguish the jobs at both model distances. The western rim has a separate line of three lamps to the first drying kiln. The Bellows Widow guards it. She uses the Emberborn shield. Water opens a short window for an attack. Retreat to the rim to break pursuit. The ordinary crossings stay open. Her thirty-minute minimum respawn delay survives ordinary cell sleep on a running node. Restarting the process resets that timer.

## Reference decisions

The [design atlas](https://github.com/Jtensetti/breating-in-the-open/blob/a8e6edadf53d33454911e4d6079f644863000185/design/referenser/DESIGNSPRAK.md) supplied the tests for reading a place.

- 3732, 3739 and 3824 informed the river line, the sight line from the bank and the gap under the bridge. A physical curtain of falling water is still to come.
- 3815 and 3897 suggested working from behind a trunk to the animal’s shoulder. The blocking load and quiet approach are playable. Loose reins and cloth settling over a saddle need animation work.
- 3848 supplied the separation of a cart road from the turn into a smaller yard. The twelve halls were already present.
- 3811 and 3814 informed vertical landmarks and alternative routes in the mine and quarry. The small lamps below the rim distinguish a short dangerous branch from the through road.
- The clothing studies prompted a check of the shapes visible from the back, including a trap, a bundle of spars and a surveyor’s staff. The atlas folders do not define Veyr’s peoples.

No reference photograph or borrowed character was put into the game.

## What the archive demonstrates

The [Mac record](stage2/mac-sea-gates-20261229.txt) is for game source `0486f34`. The app, server and extension are universal binaries. Only the Apple silicon build ran here. The signature is local and ad hoc. The individual client transcripts include the archive digest so that [one command](../tools/desktop/README.md#check-one-regional-candidate) can list the outstanding routes.

- **Journey.** The packaged client passed all four village starts, island commerce with an indoor reload, the school discovery and the harbour flight. From a separate fresh profile it [cleared all four pillars and The Last Exhalation](stage2/sea-gates/genomspelning.txt) in 913.9 wall seconds at 4× with four hearts left. These are automated inputs.
- **World.** The Rust simulations exercised the twelve spurs on foot and mounted, both quarry roads, the corrected underground routes, the tow of the current in eight streams, and separation of grazers and patrols. The world, client and server unit suites passed 375 tests in total.
- **Encounters.** The quarry Brindlehorn needs a quiet approach and a first ride. The firebox probes checked quenching, pursuit, retreat, a single reward and the cooldown across a sleeping cell. Formation trials with people are still due.
- **Art.** The headless fixtures checked 96 thresholds, 12 hall silhouettes, cargo bounds against collision, the contact journal, the chart and the moving surface. A test-only world object is now freed when the estate checks finish. Matching the shapes at walking speed, in different weather and at low detail still needs a rendered outing.
- **Continuity.** Ten wayside scenarios passed using the unpacked server. The old Rose Salt swimmer reached the new island. A traveller standing where the Last Shade stack now sits reappeared on top of it. Both originals stayed byte-for-byte identical until reopened with their old hosts. The ten scenarios also include a shared repair, trade, appearance and profile recovery. These rehearsals cover two specific upgrades on one operating system.

The first region has retained the same nine milestones through several rounds of growth. The oldest complete journeys, the latest district work and the rendered observations belong to different builds. The route register keeps them separate. Add more landscape in parallel with reviewing a named candidate. A newly surveyed road can have its own traversal test without reopening the definition of the first region.

## Cartography follow-up on the development branch

The [survey exporter](../server/src/innehall/roads/commons/survey.rs) ran after the parallel [mill expansion](WORLD_REBUILD_SUNKEN_WHEEL.md). It recorded 696,972 floor heights, 84 buildings, 12 loads, 48 speaking residents, 36 grazing mounts and 30 enemies. The eight water profiles extend past the edges of the local charts to their mouths. The reader also shows the 36 older street speakers and twelve older street mounts included in those totals.

Four packer tests passed. A JavaScriptCore check exercised the reader with the real export and a simulated document and drawing surface. It switched all 48 views, checked the projection against the actors' world positions and moved each river control to its spring, bridge and mouth. Sample plots were inspected separately. The full browser layout and touch interaction still need review. The reader runs outside the game.
