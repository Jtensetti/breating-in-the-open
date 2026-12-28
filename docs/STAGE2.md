# Veyr · first playable journey in stage 2

28 December 2026 · working branch `development/veyr-stage-2` · origin `design/veyr-kit-1.5.1` at `1ac5c26`.

![Kite's End in the running Godot client on Mac](stage2/norr_kite.png)

## Play on Mac

Unpack `Veyr-Stage-2-macOS.zip` in Downloads and open **Breathing in the open.app**. Enter a name. Under **Appearance** you can rotate the traveller and choose a scarf and a starting point. Choose **Play on this computer**. The world is saved on the computer. Choose the same name in the same world when you come back. A local Mac signature is intended for the development test. Distribution and notarisation remain.

Watch what Pibble does if you move a stone. When the leaves stop, see what happens in the water bowl by the bridge. Try to get the clapper to move. Go another way if you like. At the edge you can choose a people. Jump and press again in the air to unfold the wing. Open the map and mark Old Kettle if you want a landmark. From the village you can reach both Little Kettle and The Flour Vault. More buttons and paths are in the [player help](HJALP.md).

[Build from source on Mac](../tools/desktop/README.md) · [Interface and playtest](STAGE2_UI.md) · [Rules and group trials](STAGE2_SIM.md) · [Models](STAGE2_MODELS.md) · [Long journeys](STAGE2_DISTANCE.md) · [Load and return](STAGE2_LOAD.md)

## Four homes and the open routes

Choose **Appearance → Starting point** to begin at one of four villages or on neutral Kite’s End. The choice only matters on a new character’s first connection. Read the [player guide](HJALP.md), [map guide](ATLAS.md), [island registry notes](STAGE2_ISLES.md) and [stage goals](ETAPPER.md).

The new client and server use protocol 4. The current text is English throughout the game. The following archive preserves original evidence from previous builds, including old language settings, measurements and screenshots.

## Historical archive for build 4ffa8a1

[4ffa8a1](https://github.com/Jtensetti/breating-in-the-open/tree/4ffa8a138293cb8f79a8f7e8e3370e76d5322841) contains client, extension and server. The archive is on the development computer. The local signature, the structure of the package and running from a fresh unpacking have been tested on Apple Silicon. [Five gameplay tests](stage2/mac-norr-20261228.txt) · [Long playthrough](stage2/mac-resa-4ffa8a1.txt) · [Run the same tests](../tools/desktop/README.md#launch-test-of-your-own-mac-archive)

| Test | Checks | Observation |
|---|---:|---|
| Client | 1,145 / 1,145 | New test profile, two languages, input, menu focus, empty hands and switching between all tools. |
| By the stream | 7 / 7 | One pump stroke, one filled bottle and embers from the fire. When the dry grass caught fire the updraft rose from 0.0 to 9.2. |
| North of the bell | 3 / 3 | Landing at 324 m, updraft through the grating, landing at 355 m without climbing. |
| Group journey | 20 / 20 | Three layers, restart, whistles and both group rooms with companions. |
| Leth | 27 / 27 | A berry at the market, change of character, earnings in The Bellfoundry, purchase and a check with the returning seller. |

The SHA-256 of the archive is `4b9a4b58023c4fdaff2bdce6b028a196caf3391704fd1ec03a0d3a66e1fd5ddd`. The five program-controlled tests were run in separate save worlds without a graphics window. The group journey and the trading ran at double speed. The rest ran at normal pace. A sixth test with a new traveller took 461 seconds at quadruple speed. The [previous tool test](stage2/mac-verktyg-20261228.txt) and [an earlier return visit with a save world from ae514ee](stage2/mac-aterbesok-20261228.txt) are still available. Network players need to update both client and server to protocol 3.

## From the fruit stall to the second island

The seven earlier images come from one continuous graphical run of `norr` with its own Mac profile and local server. The client started in the menu. It was given simulated key presses and mouse movements. The images come straight from the game's camera in Godot 4.8. The preview build was given its own app name, image path and launch argument for the test. The unpacked archive was run separately. [Log from the game camera](stage2/grafik-norr-20261228.txt) · [Try the path yourself](HJALP.md#north-of-the-bell)

| [Kite’s End in the concept art](art/kites-end.webp) | Kite’s End in the game |
|---|---|
| ![The concept with water, the path and the bell](art/kites-end.webp) | ![The traveller sees the bell, the bridge and the first island](stage2/norr_kite.png) |
| ![The bowl to the right on the bridge](stage2/norr_bro.png) | ![Voluntary choice of people at the edge of the island](stage2/norr_kant.png) |
| ![Approach over the first cliff](stage2/norr_glid.png) | ![Streaks of wind through the grating](stage2/norr_lyft.png) |
| ![After the lift towards the higher island](stage2/norr_flykt.png) | ![Back towards the village from 355 metres](stage2/norr_utsikt.png) |

**What you can do.** There are seven new islands north of the bell. The shape of the cliffs follows the same profile in client and simulation. The player can steer past an updraft, land in the grass and wait for the next turn of the wind. The test landed on the first two islands. The remaining five need tests of their own for the ways there and back. The mountains on the horizon are background. They do not mark any new playable areas.

**What the image showed.** In the [first attempt](stage2/norr_lyft_tidigt.png), tall stones hid the figure and the prompt to choose a people looked as if it belonged to the wind opening. Now a low bronze grating sits in a ring of limestone. The choice of people can be opened on departure, before the trip to The Flour Vault or from the menu. During another run, image capture stopped while the client kept sending movement. Both flight tests now keep steering while the image is taken. A missing image, write error or lost connection during the flight must abort the test.

**Comparison with the [storyboard](STORYBOARD.md).** The market, the foliage, the house with the curved roof and the bell have become easier to read from the path. Pibble can be seen from the bridge. The kites, the leaves and the water show the movements of the wind. In the reference image the path rises towards the bell. Here the island is still too flat. The stream needs more depth, varying width and falls. The islands repeat the same silhouette, the grass is sparse where you land and the updraft is hard to see from a distance. Make a new comparison in motion when relief, stone and vegetation have gained more variation. Keep a clear view of the landing. [Before stage 2](stage2/before.png) · [Earlier opening view](stage2/resa_kite.png)

### Frame time on Mac

Apple A18 Pro, 8 GB, Godot Compatibility, graphics 1, view distance 1, 1,280 × 720. The time refers to intervals between fully drawn frames. Warm-up, image readback and pauses are outside the measurement windows. Drawing is paused on other parts of the test route.

| Measurement after the changes | Intervals | Median | 95th percentile | Average frames/s |
|---|---:|---:|---:|---:|
| From the path towards the bell | 120 | 16.9 ms | 20.3 ms | 57.7 |
| Over the bridge towards the edge | 361 | 14.9 ms | 20.5 ms | 60.2 |

An earlier run under simultaneous test load gave 41.8 and 52.0 frames/s respectively. These short samples show neither that the changes raised the frame rate nor that the game holds 60 frames/s. Also measure flight, a dense trading place and a group battle over a longer time with comparable load.

### Older images from one continuous journey with saving

| New character | Optional destination |
|---|---|
| ![Shawl colour and rotatable model](stage2/resa_sjal.png) | ![Map with compass mark](stage2/resa_karta.png) |
| ![On the wing from Kite's End](stage2/resa_flyg.png) | ![The square in Old Kettle](stage2/resa_old_kettle.png) |
| ![The upper station on Little Kettle](stage2/resa_little_kettle.png) | ![Sheltered air at the lower station](stage2/resa_kaj.png) |
| ![The group at the entrance to the foundry](stage2/resa_order_0.png) | ![Orders at the entrance to the crucible](stage2/resa_order_4.png) |

The images in this table were taken before the change of tools, during the same automated journey with new identity files and a local server. The restart led back to Old Kettle. The camera ended up too close to the player's back at the entrances. Health bars were visible behind a shaft wall. After the image series, the enemy bars were given a line-of-sight check. The permanent row with two breathing buttons was removed and the button help in the crosshair now follows the setting for gameplay hints. The changes to the bars and the trading have no new graphical capture.

### Free cameras and posed figures

| Environment or detail | Environment or detail |
|---|---|
| ![Leth with sails over the paving](stage2/leth.png) | ![The bells outside The Bellfoundry](stage2/bellfoundry.png) |
| ![Basalt and embers at Mount Orrek](stage2/orrek.png) | ![Pibble posed in the model test](stage2/kit_pibble.png) |
| ![The brake and the wagon in the foundry](stage2/kit_k1.png) | ![The air hatch with line and handle](stage2/kit_valve.png) |

These six images show place or form. They give no evidence of a completed journey. A separate journey with two characters in the same local world tests the road from Old Kettle to Leth, a listing, a purchase after a restart and payment during the seller's absence. That journey is run without image capture. The foundry and the crucible still have simple rooms and need light, furnishing, more readable threats and their full intended sequences. Some inhabitants share a face with the player. The next art test should put the most weight on the first living minute, the silhouettes of the ledges during the glide and the distance to the group during combat.

## What is it that breathes?

[L-01 and L-02](LORE.md) describe the circulation between the layers and how the inhabitants read the water in bowls. When the wind drops by the bridge at Kite’s End and at the four stations, a ring precedes the next turn of the wind. A ring moving outwards foretells wind from the Gap. A ring moving inwards foretells wind towards the Gap. Anyone who has chosen **Calmer picture** gets a still ring at the outer or inner edge respectively. That sequence follows the world's clock even when you change character. The direction of the rings is a proposal in this build. The bowls are gauges, not yet movable vessels.

Veyr breathes. The traveller begins with empty hands. At the stream you can fill a bottle with **Q**. Walk up to the campfire and take embers with the tongs. Use the **right mouse button** on dry grass. The wind decides where the fire spreads. Switch to the bottle with **Tab** and try to put the fire out before it reaches you. The [tools](COMBAT.md) have separate supplies. [Seeds](PROGRESSION.md) can give larger containers.

In two new [network tests](../server/tests/kites_end.rs), two players compete for the same splash and together create a plume of steam that can be moved with the bellows. [How the trials work](STAGE2_SIM.md#one-portion-two-players)

A [network test](../server/tests/kites_end.rs) confirms that a player can get the bell to strike in still air with only movement and two presses of Use. The other client gets the same time for the strike. The test also succeeded in three new test worlds. No one needs to choose a people or use an element. Try this with a new player without guidance. Note what the player tries first. Ask afterwards, “What is it that breathes here, and how did you notice?”

## Technical choices

* GDScript places repeated details with MultiMesh. Simple folded leaves replace rectangles in the air. The current has vertex displacement. Tree crowns and grass move in the wind field. Bronze, stone and cloth respond differently to light. The game combines PBR materials and stylised shaders of its own. A full set of texture maps and detail displacement for all surfaces remains.
* The day's sun, sky, haze, shadow colour, saturation and contrast follow the time. Glowing materials and local light sources are used in selected places. The optional motion blur is based on camera and speed, has no individual velocity buffer for each object and starts switched off. See [later graphics tests and film sequences](SENARE.md).
* An early separate Mac measurement in the village with shadows, 60 frame intervals after warm-up, gave 18.0 ms median and 27.1 ms p95. A repeat gave 16.7 and 27.5 ms. The measurement refers to the time between fully drawn frames. The value in the network panel refers only to the time in the client's Rust step. Compare again after the lighter leaves and tighter visibility volumes. No performance requirements are approved by these samples.
* Codex and Claude Code collaborated on the code. Opus 5.6 worked on the grass, ground materials and wind grating, among other things. The code review also led to corrections of climbing, harvesting between height levels and the check of the landings. The original models were checked in Godot. Blender and Sculta were not run. No film sequence or new music model is needed to play.

## Historical test journal on Mac

The following partial results belong to the stage's different builds. They do not replace [GOAL](GOAL.md). The full check from a clean clone with `tools/verify.sh` has not been run.

| Requirement | Outcome and remaining tests |
|---|---|
| A | `cargo test --frozen --release --workspace` passed 74 core tests, 10 client tests, 42 server tests and 4 network tests with two clients. The latter test two ways to get the bell to strike, a puddle that two want to share and how two players can create and move steam. Full chemistry coverage needs review. |
| B | [The delivered version](stage2/mac-resa-4ffa8a1.txt) reached the end after 461 seconds with `genomspelning tempo=4`. A new character cleared The Bellfoundry and four pillars, chopped wood, forged, opened the Gap and freed The First Breath. [cd4a1c3](stage2/mac-resa-cd4a1c3.txt), [9b2f36f](stage2/mac-resa-9b2f36f.txt) and [ec378e0](stage2/mac-resa-ec378e0.txt) also reached the end. The Mac tests were run with a local server in isolated profiles without a graphics window. The network was not switched off at system level. |
| C | 31 code matches reviewed, no unknown limits. Character 100,001 created. A complete review of the whole protocol remains. |
| D | In a 35-second test, four world processes ran 1,100 simultaneous robot players without dropped steps. The median was 252 living participants near the battle site. See the [load tests](STAGE2_LOAD.md) for limits and failed runs. |
| E | After five process interruptions during play and trade, 600 of 600 bags matched the ledger. At the lowest, 425 of 600 were connected. The longest silence was 2.545 seconds. |
| F | All 14 combinations in the group matrix and two extra with companions passed the [network tests](STAGE2_SIM.md). A graphical journey was also completed before the change of tools. It passed 20 of 20 checks with automatic inputs and double game speed. Drawing was paused between images during long movements. |
| G–H | Checks of grip, position and state have been added. The overall requirements for all MMO systems and manipulated clients are open. |
| I | The language test found 376 texts and 53 names in Swedish and English without errors in the checked keys. The gameplay test covers button events, focus and scaling. Physical controller, text-to-speech and human language review remain. |
| J | Local universal package with client, extension and server. 26 Python tests for the packaging and the test tool. Check of the structure and the local signature after unpacking. The test machine is Apple Silicon. No new run test on Windows, Linux, Intel Mac or Steam. |
| K–Q | No approved human test. First we need to see whether a new player chooses both to stay on the island and to leave it without instructions. |

## Continue here

1. Test landings and safe ways back on the five remaining islands. Follow up on the silhouette of the cliffs, the water and the difference in level by the bell. Compare the empty hand, the joint of the bellows, the water in the bottle and the embers in the tongs in a new graphical run of `lek`. Check the entrance camera, clear view of friends and brakes, health bars behind walls, particle size and gameplay hints. Compare the same view with both keyboard and controller. Measure frame times during travel, not just when standing still.
2. Travel to Leth with a load and two simultaneous human players. Test a purchase at the same moment as the seller withdraws the listing. Test Pibble's way past obstacles, a foreign object in the line, wind that moves steam and the consequences of an extinguished oven. Compare with EC-01–03.
3. Preserve no shortcuts to approval. Review safe ways back, more players and saved worlds before the coast test is connected to the living map.
