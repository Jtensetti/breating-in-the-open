# Stage 2 review · 29 December 2026

[Play on Mac](STAGE2.md) · [Road and camera study](STAGE2_ROADS.md) · [Package results and group runs](stage2/mac-routes-20261228.txt)

The [nine milestones](ETAPPER.md) describe the first playable region. The player can set out from five places, leave without a job, solve problems before meeting the people who raised them and revisit a changed world. The same simulation runs locally and on the host. This review covers the regional build. It leaves the encounter depth of Stage 3, the visual target of Stage 4 and [release qualification](GOAL.md) open.

### Development build · Three pulls

[White Wool](WORLD_REBUILD_PASS_14.md) at `6d03368` adds a discovery that crosses all three layers. The [four packaged runs](stage2/white-wool) cover the four homes, optional work, the first rescue stop and movement on foot. The first sprint exceeded tolerance. Both follow-ups passed. The [route review](stage2/white-wool/review.txt) keeps the missing journeys and human observations visible. The earlier regional candidate remains available for comparison.

### Current Mac candidate

[The twelve sea gates](WORLD_REBUILD_PASS_12.md) at `0486f34` couples the [twelve surveyed yards](stage2/ward-atlas.svg) to local trades, livestock, cargo and patrols. The [Mac record](stage2/mac-sea-gates-20261229.txt) covers the universal ZIP, signature, four village starts (39/39), island trade and indoor restart (9/9), the wing crossing (4/4) and independent school discoveries (6/6). The [complete journey](stage2/sea-gates/genomspelning.txt) crossed all four pillars, returned to the smithy, entered the Underfold and cleared The Last Exhalation with four hearts left in 913.9 wall seconds at 4×. Ten hosted tests passed with the packaged server, including restoration of a swimmer at Rose Salt and a traveller on the former salt flat at Last Shade. Both old servers could reopen their untouched originals.

The [route register](../tools/desktop/README.md#check-one-regional-candidate) checks each journey against this ZIP. Older runs below provide context for the individual milestones. The rendered comparison, unprompted exploration and frame timings still need a session in the graphical client.

### Earlier candidate · The First Windfall

[The First Windfall](WORLD_REBUILD_PASS_11.md) at `d911d52` passed the universal archive and local signature checks. [Headless runs](stage2/mac-windfall-20261229.txt) passed for the four starts (39/39), island trade and indoor restart (9/9), flight and spring bridge (4/4) and school discovery (6/6). The host replicated Hettie’s repair to two travellers and preserved the single payment through a restart. The previous server reopened a swimming save after the new host had upgraded a copy at Rose Salt. The Inkwell trade and restore passed with two profiles. Separate physics tests crossed the twelve [strait islands](stage2/inner-strait.png) from both sides, followed the high loop at Bellwether Downs and retraced all three Silent Span roads.

### Earlier candidate · From spring to sea

[From spring to sea](WORLD_REBUILD_PASS_10.md) at `8d70bba` passed the universal archive structure and signature checks. [Recorded routes](stage2/mac-spring-20261229.txt) passed for the four village starts (39/39), the harbour flight and spring bridge (4/4) and the island mill trade, indoor reload and exit (9/9). Separate Rust simulations covered eight complete swims, dry routes along one bank of each stream, twelve new approaches on foot with mounted returns and all 96 new thresholds. The packaged harbour route visits a sky bridge. Review the Reach crossings in a rendered client, measure frame pacing and repeat the four-pillar journey before carrying forward the previous verdict.

### Earlier candidate · The orange line

[The orange line](WORLD_REBUILD_PASS_09.md) at `a7ba2b9` includes the school rail and freight chart from `2fbca04` and both paths at the Buried Mill. The universal archive passed signature and startup resource checks. The [headless Mac playthrough](stage2/mac-orange-line-20261229.txt) passed all four pillars and The Last Exhalation in 927.1 seconds at 4×, with four hearts left. Separate checks passed for the island trade and indoor return (9/9), school (6/6) and harbour flight (4/4). The Buried Mill's two paths passed in the Rust server simulation. The island trade visits a different mill. The packaged server also passed the [two-profile trade and restore](WORLD_REBUILD_PASS_09.md#two-independent-profiles-on-the-packaged-server). The new and previous Mac clients both passed the separate Leth market recovery from the same closed sale. Rendered review and frame timings for this build remain open.

### Earlier candidate · One Chair Too Many

[One Chair Too Many](WORLD_REBUILD_PASS_07.md) at `a362cfd` is a local universal development ZIP. The headless Mac client passed the six school checks and all nine return-flight checks. The complete four-pillar run passed on this ZIP in 880.1 wall seconds at 4×, ending with four hearts after The Last Exhalation.

The subsequent source revision `2fbca04` adds the cloth roll call and freight directions, corrects the school’s location in the story and keeps the central dial hidden at other shafts. Its geometry, chart and dialogue fixtures passed. The new build includes these changes. Their rendered appearance is still unverified.

### Earlier candidate history · 28 December

Archive 33, source `478cfb1`, passed the signature, payload and headless menu checks. It adds [island workplaces](STAGE2_ISLES.md#things-the-workers-kept) and [surface-aware raid warnings](STAGE2_SIM.md#reading-the-other-four-raids). The source checks exercised 108 core and 63 client tests. Its own gameplay batch is pending. The archive 31 mill and harbour tests both failed on their last checks. The pilots still read the old fall counter in three places, including the return to the bridge. All three are corrected at `a383312` for a separate test build. Keep the failed results until the corrected pilots complete their own routes. No game rules changed.

Archive 31, source `40efa05`, includes the revised companion jump. It passed the client, foundry crew, restored old world, four villages and Crucible routes. It also passed the Leth, fire and movement routes. Its complete journey took 995.2 wall seconds at four times speed, with no falls observed by the pilot. The macOS export of archive 32 at `7741793` passed signature and payload checks. Its additional delivery, vent and market return tests are separate. The [package report](stage2/mac-sails-20261228.txt) separates results by build and lists the group trials separately. Archive 30 corrects the wind on the foundry roof and passed 1,205 client checks plus 11 checks with the four workers on the road. The unpledged traveller reached the yard without accepting a job. Archive 29 completed the village, tools, Crucible, Leth and old-world tests in isolation. [The camera study](REFERENCE_STUDY.md) shows why the abandoned mould is easy to miss. The new sails, the broken rim on the shoulder and the pressure warnings still need a graphical pass.

### Prior graphical build

Archive 28, source `46b29a9`, includes the worn approaches to all three clues. It passed the full four-pillar journey in 1,135.3 wall seconds at four times speed, with five falls and recoveries. It also passed the 69 expedition checks and the five checks for reopening a world from archive 12. The previous archive passed all 1,345 primary checks. During concurrent suites on archive 28 the client missed the bellows response, Reedle’s gauge did not register a spent charge and the Leth run stalled on return from the lift. The isolated client, village and Leth tests passed on the same ZIP, accounting for all 1,345 primary checks across several runs. Three further client runs each passed 1,205 checks. The concurrent Leth run hit its 1,800 second limit. The earlier failures remain unexplained.

## Evidence across builds

| Milestone | Evidence and limits |
|---|---|
| 1 · Four home villages | [Appearance and village work](STAGE2_HOMES.md) exercised all four local trades in addition to the neutral start. New arrivals stayed unpledged. Steam softened bread, bellows moved steam through a net, wet runners froze and vapour condensed in a gauge. Changing the birthplace selection left the returning traveller in place. |
| 2 · A detour worth taking | On the [southern route](STAGE2_HOMES.md#a-reason-to-keep-flying), the traveller left the trunk route, inspected both Breadboard and Briar Hook, and returned to Joby for payment after 14 flights. [Discovery tests](../karna/src/uppdrag.rs) reject high flyovers and accept earlier finds, including June’s alternative testimony. The [lost casting](STAGE2_ROADS.md) has no journal entry. |
| 3 · Larger playable map | [On-foot tests](STAGE2_DISTANCE.md) covered four crossings and a 44,335 m circuit of twelve harbours and their 24 branches. In archive 28 the 5,628 m route to Ladles and back to Greasewater restored both positions exactly. Peaks were 378 terrain tiles, 87 client collision chunks, 36 active server cells and 265 server collision chunks. The map is finite. |
| 4 · Several sky routes | [Twelve return journeys](../karna/src/varld/skargard/journeys.rs) kept the traveller, stamina and clock continuous across 542 legs. A deliberate miss at The Rookery led to Salt Lantern and onward. [Island surveys](STAGE2_ISLES.md) cover ridges, springs, workshops and 710 walk-in buildings. The fire crossing from Reedwake ended clear of the lift and the traveller returned to the bridge. Coastal façades still have closed doors. |
| 5 · People with their own reasons | [47 contacts](../karna/src/uppdrag.rs) offer deliveries, inspections, introductions, riding, trading, climbing and material changes across villages, islands and harbours. The market visitor listened, left, traded and reopened indoors with the goods and no job or bearing. Only a subset of the catalogue had live conversation tests. The 176 island accounts share 16 kinds of workplace. [Four early landings](STAGE2_ISLES.md#things-the-workers-kept) have their own physical evidence. Check the latest versions in a rendered flight. |
| 6 · Quests that follow the world | [Two live clients](../server/tests/wayside.rs) tested water gathered before meeting Iven, two active jobs, a lost receipt, automatic reconnection and restart. Iven took one berry and paid six Breeze exactly once. A pre-journal character kept two jobs. The [English journal](../klient/src/arbete.rs) retained discoveries after withdrawal and offered directions on request. Joby’s network fixture skips flights between restarts. |
| 7 · The first region | Complete runs in archives 28 and 31 reached Old Kettle, The Bellfoundry and Mount Orrek’s Crucible, forged and equipped gear, entered The Underfold and cleared The Last Exhalation. The earlier traveller recovered after five falls. The later one had no recorded falls. The routes use independent worlds. Separate journeys tested tools, companions, the shaft through all three layers and payment to an absent seller in Leth. |
| 8 · A place to return to | In the [same server test](../server/tests/wayside.rs), Petal arrived after restart, saw Iven’s lamp, earned Timber independently and rang the bell so Perry could finish Mara’s request without flying. Both lamps and the distinct rewards survived another restart. [Two clients](../server/tests/kites_end.rs) also agreed on the stone and strike time. |
| 9 · Game feel on Mac | The unpacked game ran from character selection through complete outings with scripted controls. Separate graphical samples and two unscripted journeys follow. The graphics still fall short of the painted references. |

### How the evidence was collected

The [earlier island build](stage2/mac-islands-20261228.txt) passed 1,328 primary checks and 69 expedition checks. Archive 21 repeated the primary checks, the five upgrade checks from archive 12 and the full four-pillar journey. Its first southern expedition failed at Tolley on leg seven. Archive 27 passed the full southern journey with all 35 checks. The approach now leaves room to flare. Both early archives predate the latest travel speeds, road crews and delayed meal receipts.

The Mac archive tests use fresh local profiles, real client inputs, a local server and the headless renderer. They test game behaviour. The camera runs use the graphical renderer and independent saves. The [standing eye survey](../klient/src/sightlines.rs) tests terrain and the gate geometry without rendering the world.

## Two outings without directions

These were fresh development worlds. The operator chose ordinary network inputs step by step from live terminal reports, without a route script or compass bearing. These observations concern choices and consequences. The camera evidence comes from separate Godot runs.

**AlbaTrail.** Pibble carrying a pale stone drew attention to the water. A heavy stone from the bank went on the line where the interaction changed near the clapper. The bell struck before the bellows were used and again on departure. Following Orla’s side towards the mill led to a Copperjaw that moved out of reach twice.

**CorenTrek.** From Hollis the traveller entered the mill, left through the same door and followed the bank to a Copperjaw. The second approach worked. Waiting in the saddle failed to tame it. Riding west towards the brook and stopping did. After dismounting, closing and reopening at the crossing, a whistle brought the mount back three metres west of the traveller.

## Camera and movement

Compare [A4](plates/A4.webp) with the [market](stage2/market-brook.png). The split bell frame carries across the brook, but the path lacks the rise and fork. In the [earlier Pibble close-up](stage2/kit_pibble.png), grass masks the paws that tell the story in [B1](plates/B1.webp). The [fire crossing](stage2/fire-crossing.png) makes the next landing clear while the source of lift is harder to read than in [C2](plates/C2.webp). [Old Kettle](stage2/old-kettle.png) has a distinct copper hearth but little of the working crowd around [D1’s ovens](plates/D1.webp).

The [market stall](stage2/hollis.png) and [mill interior](stage2/mill-inside.png) are two stops on the return visit. The [route study](STAGE2_ROADS.md#from-the-actual-mac-camera) shows how the approach to the Bellfoundry changes as the player walks, including the paired inspection that led to a change in the grass.

| First Kharoven pass | After planting the cinder groves |
|---|---|
| ![Older bare roadside](stage2/kharoven-before.png) | ![Autumn canopy and roadside grazing on the earlier road](stage2/kharoven.png) |

These two older frames compare the same 240 m stop before the construction of the new bend. The [Copperjaw on the old road](stage2/copperjaw.png) shows an earlier encounter.

On Apple A18 Pro, Godot Compatibility, 1280 × 720, quality and view distance 1, the VeyrRound bridge crossing recorded median/95th percentile frame times of **15.6/20.6 ms outward** (328 frames) and **16.9/25.0 ms back** (308). Another graphical run, VeyrSky, reached 33.2 ms at the 95th percentile outward and later missed Reedle’s gauge. The headless village result cannot establish graphical reliability.

The uninterrupted follow-up at the foundry recorded all ten game-loop segments. The window lacked focus at the start. Only 15 intervals between completed draws arrived in the first segment and none in the other nine. The longest interval between game-loop updates was 1,550.6 ms. These measurements cannot establish foreground frame rate. The [raw timing summary](stage2/mac-routes-20261228.txt) separates the two clocks.

## Group controls and failures

The earlier group matrix cleared **16 of 16** automated group runs. Four dungeons had five players each. Each of five raids ran with both eight and sixteen players. The Bellfoundry and Crucible also ran with a lone player accompanied by four and eight companions respectively. The test requested 100 ms delay and 2% packet loss. Actual reported round trips are in the [run table](stage2/mac-routes-20261228.txt). **Both Crucible raid sizes recorded 36 falls**, compared with one in the companion run. After the [jump adjustment](STAGE2_SIM.md#jumping-the-shock), new eight-player runs recorded zero falls twice and sixteen-player runs recorded two and one. The earlier shutter changes still merit investigation. Completion alone tells us little about readability.

Earlier [G-07](GAME_DESIGN.md#g-07--the-next-build-that-can-sink-the-design) [controlled trials](../server/src/robot/g07.rs) changed player inputs only, with 2% simulated packet loss. Times below are seconds.

| Party | Ordinary play | Changed inputs |
|---|---:|---|
| Bellfoundry, five | 83 | Water 118, ice 92. The server confirmed 21 water throws and 23 ice throws in the respective runs. |
| Bellfoundry, one plus four companions | 81 | Water 81, ice 91. Two confirmed throws in each. No companion held a brake. |
| Crucible, eight | 67, six falls | Without bottle 63, four falls, 53 fills blocked, 24 ice throws. |
| Crucible, sixteen | 86, eight falls | Without bottle 79, fourteen falls, 102 fills blocked, 46 ice throws. |

All four coolant variants produced the intended axle state, jammed and recovered with zero falls. Earlier attempts timed out or cleared without demonstrating the change. Both bottle restrictions produced zero water throws. The scoop restriction never blocked an attempt and provides no evidence of adaptation. [Further encounter work](STAGE2_SIM.md) belongs to Stage 3.

**Load remains sensitive to other work.** Archive 20 matched 1,100/1,100 inventories and missed no ticks. With graphical clients and headless flights running, the archive 21 trial missed 80 ticks, recorded a median 119 nearby combatants and matched only 1,095/1,100 inventories despite a passing ledger audit. A separate trial with three workers and five forced replacements matched 600/600 after gaps up to 3,057 ms. The later meal fix covers delayed receipts across worker transfers. The cause of all five discrepancies remains unconfirmed.

With the revised server running on its own, **1,100 clients out of 1,100** stayed connected through the sampled steady interval. The median nearby combat count was 420. The four workers reported zero missed ticks. All 1,100 inventories matched. During five deliberate replacements on three workers, the minimum connected count dipped to 416 of 600. All 600 final inventories matched after recovery. The longest silence was 2,539 ms. These short loopback runs establish a tested workload. The earlier failure under concurrent graphical load remains relevant.

## Continuing from this build

Keep the curved road and the cross-country climb in the same test. Revisit the passes at dusk and in rain before increasing the range of signs or lamps. Follow a herd after the traveller stops. Check how a returning group reads the bell and its brake from different sides. Use the same named places, persistent state and footings when adding the Stage 3 encounters. [Streaming and graphics](STREAMING.md) separates present limits from experiments for later builds.

## Infrastructure follow-up

Stage 2.2 closed on 30 December 2026. Preserve these distinct checks alongside the [route evidence](STAGE2_GEOGRAPHY.md).

* Revisit the passes and hidden mouths in a rendered window with ordinary ground materials, then again with canopy. Measure frame times during crossings. Check whether a new traveller can find the low way back without opening the map.
* Repeat the climb, missed approach and return from Ovenbird at the other nineteen outer island landings.
* Exercise the first opening at Old Survey and sustained arrivals on remote hosts. The 500-client local test starts at working freight lifts and covers an idle minute and a restart.
