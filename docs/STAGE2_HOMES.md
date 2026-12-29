# The first evening in Veyr

[Play on Mac](STAGE2.md) · [Player guide](HJALP.md) · [The High Drift](STAGE2_ISLES.md) · [Stage goals](ETAPPER.md)

## A choice before you leave

![Earlier character selector before the pennants](stage2/appearance.png)

On the main menu, choose **New travellers start at Kite's End** to browse the four villages and the neutral island. **Appearance** opens the same screen with the scarf controls in focus. Each pennant comes with a local rumour. **Back** keeps the choice for your next arrival. You can also enter a name and play straight away.

The starting point only sets a new traveller’s first position. Joining a people is a separate, permanent decision. A returning traveller keeps their saved location and commitments. The picture above predates the new main menu shortcut and the pennants.

The name field keeps the whole entry so you can correct it. Use 2–16 characters, including at least one letter. Numbers, hyphens and single spaces are welcome. If you press Return too early, you can carry on typing. The server still checks the name when you join.

### Reading the pennants

In [C1](https://github.com/Jtensetti/breating-in-the-open/blob/a72192882272c2b6fd6e76e65fcdbce54a47fae1/docs/plates/C1.webp) at `a721928`, a row of banners gives each journey a distinct silhouette. In [W022](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W022.jpg) at `c334cd7`, lamps and a cart sit at the edge of an open road. The [earlier selector](https://github.com/Jtensetti/breating-in-the-open/blob/a72192882272c2b6fd6e76e65fcdbce54a47fae1/docs/stage2/appearance.png) has a similar opening between the traveller and the bell. Keep that view clear. One stitched sign sits beside the story on the left. Look for the tuning bell, a scored loaf, a net, a sled runner or a rain gauge. None of the signs commits you to a job.

Run `godot --headless --audio-driver Dummy --path spel res://prov/arrivals.tscn` to check the [menu](../spel/prov/arrivals.gd) without opening a world. The test substitutes a preview mesh and records launch requests in memory. Confirm the full character, keyboard focus and real arrivals in a later Mac package.

## Across the village fire

| Old Kettle · The Hearthbound | Brindlewick · The Merefolk |
| --- | --- |
| ![The copper pot and hearth in Old Kettle](stage2/old-kettle.png) | ![The central sail at Brindlewick](stage2/brindlewick.png) |
| Nella Voss kept the last loaf her father baked. She wants to share it while there is still something to save. | Edda Quill inherited her sister’s net. Tar has set in the knot. The line will burn if the fire gets too close. |
| **Crow’s Rest · The Skeld Watch** | **Reedle · The Stormkin** |
| ![Crow’s Rest, with snow lying around the square](stage2/crows-rest.png) | ![Copper chimes above Reedle](stage2/reedle.png) |
| Tallis Reed has a rescue sled stuck on its runners. The other crew is waiting. | Toma Rill has a year’s rent riding on a single drop of rain. The sky is clear. |

You can ask for advice, choose **Another time** or set out without a conversation. The journal keeps your promises. Field notes record what you figured out yourself. A bearing appears only when you request one. The 31 named requests are spread over the region. There is no prescribed first job.

| Iven at the fruit stall | Edda by the net |
| --- | --- |
| ![Iven explains an empty bottle and a singed sleeve](stage2/iven-pike.png) | ![Edda describes the damage to the net](stage2/widows-knot.png) |

<details>
<summary>How the village work is checked</summary>

| Resident | What changes in the world | Skill you can take elsewhere |
| --- | --- | --- |
| Nella | Steam reaches the copper tray and a serving of Soup changes hands. | Make steam and cook a meal. |
| Edda | Steam travels sideways through the mesh. The player steering it can earn credit for the work. | Move a cloud with bellows even if someone else supplies the heat. |
| Tallis | A film of ice forms on the wet runners. A loose piece of ice will not move the sled. | Change the state of water on a surface. |
| Toma | Cooling vapour puts a drop in the gauge. Splashing water directly into it fails. | Use condensation to move water. |

![A drop registered in Toma’s gauge](stage2/rain-gauge.png)

[Shared rules and requests](../karna/src/uppdrag.rs) · [Journal and field notes](../klient/src/arbete.rs) · [Game input checks](../spel/prov/auto.gd)

</details>

## When the wind dies

From Kite’s End you can see Fen Moss’s fire to the right of the landing on Reedwake. When the grate goes quiet, the sparks still rise. There is enough lift for a short flight to The Hem. Head for clear ground beside the next fire. Descending with an open wing directly above a hot pot can leave you hanging in the air.

| A wing over the crossing | On the ground at The Hem |
| --- | --- |
| ![Mid-flight from Fen’s fire towards The Hem](stage2/fire-crossing.png) | ![A safe landing by the quiet grate](stage2/the-hem.png) |

The two frames come from the same Mac run. The traveller took off from 324 metres, peaked at 339.3 metres and touched down at 324 metres with full health. The pilot used normal movement and wing controls. The test rejects a pressure wave during the crossing, a climb up the cliff, a missed landing or any loss of health.

## A reason to keep flying

![The islands on the map, with a choice of bearings](stage2/sky-atlas.png)

Orris Flax on Mothwake needs to know whether two roofs will survive the winter. Sal Veer on Pip wants to settle a wager over a shortcut. On Turnspit, Joby Wren wonders who keeps eating a pie. Each gives you a different excuse to leave a familiar route. You can find the evidence before hearing the question.

<details>
<summary>How to reproduce the southern detour</summary>

Use a fresh profile for each run. After building the client and local server, start at the repository root.

```sh
godot --headless --path spel --audio-driver Dummy -- norr hearth
godot --headless --path spel --audio-driver Dummy -- hav south tempo=2
```

The [southern flight](../spel/prov/hav.gd) follows a new traveller from Kite’s End through Little Kettle to Turnspit, across to Breadboard, back to Turnspit, on to Briar Hook and home to Joby. It visits the set table and the roost on foot, then collects 22 Breeze. A conversation with June Crabtree at Pearfall is an alternative to the roost. The route takes fourteen flights. Double speed changes the test clock. It grants no equipment, saved position or special movement.

The [separate network test](../server/tests/wayside.rs) skips long flights by placing a disposable character at each island centre between server restarts. It checks earlier discoveries, remote and repeated hand-ins, payment and another traveller’s view of the lantern. Keep this test separate from the uninterrupted journey.

</details>

## What the camera shows

The village and journal images are unedited Godot captures from the English village build. The wing images come from the later campfire build. These were scripted playtests with real game controls and a local server. The game used the normal player camera. The shots above were taken at 1280 × 720 on Apple Silicon.

Compared with the [Kite’s End concept](art/kites-end.webp), the warm canopy, cool brook, split arch and bell now read together from the path. Seen from the air, the rock sides still look flat and repeat the same taper. At ground level the four village squares share too much of their layout. The villagers need more convincing faces, gestures and work routines. A new player still needs to try the crossing without being told what the sparks mean.

The [stage plan](ETAPPER.md) keeps these gaps visible alongside the outstanding human group tests, network trials and sustained performance measurements. The current playable map is finite.

## Mac verification on 28 December 2026

[Selected engine output, timings and archive hash](stage2/mac-villages-20261228.txt) · [Mac build and test commands](../tools/desktop/README.md)

The local ZIP uses the [campfire gameplay code](https://github.com/Jtensetti/breating-in-the-open/commit/c62bdad4abd417961d7229dd75517784ff434b12). The app, client library and local server contain arm64 and x86_64 slices. The tests ran on Apple Silicon. The signature is ad hoc. The package has no Apple notarisation. After the archive was built, the graphical test driver gained deferred PNG writing and recovery of held movement keys after focus changes. Those changes affect diagnostic runs only.

| Run | Result |
| --- | --- |
| Nine fresh profiles, unpacked game | 1,328 checks passed across the client, journal, tools, village starts, three flight routes, group and market. |
| Upgrade from the older local package | Five checks passed. The same character, location, world, seeds and balances survived. Both database checks passed. |
| Four-pillar journey, local game at four times speed | All 15 milestones in order, including The Bellfoundry, The Underfold and The Last Exhalation. The sequence belongs to the test traveller. |
| Southern detour in the package, double speed | 35 checks passed. Fourteen safe landings and one payment after two separate clues. |
| Graphical Mac runs | 22 journal checks, 39 village checks and six fire crossing checks passed. No frame rate claim is based on these short samples under concurrent load. |
| Rust workspace | 172 tests passed. The 380 simulated flight legs are part of the movement suite. |

### What went wrong during development

- The first fire on The Hem lifted the glider over the intended landing area on three approaches. Moving it to the side restored all three landings. The standard pressure-wave route and the quiet crossing both have to pass.
- A player above the final gate could be declared present while airborne. The test traveller now keeps flying until alive, grounded and within five metres of the correct interaction. The game still applies fall damage.
- Two client tests used the same port for the already-open-world check. The package and upgrade tests now serialise that probe.
- The first graphical crossing lost altitude after an in-flight screenshot. Another run opened chat before the first step. The successful run read back the live wing frame in two milliseconds and encoded the PNG after landing. The code only dismisses an empty chat field in the isolated flight test.

### Next playtest

Start a fresh traveller on Kite’s End. Let someone unfamiliar with Veyr decide where to go after the bridge. Record whether they spot the fire, notice that the spark trail continues between gusts, and transfer that idea to a patch of burning grass later. Avoid explaining the crossing before they try it. If they cannot tell the two sources of lift apart, adjust the view from the landing and the fire’s plume before adding dialogue.
