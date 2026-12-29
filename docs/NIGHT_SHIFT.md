# Veyr · continuation notes

29 December 2026 · [Milestones](ETAPPER.md) · [Current evidence](STAGE2_ACCEPTANCE.md) · [Desktop tests](../tools/desktop/README.md)

Work on `development/veyr-stage-2` only. Fetch the tip before starting, preserve other changes and use a normal fast-forward push. The [reference study](REFERENCE_STUDY.md) covers the 397 images on `docs/wow-botw-spatial-references` at `ab71ded` and the follow-up at `c334cd7`. Check for new revisions. Use the images for composition only. Keep the game original.

The current overnight session uses command-line tools and headless tests only. Leave desktop apps alone. No external costs, release, store changes or merges to main. Work in English. A traveller uses tools and the physics of the world. The pressure cycle belongs to Veyr.

## World rebuild · 29 December 2026

[Pass 09](WORLD_REBUILD_PASS_09.md) covers the current local universal Mac build at `a7ba2b9`. The output is `Veyr-Stage-2-The-Orange-Line-macOS.zip`. Match SHA-256 `4bdc205b3c71a38762b5fcb6d9b98c110652726512b73bec45fecb217ba18749` before using its results. The four old queue logs still require an exclusive check before any new world test. Keep older results attached to their own builds.

[Pass 07](WORLD_REBUILD_PASS_07.md) records the previous Mac ZIP at `a362cfd`, headless journeys, the source-only chart and cloth follow-up at `2fbca04` and the next checks. The complete four-pillar run passed on this ZIP in 880.1 wall seconds at 4×, ending with four hearts after The Last Exhalation. The night 31–34 status files remained stale. No matching queue process held the lock when the new runs started. Keep those older archive results separate. Check the logs and exclusive lock again before any world launch. Prefer a temporary checkout outside synchronised Documents because macOS offloaded the old Git pack and toolchain.

## Morning handover · 29 December 2026

**Mac.** The most recent recorded four-pillar journey remains Crucible, archive 31 at `40efa05`, 995.2 seconds at 4× speed, no falls observed by that pilot. The Crucible route also passed. Keep the two separate mill and harbour failures open. First Landings, archive 33, passed signature, payload and headless menu checks. All four Mac status logs were inaccessible from Linux. No world started, no archive changed and no new Mac verdict. Inspect the [queues and individual logs](#handover-at-2315-stockholm-time) before the pending market return rehearsal. Check the three corrected routes on 34 before repeating anything.

**Source after `61c1e06`.** [Reading the wing](STAGE2_ISLES.md#reading-the-wing) separates the local updraught from actual climb. The existing native air query refreshes after 100 ms or 0.75 m of travel. The brass wing uses vertical speed each draw. Try a tired glide, a dive and the moment after leaving the column. No changes to physics, saves, party rules or map markers.

Reference branches unchanged. Reviewed [Z145](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/botw/Z145.webp) at `c334cd7` for the clear gap between slopes. At `61c1e06`, [C2](https://github.com/Jtensetti/breating-in-the-open/blob/61c1e067d99fe75ad68a204f03988d452a783f9a/docs/plates/C2.webp) suggested a pin at the centre of a folded wing. The earlier [fire crossing](https://github.com/Jtensetti/breating-in-the-open/blob/61c1e067d99fe75ad68a204f03988d452a783f9a/docs/stage2/fire-crossing.png) puts a landing directly under the traveller against bright cloud. Kept the landing clear and edged the folds in ink. No new rendered images.

- Linux Godot 4.8, isolated source checkout with stub audio and synthetic readings. `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 5000 res://prov/draught.tscn` passed 1,071 checks, including 80–160% at three canvas sizes, visibility, refresh, control bindings and exhausted descent. Two initial overlap failures at 160% led to moving both instruments above the material hint. Explicitly typing the material flag fixed a HUD parse failure. Substituting strong air for climb in a scratch copy failed 264 checks. Restored source passed again.
- Same command and frame limit for `crew_gate` 2,825, `arrivals` 2,492, `people` 53 and the temporary route fixture with 30,800 ordered pairs and stress. At 300 frames `party` passed 1,955 and `bridge_sight` 196 with a stand-in view. At 12,000 frames `neighbours` passed 10,515 with the source-derived catalogue. No native world or peer session.
- The copy check caught a missing second jump binding. Restored both in the hold instruction. `python3 -B tools/textprov.py` passed 531 labels, 57 name pairs, 31 jobs and 176 island stories on this subset. `python3 -B -m unittest discover -s tools/desktop` passed 64.
- Next on a fresh native build after queue review, compare the gauge against the pressure change at the east grate, then the steady hearth at Reedwake. Check readability against cloud, the action prompt and smoke, plus frame times during flight. Native integration, rendered appearance and Mac performance remain unverified.

## Cloud follow-up · 29 December, 05:35 Stockholm time

[Across the gap](STAGE2_ISLES.md#across-the-gap) follows `1144aeb`. Workers describe adjacent landings, their crafts and offers. Hollis and the five neighbours give ten short accounts of five shared crossings. Only **Mark on compass** changes the bearing. The local trade follows inventory changes. No server, save, flight or collision changes.

Reference heads unchanged. Studied [W035](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W035.jpg) at `c334cd7` for the bridge narrowing between clear approaches. At `1144aeb`, [A4](https://github.com/Jtensetti/breating-in-the-open/blob/1144aeb5cd28876a56c0416b4cb11c9228a26d14/docs/plates/A4.webp) suggested the fork around the red north mark. [Hollis](https://github.com/Jtensetti/breating-in-the-open/blob/1144aeb5cd28876a56c0416b4cb11c9228a26d14/docs/stage2/hollis.png) showed why to keep the conversation on the right and the brook visible on the left. The two-tone kite recurs on a low brass dial spanning four planks.

- Godot 4.8 Linux, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 12000 res://prov/neighbours.tscn` passed 10,515 checks. Tested all 368 directed crossings at 1280 × 720 and 160%, Hollis at 80/100/140/160%, a controller return from Beck, inventory changes and optional bearings. Isolated checkout with stub audio, recorded commands and a substitute for the native catalogue built from the branch's routes, island books, material and barter tables. The first compile failed on an inferred dial angle. An explicit float fixed it.
- Same command with `--quit-after 300 res://prov/bridge_sight.tscn` passed 196 checks on the actual brook geometry with a native view stand-in. The stand-in exposed a type inference failure on the brook state. Declared its dictionary type. One 173-triangle surface, 48 m range, no shadow. Raising the dial 90 mm in a temporary copy failed four contact checks. The unchanged original passed again.
- At 5,000 frames, `crew_gate` passed 2,825, `arrivals` 2,492, `people` 53 and the temporary `route` fixture all 30,800 ordered pairs and stress. At 300 frames `party` passed 1,955. `python3 -B tools/textprov.py` passed on the source subset with 531 labels, 57 name pairs, 31 jobs and 176 island stories. `python3 -B -m unittest discover -s tools/desktop` passed 64. No Rust or live multiplayer result.
- All four Mac logs unavailable. No world started or package changed. Keep the 31 failures separate. Check queues 31–34 before the pending 32 → 34 → 32 rehearsal. On a new build run both scenes with the native extension, check the dial in rain and at distance for glare and flicker, then follow Hollis to Beck and return. Native input, visual quality and frame cost remain unverified.

## Cloud follow-up · 29 December, 04:50 Stockholm time

[Choosing a crew](STAGE2_SIM.md#choosing-a-crew) follows `79dced3`. Nine gates now accept smaller companion requests. Two offer optional illustrated notes. Nella keeps both the village news and the loaf reply. Existing defaults, server rules, saves and protocol are unchanged.

Reference heads unchanged. Studied [W015](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W015.jpg) at `c334cd7` for the clear centre between paired landmarks. [K1](https://github.com/Jtensetti/breating-in-the-open/blob/79dced3fa9efd2b2e2206399f5b1de3a7669d7e9/docs/plates/K1.webp) and [L1](https://github.com/Jtensetti/breating-in-the-open/blob/79dced3fa9efd2b2e2206399f5b1de3a7669d7e9/docs/plates/L1.webp) at `79dced3` informed the brass wheel rims and paired tension lines. Original diagrams show the cart side-on and the four hatch centres in their actual 3:1 arrangement.

- Linux Godot 4.8, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 5000 res://prov/crew_gate.tscn` passed 2,825 checks. Isolated source subset, real menus and fonts, stub audio, synthetic keyboard and pad events, recorded commands. Covered all limits, three delivery states and 80–160% text across 1280 × 720, 1720 × 720 and 1280 × 960. The first run failed 219 checks with cascading errors when Right missed the picker. A later return test failed twice. Explicit focus neighbours fixed both paths. Two device checks failed. Refreshing hints on display fixed rebinding. The headless input map lacked pad confirm and cancel. A fallback supplies A/B only when both lack pad buttons. Holding Back blocks gameplay input through release. A separate temporary `res://prov/layout.tscn` probe at 300 frames preserved reversed bindings.
- Same 5,000-frame command for `arrivals` (2,492), `people` (53) and the temporary `route` fixture (30,800 ordered pairs and stress test). At 300 frames `party` passed 1,955 checks. `python3 -B tools/textprov.py` initially lacked `server/src/innehall/roads.rs`. After fetching the missing source inputs it passed with 516 labels, 57 name pairs, 31 jobs and 176 island stories. `python3 -B -m unittest discover -s tools/desktop` passed 64 tests. No Rust suite or rendered frame.
- Mac logs 31–34 unavailable. No worlds started or packages changed. Keep the 31 failures separate, check all queues before the 32 → 34 → 32 rehearsal. In a later build, check a physical pad and 160% popup clearance. Enter with two companions, observe a second crew's delivery while reading and rejoin without adding helpers. Live entry, visual quality and Mac results remain open.

## Cloud follow-up · 29 December, 04:37 Stockholm time

[First arrival](STAGE2_HOMES.md#reading-the-pennants) follows `a721928`. Reference heads unchanged. Studied W022 at `c334cd7`, C1 and the earlier Appearance frame at `a721928`. The main menu shows the selected place. The selector adds a local rumour and an original pennant for each start. Offline, host and join now reject common name errors before launch and keep long input editable. No changes to the protocol, choices on the server or saved positions.

- Linux Godot 4.8, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 5000 res://prov/arrivals.tscn` passed 2,492 assertions. Real menus, fonts and keyboard input in an isolated source subset with stub audio, capsule preview and recorded launch calls. Tested five starts at 1280 × 720, 1720 × 720 and 1280 × 960 at 80%, 100%, 140% and 160%. The first pilot assumed Home reset a reopened popup and failed 111 assertions. It now checks the previous selection and navigates from there. Two further checks exposed Return ending editing on rejection. Keeping the field editable fixed Backspace and single resubmission.
- Same command with `res://prov/people.tscn` passed 53 checks. The temporary `res://prov/route.tscn` chart fixture passed all 30,800 ordered pairs and the destination stress test. Targeted `textprov` table, client keys, jobs and stories covered 506 labels, 31 jobs and 176 island stories after registering the missing arrival placeholder. `python3 -B -m unittest discover -s tools/desktop` passed 64. Full text and Rust suites remain open.
- All four Mac logs were unavailable. No worlds started or packages changed. Check 31–34 before the pending 32 → 34 → 32 rehearsal. In a new build, inspect the pennants, traveller size and native popup at 160%, try a corrected name, then return to a saved traveller with another home selected. No rendered, native or Mac result for this change.

## Cloud follow-up · 29 December, 03:40 Stockholm time

[Leth’s two winches](REFERENCE_STUDY.md#two-winches-at-leth) follow `be557f0`. The two reference branches still point to `c334cd7` and `7984034`. Studied W041 and Veyr J1, linked in the study. The cranes now carry a water pan and a slung pallet on separate beats of the world clock. Reduced motion parks them. No collision, market, job or save changes.

- Godot 4.8 Linux, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 300 res://prov/hoists.tscn` passed 84 checks. Used the district script and real procedural meshes in a temporary subset with a flat Leth apron, stand-ins for the native class and audio, and no prop imports. The first test reversed the cylinder ends and failed twice. Corrected the endpoint order. The ray test needed an explicit float type. A deliberate 0.41 m gap in a temporary copy failed both attachment and clearance. The clean rerun passed. A separate district fixture seeded at 570950 returned the same post-Leth generator state before and after the change. `python3 -B -m unittest discover -s tools/desktop` passed 64 tests.
- All four Mac logs were unavailable. No world started and no package changed. Keep the 31–34 results separate and check the queues before the pending 32 → 34 → 32 rehearsal. Next inspect both approaches in the native client, check the turning spokes and shadows against J1 and measure the cost of the eight moving MultiMeshes. No graphical, Mac, Rust or full journey result for this change.

## Cloud follow-up · 29 December, 02:40 Stockholm time

[Reading the party](STAGE2_SIM.md#reading-the-party) builds on `a61936c`. Full raids use two columns. Each gauge reuses the current nearby nameplates and clears on a missing reading. Short companion replies leave room for the whistle and group messages. No server, save or combat changes.

Reference heads unchanged. Studied [Z266](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/botw/Z266.webp) at `c334cd7` for the open approach between trees and stone and [the Bellfoundry gate](https://github.com/Jtensetti/breating-in-the-open/blob/a61936cbf274831847f8a00c8acdb855b8499a47/docs/stage2/foundry_372.png) at `a61936c` for Veyr’s pressure dial and central prompt. Kept the roster within the left 34% and used brass rims and still ivory pennants.

- Godot 4.8 Linux, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 300 res://prov/party.tscn` passed 1,955 assertions in an isolated source subset with the real HUD, fonts, synthetic party and stub audio. At 1280 × 720, 1720 × 720 and 1280 × 960 with 80%, 100%, 140% and 160% text, four short calls fit beside each of five replies in a simulated party of 16. The first run lost the fourth call at 720p and 160%. Sized replies to the text. Similar names then collided twice during abbreviation. Preserved distinguishing letters and added a roster number for remaining ties.
- `godot --headless --audio-driver Dummy res://prov/people.tscn` passed 53 checks. `python3 -B -m unittest discover -s tools/desktop` passed 64. Targeted `textprov` table, client key, job and story checks covered 496 labels, 31 jobs and 176 island stories. Full text and Rust suites remain open.
- All four Mac logs were unavailable. No world started or package changed. Check queues 31–34 before the pending 32 → 34 → 32 rehearsal. On a later build, check the native readings with an unpledged player and a crowded crew at the Bellfoundry, including distance, falls and return. Verify contrast, prompt clearance and frame times on Mac. Headless checks establish no visual or live multiplayer result.

## Cloud follow-up · 29 December, 01:42 Stockholm time

[Planning a crossing](ATLAS.md#planning-a-crossing) follows the journal change at `c908335`. The Isles chart uses the 184 public links, the mapped shore and a height check. It keeps the chosen bearing, including a stall away from an island centre. **Fit route** frames the shores. No flight physics, saves, quest flags or Mac packages changed.

Reference heads unchanged. Studied [Z145](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/botw/Z145.webp) at `c334cd7` for the clear gap between foreground and distant silhouettes, and [Veyr’s sky chart](https://github.com/Jtensetti/breating-in-the-open/blob/c90833537990e6da1728013b490d0afcd66355f8/docs/stage2/sky-atlas.png) at `c908335` for its gold stitches and lift marks. A solid copper thread with a dark edge passes beneath the banks, leaving the lift symbols on top.

- Godot 4.8 Linux, `godot --headless --audio-driver Dummy --fixed-fps 60 --quit-after 5000 res://prov/route.tscn` in a temporary fixture. The [Isles tests](../spel/prov/atlas.gd) used the real menus, input, fonts and chart with source-derived centres, shores, links, names and trades. Terrain texture, vent positions, audio and native client were stand-ins. Passed at 1280 × 720, 1720 × 720 and 1280 × 960 at 80%, 100%, 140% and 160%. The fixture also selected all 175 other destinations from Kite’s End at 160% and switched to Coast and back. All 30,800 directed pairs used charted links, framed each stop and matched an independent Python Dijkstra distance within 0.01 m. These are chart checks, not flight tests.
- First run lost the focused island after the description wrapped, failing clear and legend restoration in all 12 layouts. The list now keeps focus in view on resize. Corrected the framing expectation from the 320 m minimum to 366.56 m including both shores and margins. Also fixed a fixture root mismatch and an inferred boolean type in the test. The separate headless `res://prov/people.tscn` passed 53 checks. `python3 -B -m unittest discover -s tools/desktop` passed 64. Targeted `textprov` table, client key, job and story checks covered 496 labels, 31 jobs and 176 island stories. Full text and Rust suites remain open.
- All four Mac logs were unavailable. No world started. Keep the queues and rollback rehearsal below separate. Next run `godot --headless --path spel res://prov/atlas.tscn` with the native extension in isolation. Inspect the copper line at a crowded junction and the longest zoom, then try Kite’s End → Dumpling → Little Kettle in wind. No graphical or Mac result for this change yet.

## Cloud follow-up · 29 December, 00:39 Stockholm time

[People I’ve met](ATLAS.md#finding-someone-again) builds on `1b57533`. The journal reads personal meetings separately from shared lights. A declined or dropped job leaves a way back. Only **Find** sets a bearing. No new save fields, network commands or changes to archives 31–34.

Reference heads unchanged. Reviewed [W035](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W035.jpg) for the crossing as a landmark and [Iven’s stall](https://github.com/Jtensetti/breating-in-the-open/blob/1b57533a4bcc75569c67442692f3877dd129001a/docs/stage2/iven-pike.png) for the teal hood and brass cage. Iven’s bridge clue sits beside a new drawn signal lamp. The lit lamp gains a flame and a line of text.

- Godot 4.8 Linux, `godot --headless --audio-driver Dummy --path spel res://prov/people.tscn` passed 53/53 in an isolated source subset with the real menu, fonts and input pilot, fixture job records and stub audio. The standalone script check lacked autoloads. The pilot also needed an audio stub for the native class. The first test compared an integer to JSON’s float inside an array. The exact height remains 330 m. A reverse focus jump failed at 160% text until the entry alone controlled scrolling.
- A separate temporary layout test used all 31 names and replies from `uppdrag.rs`, synthetic port labels, both completion states and both scroll directions at 1280 × 720 and 160% text. All 124 rows fit. The `textprov` table, client key and job checks covered 492 labels and 31 jobs in this subset. `python3 -B -m unittest discover -s tools/desktop` passed 64 tests. The full text and Rust suites remain unverified.
- Mac status logs 31–34 unavailable. No worlds started. Check the four queues below first. Keep the 32 → 34 → 32 rehearsal pending. On a later build, decline Iven’s offer, relaunch, find him from another layer and check a second character after lighting the lamp. Verify the lamp, text and focus visually on Mac. Headless layout checks cannot establish legibility.

## Cloud follow-up · 28 December, 23:47 Stockholm time

The [Leth return rehearsal](../tools/desktop/README.md#return-to-the-earlier-build) now compares jobs, discoveries, allegiance and shared signal lamps. The optional rollback takes a second fresh copy of the original closed sale. No changes to the game, live profiles or active queues. The queued 31 → 32 test uses its original audit and cannot establish the new checks.

`python3 -B -m unittest discover -s tools/desktop` passed 64 tests on the Linux source subset at `b82da80` plus this change. The first audit fixtures lacked lamp and journal data. Added those fields and rejection cases. Seven archive tests initially lacked their source documents in this checkout and passed after the signed-package inputs were fetched. A simulated schema change stayed in the upgraded home. Removing the buyer’s trade memory stopped the test. Those two checks used SQLite files and a stand-in launcher.

Once all four Mac queues finish, run the documented 32 → 34 → 32 command in isolation. Record both digests, the original 27 checks, four separate six-check returns and both final receipts. The old client must open only the original snapshot restored into a separate home. This is one local profile with two characters. Two-account hosted recovery, an interrupted real upgrade and the graphical pass from the note below are still open.

## Cloud follow-up · 28 December, 23:43 Stockholm time

The [cold pour](REFERENCE_STUDY.md#read-the-run-from-either-side) is a source change after archive 34. Reference heads remain `c334cd7` and `7984034`. Rechecked W026 and Veyr’s 208 m frame. The Mac logs are unavailable from this checkout. No world started and no Mac package changed. Keep the four queues below separate.

- `python3 -B -m unittest discover -s tools/desktop -p test_survey_camera.py` passed seven tests. An initial synthetic expectation missed 225 clipped samples at Z = 741 m. That case stays in the test alongside the fully framed case at 746 m.
- `survey_camera.py --pour` validated both 20-pose recordings. `tools/pour_probe.py` passed the 1,600 × 256 offscreen material check and rejected a widened test copy. Godot 4.8 headless loaded the terrain shader and the extracted startup binding against three fixture coordinates. The axis ended at the bell, 49.649 m from the mould. No full client or Rust suite ran here.
- Next verify the real client binds those uniforms and inspect the road at 208 m outbound and 256 m on return. Check moving highlights in rain and compare frame times on the same hardware. The queue results and graphical evidence remain outstanding.

## Handover at 23:15 Stockholm time

[Mac packages and group evidence](stage2/mac-sails-20261228.txt) · [Earlier package results](stage2/mac-routes-20261228.txt)

The first scheduled pass failed to launch. A manual run covered it. The Mac now has four sequential test batches with isolated homes and one shared lock, `../work/night-pass.lock`. The paths are relative to the original Veyr checkout. Read `../work/night31-status.log` through `../work/night34-status.log` and the matching `../work/nightN/*.log` before starting any new worlds. Leave active processes alone. A WAIT or RUN carries no verdict. A FINISHED line can list failures. If a batch stops, inspect its last log and check the matching process before repeating just the missing runs. Keep each result with its original SHA256.

| Build | Status at this handover | What to check next |
|---|---|---|
| 31 · `40efa05` | Running since 22:35. Passed client, crew, restore, full journey, Crucible, home villages, Leth, fire and pace. Mill exit and east bank checks failed. | Check south, revisit, coast, work, western flight, hearth and north. |
| 32 · `7741793` | Waiting for the first 18 tests. | Check client, crew, restored market from 31, 16 party configurations at 100 ms and 2% loss and a complete journey. |
| 33 · `478cfb1` | Waiting for the 20 tests on 32. The First Landings copy reached its menu headlessly. | Check all 18 tests. This package still has the stale pilot fields. |
| 34 · `a383312` | Waiting for the 18 tests on 33. Only the test pilots changed. | Replay the mill exit, spring crossing and unpledged bridge return using the observed fall counter. |

For a missing single route after the queues finish, replace N and NAME in `python3 -B tools/desktop/prova_macos.py --route NAME build/macos-N/Veyr-Stage-2-macOS.zip`. The local player copies in `../outputs/` are `Veyr-Stage-2-Crucible-macOS.zip` (31) and `Veyr-Stage-2-First-Landings-macOS.zip` (33). Neither is notarised.

- **Stage 2.** The 31 journey ended in 995.2 wall seconds at four times speed, with no falls observed by the pilot. Leth paid the absent seller. Watch for separate failures when repeating the island paths. The old pilots reached their horizontal targets and read a retired field afterwards. The corrected checks still require zero falls. Inspect [the four workplaces](STAGE2_ISLES.md#things-the-workers-kept) from the approaches to the cooking fires.
- **Stage 3.** See [jumping the shock](STAGE2_SIM.md#jumping-the-shock) and [the other raids](STAGE2_SIM.md#reading-the-other-four-raids). The delayed vent acknowledgement fix at `375ce7d` is in 32 and later. Compare eight, sixteen and assisted parties. Record deaths, times, late grip changes and the exact simulation settings. The 33 projection checks cover the surfaces of water, ice and raised walls. The charge cue follows the firing height until the shot is aimed.
- **Stage 4.** Both sails fill downwind. The [quarry passage](REFERENCE_STUDY.md#leave-room-to-meet-at-sawtooth-quarry) has clearance on two tested paths. Keep 28 for comparison. Get actual frames on both roads to the foundry, in rain, in reduced motion and just after passing another traveller. Verify the warnings in a crowd, how the sails sit against the horizon, audio at the alarm and frame times. Do not substitute the mesh checks for this work.
- **Stage 5.** The offline return from archive 12 passed on 29 and 31. The 32 market rehearsal should reopen a closed copy, inspect balances and goods for two names under one local identity and check the alarm after a return. A true two-account session, rollback, private hosting, Intel and the other platforms remain open. Release readiness and ownership are the provisional scope.

## Reproduction

Use the repository root with its locked Rust toolchain, Godot 4.8 and Python 3. The Mac development workspace also has a toolchain environment in the sibling work folder. Use a fresh clone outside a synchronised folder if files are unavailable. Keep the original working files intact.

```sh
cargo test --frozen --workspace --no-fail-fast -- --test-threads=2
python3 -B tools/textprov.py
python3 -B tools/takprov.py
python3 -B design/boards.py --check
python3 -B -m unittest discover -s tools/desktop
git diff --check
```

The [route gallery](STAGE2_ROADS.md) and [streaming notes](STREAMING.md) identify what needs visual verification. A headless game can demonstrate a completed journey, a conserved balance and the dimensions of a model. It cannot certify composition or frame pacing. Add the next result here with its revision and the next unresolved question.
