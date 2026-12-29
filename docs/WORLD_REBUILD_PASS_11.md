# Pass 11 · The First Windfall

29 December 2026 · [Game source](https://github.com/Jtensetti/breating-in-the-open/commit/d911d5236e6eaebdaae96b21c663ad853ebe28f0) · [Player guide](HJALP.md) · [Mac log](stage2/mac-windfall-20261229.txt)

## Pearwood, Tern Orchard

“My brother says you can tell how good the harvest was by counting the apples in his shrimp pots.”

Hettie Purl’s mother is convinced the apples slipped out of her daughter’s hands in the spring. From White Pippin, take the road to Windfall Quay. Look over the downstream rail in Pearwood. There’s an empty basket balanced on it, its handle pointing out over the water. Go up to The Hollow Pear and draw a bottle of water. Swim back under the bridge or look down from the middle of the deck. Out at Windfall Cove the apples are turning in the tide.

A traveller who comes in from the sea can find all this before meeting Hettie. Your journal already shows which end of the river you have seen. You can leave the conversation without taking the job. The first hand-in lights the lamp and puts a catch net along one side of the bridge. It stays there for the next person. Apples in the cove still show where the earlier load ended up. Each witness gets one payment, even on a shared server. A later witness hears why the net is there.

The journal keeps one entry per river, from the spring to the sea, even for an upstream journey. Each entry grows from the traveller’s own actions. Filling the bottle, crossing the deck and swimming underneath are separate observations. A complete entry shows the length along the river to its named mouth. The last three segments beyond that bearing are already at sea. Water height and the direction of flow come from the same course as the riverbed. The froth and fruit are local visual cues. They neither grant credit nor obstruct a swimmer. The visual batches load within 86 m and leave beyond 106 m. Reduced motion stops their drift.

## The Inner Strait

Open **M → Coast**. At a chart width of 2,400 m the rivers, springs, towns and mouths can be selected. Go down to 1,200 m to pick a landing in the strait. The compass keeps that bearing when you zoom back out.

![Twelve north-up maps showing beach crossings, land cover and relief at one scale](stage2/inner-strait.png)

The survey uses the release library’s collision triangles and ground materials. Each panel covers 280 m on a side, sampled every half metre. A path ends where the ground falls below 0.6 m above the sea. Distances follow the bends in plan, sampled every 25 cm. The triangle marks the highest point **on the path**. The cliffs around it can rise much higher. The map uses survey colours. It shows ground cover independent of client lighting and time of day.

A person who swims ashore at Rose Salt can see over almost the entire ridge. At The Bellows Eye the path squeezes between two walls of stone. Saucer Steps has five shelves. On the dark coast at Kiln Choir a row of basalt columns screens the second beach. The wet ground of The Split Reed supports alder and rushes. Look for pieces of glass among the shingle at Bottle Crown. Fragments are bound to triangles in the near mesh. They are scenery and carry no inventory value.

Restoring a traveller buried by the new land raises them to the surface, keeping their horizontal position. The check covers both older and journal-bearing profiles. Someone swimming under a bridge stays in the water. Someone in flight keeps their altitude.

## The other layers

**High Drift.** At the west end of the Bellwether Downs bridge, follow the broken gateposts north. The crag hides The Last Fold until the path rounds the shoulder. The higher bench has a shelter, a hearth with usable lift and a fallen spruce that yields timber. Follow the other bank and return over the bridge. The first return test caught a steep bank that engaged the climbing controls. Both approaches now meet the road on foot.

**The Underfold.** At the [Silent Span](WORLD_REBUILD_COUNTERWEIGHT.md), try following the saddle from the lower yard to Milo’s lamps. Take the rim or the bowl on the way back. The original short crossing climbed too sharply and part of the tether pasture lay outside the yard’s recovery area. The new grade and pasture boundary preserve the original herd identities. Neris carries a gauge and reference weight. Milo carries a snuffer and a deepglow canister. Hettie has a basket and a dip net. All three have near and distant models.

## Meeting other travellers

The four starting silhouettes now travel with the player. A ramfolk smith and an owlkin scout can recognise one another at a distance and after a connection loss. The scarf colour remains local. The appearance announcement is optional. A version 7 connection without the exchange uses the standard traveller. An invalid selection also falls back to that figure. Run the server and its workers from the same build. The internal handoff includes appearance. Choosing a silhouette never pledges the traveller to a faction.

The twelve trade courts now have regional roof profiles, counters and projecting signs. The signs distinguish local work at street level. No extra door or transaction is needed to read one. The 96 doors belong to the previous pass. Their check runs again against the dressed streets.

## Reference and evidence

The nine supplied archives contained 238 image entries. Contact sheets and the existing design branches informed the treatment of black sand, terraced rock, glacial water, rose beaches, coloured shingle, garments and overhanging shop signs. No original archive image was added to the runtime. The [basket](../design/verkstad/Windfall.sculta) is a new nine-part model. Its four-view mesh preview was inspected separately from the terrain survey. Neither is a frame captured in the game.

- All 376 Rust workspace tests passed. The coast test swims in, crosses on foot and swims out in both directions on every new island. The server test draws actual water and follows The Pip to sea. The High Drift and Underfold tests move a simulated traveller over the routes.
- Headless Godot 4.8 passed the chart (10,174 checks), workshops (619), estates (2,392), river scenes (227), contacts (80), starting menu (2,771) and bridge sight (196). The headless renderer discards instance data, so the river test inspects the actual transforms submitted to each batch. These checks cover state, geometry and controls.
- The copy check covered 42 jobs and 180 sky-island stories. The desktop suite passed 67 tests. The archive passed structure, universal architecture and local signature checks.
- Four hosted tests passed with the server extracted from the ZIP. One exercised appearance changes, a legacy viewer and reconnection. The Pearwood test started two profiles with one traveller’s prior river observations seeded in a stopped test world. Conversation, acceptance, payment, the shared lamp, a restart, a duplicate claim and the ledger audit ran on the live host. The payment went only to the witness. The swimming test and the hosted hand-in are separate tests.
- The Inkwell test exchanged a berry and Frostglass between two profiles, then reopened the database in a different directory and compared balances, independent jobs and the repair.
- A [cross-version rehearsal](../tools/desktop/README.md#rehearse-a-new-island-over-an-old-save) used the server from [From Spring to Sea](WORLD_REBUILD_PASS_10.md). A test traveller was placed in open water at the future centre of Rose Salt. The previous server reopened the swim. The new server opened a closed copy twice and kept the traveller on dry ground with the same inventory and identity. The previous database remained byte-for-byte unchanged before the original server reopened the swim. The test uses the same headless network client with both server versions.
- The exported Mac client passed the four village starts (39/39), island trade and indoor reload (9/9), harbour flight and bridge (4/4) and school discovery (6/6). These routes ran with automated inputs on Apple silicon. The archive also contains Intel binaries. The release rehearsal covers selected routes only.

The gameplay archive corresponds to `d911d52`. The two-version fixture was committed separately at `c0ac474`.

## Next review

Check whether the basket can be spotted from the road against the carved fruit on the parapet. Swim from the cove with the compass clear. Compare the Last Fold roof reveal from both banks and watch for ground changes when climbing from Rose Salt to a high view. Measure frame pacing and streaming costs in a rendered client on the outbound and return journeys.

Stages 2–5 remain open. This build still needs a free exploration pass, group encounter and failure testing, rendered art and performance review, the full four-pillar run, the Leth market rollback and checks on other supported hardware. The successful four-pillar run on the earlier Orange Line archive stays with that archive.
