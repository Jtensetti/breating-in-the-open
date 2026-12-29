# Pass 09 · The orange line

29 December 2026 · [Game source](https://github.com/Jtensetti/breating-in-the-open/commit/a7ba2b975a9477cfe59f3005587db5d47f2d4217) · [Archive checks](https://github.com/Jtensetti/breating-in-the-open/commit/6628a8c) · [Milestones](ETAPPER.md)

## Three places to visit

**The Inkwell.** Take the freight cage below Ladles. From the lamp road, look for a man with an orange yoke, a forked sounding pole and a coil of line. Orin Plumb's son lost his cap trying to cross the pump road in fog. From the bank, follow the broken wheel towards the orange fish. The shallow shelf bends away from them. One step too far takes you into deep water above the fans.

Swim through the shoal or stand on temporary ice above it. A swimmer can aim a charged ice scoop down near the edge of the shoal, then move inwards on the frozen patch. Firing from a distance earns nothing. Either observation can precede meeting Orin. A traveller can decline, come back and collect either 26 Breeze or two pieces of Frostglass once. The journal keeps the two observations separate. Four corks then mark the ford for everyone. Later visitors can still earn their own pay. The crossing remains open before anyone accepts.

![Orin’s sounding float in four views, rendered by Sculta](stage2/sounder.png)

[Float source](../design/verkstad/Sounder.sculta) · [Game model](../spel/verkstad/Sounder.glb). The plate shows an isolated model. Its fork echoes the prongs on Orin’s pole.

**Old Wick.** Watch the ochre sail on Nell’s tower. Wind along the shaft changes the direction of rotation. Crosswind leaves it still. The fork shows the direction even with reduced motion. The existing amber light remains visible as a separate beacon. The rig reads the wind at the mill and adds no source of lift.

**Salt Hoof.** Follow the road out to Seven Tents. Two spans of reused canvas hang between the permanent market stalls. Watch the seven dye tags respond to the wind. Inland, bring Merle Rust one Timber for a spare pole for *Shade for three*. The Long Awning gains a raised section that someone already standing there can see. Both markets keep the path between the stalls clear. The shades are visual changes and give no heat protection.

## Physical rules and limits

The server checks a live, unmounted traveller in the exterior world, within 4.5 m horizontally of the shoal. It checks swim state below the surface or grounded feet on an actual ice cell. The two notes use previously unused slots 4 and 5 in the existing journal format. The four workshop slots retain their meanings. The shared change uses job 38’s existing beacon mechanism. Underground lamps now sample the cave floor at the foot of the lamp.

The three fan beds share one mesh. Thirty-two fry share a MultiMesh. Their paths separate for nearby swimmers, including a companion, or ice near the shoal. They regroup as the disturbance clears. They carry no inventory, damage or independent ecology simulation. The fish update at most 24 times a second and stop under reduced motion. Near water is more transparent in the depths. Check reflections, the opaque ice edge and visibility from the bank in a rendered run.

| Place | Load | Release | Check on a return visit |
| --- | ---: | ---: | --- |
| Old Wick | 310 m | 345 m | The fork remains legible in calm air. |
| Seven Tents and The Long Awning | 115 m | 137 m | The spare pole follows the current world's repair. |
| The Inkwell | 92 m | 112 m | Watch from Orin's bank while a companion swims. |

## Reference decisions

The supplied photographs and drawings of cream triangular sails led to a curved cloth wheel on one side of the tower. The open desert tents, ropes between village roofs and hanging dyed cloth suggested keeping a clear lane under two spans of canvas. The mint jacket with orange shoulders and a sand-coloured hood informed Orin’s clothing. The shoal uses warm fish against cool, pleated fans. No characters, screenshots or textures were imported from the references.

Reviewed the actual [layer silhouettes](https://github.com/Jtensetti/breating-in-the-open/blob/1ac5c260/docs/art/layers.webp), [A4](https://github.com/Jtensetti/breating-in-the-open/blob/00e6cf18/docs/plates/A4.webp), [W072](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/wow/W072.jpg), [Z244](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/botw/Z244.webp) and [working figures](https://github.com/Jtensetti/breating-in-the-open/blob/79840349/spel/bilder/bok0.webp). The useful details were the open space below overlapping roofs, a single landmark readable above a low skyline and occupational tools recognisable in silhouette.

Codex implemented the changes. Claude Code reported `claude-opus-5-6` for the shoal design consultation. The available Astra model reported `gpt-6.3-astra` without a separate Pro designation. Sculta 0.5.1 produced the original sounding float. The game development CLI was unavailable.

## Mac verification

Apple silicon, Rust 1.101.0, Godot 4.8 stable. The previous toolchain files had been offloaded. An isolated toolchain, local registry, Godot editor and export templates allowed a full rebuild of both Mac architectures. A separate checkout kept the previous packages and the user's game profile intact. The four status files were stale at RUN south, WAIT, WAIT and WAIT. The exclusive queue wrapper checked all four files and verified the only lock holder before each suite. Run just one test world at a time.

| Test | Result | Coverage |
| --- | --- | --- |
| `cargo test --frozen --workspace --no-fail-fast -- --test-threads=1` | 336 passed | 130 core, 7 core integrations, 70 client, 120 server and 9 server integrations. Includes both Buried Mill routes from Greasewater, the dry gallery, the ford and the return swim. |
| Server input and ledger | Included above | A swimmer outside the credit radius used one preloaded scoop charge and moved onto a single 2 m cell. The server recorded only the ice note. Two identities declined, reloaded their saved character rows and collected different rewards. A second hand-in failed. One shared light persisted. |
| Godot `clothworks` | 49 passed | Native atlas and terrain, simulated wind and repair. Minimum rotor clearance 3.077 m, Seven Tents cloth height 6.000 m and Long Awning 6.154 m including the repair. |
| Godot `orange_line` | 8,217 passed | Native terrain, lamp footing, bounds of each fish over sampled poses, simulated disturbance from the bank, still mode, changing worlds and late repair. |
| Godot `people` and `roll_call` | 74 and 9,536 passed | Journal with 39 workers at enlarged scale and Etta's cloth under changes of host state. |
| Python | 67 desktop and 5 text tests passed | Package dependencies, restore and interrupted copies. English copy covered 560 labels, 57 name pairs, 39 jobs and 180 island stories. The limits review classified all 32 sites. |

For the four scenes use the current native library in an imported copy of the project and run `godot --headless --audio-driver Dummy --language en --path PROJECT --quit-after 5000 res://prov/SCENE.tscn`. The dummy renderer does not supply game images or GPU timing. The first two traveller rows in the ledger check share an in-memory server. The separate network run below uses two distinct profiles and an on-disk database.

The archive validator checks the autoload entries for Text, Val and Ljud, compiled script headers and remaps for those services, the main script, HUD and menus. A separate test worker exits abruptly before publishing a snapshot manifest and again before publishing a restored world. Each incomplete directory stays private and intact. Retrying from the unchanged source into a fresh directory succeeds. This covers a lost file copy worker. Loss during an actual server migration remains open.

### Corrections made during verification

The first mixed-source build saw the old core while the client was changing. Rebuilding both slices from the same source resolved it. A float comparison in the existing Buried Mill test did not compile. Its threshold is now written as `0.0`. One attempted overlap met the exclusive lock and started no world. The first complete Rust run caught the reversed bend in the ford markers and the missing model for Orin. Terrain and markers now share a centreline. All four corks sit in 0.2–1.1 m of water on the triangulated bed. Both versions of Orin passed the silhouette, grip and triangle limits.

The first float profiles intersected. Separate profiles and a longer wick passed strict Sculta evaluation. The shoal fixture originally used a Node where the lamp controller needs a Node3D. A scratch runner also failed to recognise the journal’s success line. The final four scenes ran at normal headless timing after the fixed-rate trials showed object cleanup warnings. The final scene logs contained no errors or leak warnings.

## The exported game

[Selected Mac logs](stage2/mac-orange-line-20261229.txt) include the journey, detours and recovery results. Run each route separately with `python3 -B tools/desktop/prova_macos.py --route NAME "$ZIP"`. The main route is `genomspelning`.

The local development ZIP is `outputs/Veyr-Stage-2-The-Orange-Line-macOS.zip`, SHA-256 `4bdc205b3c71a38762b5fcb6d9b98c110652726512b73bec45fecb217ba18749`. Rebuild with `python3 -B tools/desktop/build_macos.py --godot "$GODOT"` and run `python3 -B tools/desktop/check_macos_archive.py "$ZIP"`. Strict ad hoc signature and universal client, server and extension checks passed after extraction. Runtime tests used arm64. No notarisation or distribution.

The complete four-pillar journey passed in **927.1 wall seconds at 4×** on this exact ZIP. A fresh traveller reached Old Kettle and cleared The Bellfoundry at 77 s, The Crucible of Kharoven at 143 s, The Sea That Swallowed Heaven at 305 s, The Court of Hollow Kings at 475 s and The Mother of Thunder at 630 s. Back home, the traveller forged and equipped both pieces of Plain Ward gear and the Fine Ward Armour. The Rift opened at 758 s. The traveller entered the Underfold at 818 s and cleared The Last Exhalation at 922 s. The final state was four hearts and zero Sighs. These are elapsed times from the headless run. They cannot establish rendering performance.

The headless `islander` pilot passed 9/9 in 26.4 seconds. The traveller traded without accepting a job, entered the sky mill, reopened indoors with the purchase and left by the same door. This checks a different building from Greasewater's Buried Mill.

The `school` pilot passed 6/6 in 42.2 seconds. The inscription survived leaving the gate, Mara offered the receipt without giving an order and the second traveller inherited no clue. The `harbours` pilot passed 4/4 in 77.4 seconds. It climbed to 428.2 m, landed without damage and crossed the bridge to the eastern bank.

The market rehearsal used `python3 -B tools/desktop/market_return.py --rollback "$OLD" "$ZIP"`. The previous [One Chair Too Many](WORLD_REBUILD_PASS_07.md) ZIP at `a362cfd` matched SHA-256 `258ae049e4eca6000c7da4150ae14a0682b149d0ed4ca031422b589814a81942`. Its Leth sale passed 27/27 in 424.0 seconds. Both travellers reopened the sale in the new build and in the old build, six checks per traveller per build. Their identity, quay, balances, berries, seeds, delivery and alarm matched. The sold item stayed absent. The two restores used separate copies of the original closed snapshot. No older binary opened an upgraded database. The historical archive 32 to 34 rehearsal remains separate.

### Two independent profiles on the packaged server

The [hosted-world rehearsal](../server/tests/wayside/inkwell.rs) at `6e66377` ran in 48.78 seconds. The first compilation required a text path for the SQLite backup argument. The corrected test passed on its first live run. See the [reproduction command](../tools/desktop/README.md#follow-two-travellers-through-a-hosted-world-restore). The test ran against the signed server extracted from the candidate and two Rust network sessions on loopback. The only setup edit placed the fresh travellers on the bank while the host was stopped. It skips the journey to Ladles. Neither profile held a discovery, a job or a reward at the start.

1. Perry swam to the shoal before accepting Orin's job. Aster received Perry's swim state on the network. The server sent the completed beacon to both. Only Perry received the note and two pieces of Frostglass.
2. Perry offered Aster one piece in exchange for a berry. Both accepted. Aster took the job but the server refused payment for observing from shore.
3. The host shut down and passed its ledger audit. A SQLite backup opened as a fresh host in a second directory. Both identities, the single shared beacon, the completed and unfinished jobs, one Frostglass each and the six-to-four berry split survived.
4. The restored host refused a second reward for Perry. Aster swam out, returned and earned 26 Breeze. The restored ledger balanced and the original closed database remained byte-for-byte unchanged.

The two network sessions confirm the shared state. The headless scene separately checks how that state drives the four corks. Two rendered clients and a remote network have yet to be tested.

## What remains open

| Stage | Next check |
| --- | --- |
| 2 · Geography and travel | Start without bearings at Ladles, ride the freight cage and locate the ford from the lamp road. Measure where travellers leave the shelf and how they find the return lift. The host rehearsal starts at the bank. |
| 3 · Interactions | Put the swimmer and scoop user in the same live pool. Drop and reconnect the scoop user during thaw. Verify the two notes and payment choices under packet loss. Continue the boss and rescue matrix with human groups. |
| 4 · Visual quality | Compare the five sails against cloud at dawn, the market lane in rain and the fish under torchlight against rendered reference views. Check reduced motion and record frame-time tails on approach and return. |
| 5 · Ownership and release | Simulate a worker loss during a hosted upgrade and resume on a separate backup. Repeat package and restore checks on Intel hardware, Windows and Linux. The Mac development signature covers only local testing. |

All four stages remain open. No change to the live service, store, main branch or player saves.
