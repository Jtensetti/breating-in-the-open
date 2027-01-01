# Decisions

These choices were made during development and can change. See [Goals](GOAL.md) for requirements and acceptance criteria. The first table describes the earlier implementation. The Veyr sections below set out the intended direction.

| Choice | Reason |
|---|---|
| Everything in the world has a material and a state. One function (`kemi::paverka`) determines the outcome. | Adding content takes a table row. The same rules apply to everyone. |
| Client and server generate terrain from coordinates using shared code. | There is no need to send or store base terrain. Only nearby terrain stays in memory. |
| Wandering islands, maze walls and the world's breathing follow the clock. | Everyone sees the same thing without network traffic. |
| 30 simulation steps and 10 client updates per second | The client predicts its own movement using server rules. |
| Processes share 64 m world cells according to load. | Add processes as the population grows. |
| Send distant updates less frequently, keeping them active. | A crowded place loses distant detail before it excludes anyone. |
| The heart owns all items in a double-entry ledger. Write to disk before replying. | Protect items against duplication and loss in a crash. |
| Companions, test bots and autopilot share one decision system. | Tests exercise gameplay behaviour. |
| People and bots use the same client networking code. | Bots have no shortcuts. |
| **Traffic is still unencrypted.** Login uses a locally generated key. The server stores only its hash, but an observer on the network can read traffic. | The original deployment assumed a trusted home network. Resolve this before operating an official world. See SENARE.md. |
| Fall in the war over the Windspires and wake in a field camp behind your people's lines. | The battle keeps going as fighters return. |
| Tired arms increase descent speed while keeping hold of the wing. | New players should survive their first descent from the sky. |
| The other person's location determines hostility. | This matches damage rules. Nobody appears red in a protected village. |
| The main client generates models, effects, sound and music in code. Illustrations and standalone model studies have their own sources. | See [Credits](../CREDITS.md). Keep studies out of game exports until performance and playability have been tested. |
| The client uses Godot's simpler rendering mode. | Target older computers. At this stage no physical graphics card had been tested. |
| Lock the world file while open. | Two servers writing the same file would overwrite each other. |
| Your own lightning can chain back to you when wet. | SPELET.md specifies this. Companions and bots avoid it. |
| A traveller defends themselves, avoids pursuit and runs at half health. | The decision system used to get stuck in roadside fights. |
| The server emits the historical `REDO` readiness signal only after a process has taken ownership of the world. | The earliest login could otherwise be refused. |
| Register a process with the heart before reading its first message. | A message arriving first could be discarded, leaving the process idle. This happened in 184 of 63,665 launches before the change and 0 of 227,002 afterwards. |
| Mouse sensitivity stays constant across window sizes. | Godot otherwise scales motion to menu dimensions. |
| Flash a boss on impact at most once per second. | A crowd of attackers would otherwise keep it white. |

## Character files and cheating

Players can edit character files on their own machines. Personal worlds enable import. An unchanged file is required to bring items across, as explained under signatures below. Worlds open to others (`--public`, `--nodes` above 1 or `coordinator`) disable import until the owner selects `--import`. Even with import enabled, the server limits power and removes clan membership and equipped gear.

## Restored tests

GOAL.md forbids changing tests or requirements to obtain a PASS. Six tests had been changed after failing. All six were restored to their original form. The fixes belong in the game.

| Test | Response in the game |
|---|---|
| No cap (C) | The code no longer emits the wording that failed review. |
| Capacity (D) | No game changes. Measure the original counts again, then higher ones. |
| Bags against the ledger (E), 3 s | Food is consumed at the first bite after 1 s. It used to be consumed at the end of the meal, just as the comparison ran. Interrupting a meal after that bite consumes the food without granting its effect. |
| Marked for the whole world (G) | Notify everyone immediately without waiting for each player's turn. |
| Altered character file grants no items (H) | The world signs the file with Ed25519. An authentic file carries everything under promise 5. Change one digit and only name and people transfer. |
| Mouse turns the view without a display (I) | The game tracks whether the mouse controls the view. |

**Signature limits.** The signature establishes that the file has remained unchanged since a world saved it. A world owner can still grant themselves items there and save a valid file. Open worlds therefore keep import disabled until the owner opts in. The world file contains the key. Anyone holding that file can sign on the world's behalf.

## Veyr · Stage 1

These design decisions and trial values guide the next build. Keep the [original description](https://github.com/Jtensetti/breating-in-the-open/blob/7984034950e216e371e2e41ffa3c25b79e1d4538/docs/SPELET.md) for comparison. [Gap analysis](GAP_ANALYSIS.md) lists source keys and known differences. These decisions imply no completed save migration.

| Topic | Decision and reason | Risk and check |
|---|---|---|
| Names | Retain the working title Breathing in the Open. Use English and original Veyr names throughout. Tie name changes to existing IDs under N-04. | Players should recognise items from old bags. Track number, symbol and property through import. |
| Scope | Four homelands stay closely linked around The Common. Coasts, roads and communities can continue beyond twelve outer landscapes and four seas. One map at three heights. | Empty miles and duplicates should fail W-12. Moving an existing farm during an upgrade requires a verified transition under T-05. |
| Power | Distinguish four regional Breath Pillars from the five Windspires of The Common. Only the latter five count towards dominance. | New raids or continents must never dilute the four-of-five threshold. S-04 and G-06. |
| Trust | The server makes one shared decision at 33 and 67. A value of 65 gives Wary on the surface. Road Oath can grant two parties a truce lasting at most 20 minutes. | Signs, map, reticle and actual hits must agree even after reconnection. S-02–03. |
| Betrayal | Appendix 04 lets one robbery reverse the whole relationship immediately. In the trial, a broken seal triggers immediate conflict on the road, with 30 s to retreat and party protection retained. Two independent breaches can turn both peoples against each other. | Some shock is lost. Test whether friends at the exit still face a hard choice and whether one saboteur can ruin the whole server's evening. |
| Depths | Proposed baseline change. In The Underfold an alliance grants no automatic protection between different peoples outside parties, clans and safe places. Higher-priority protections under S-02 still apply. | Show the risk before descent and allow passengers to leave. Test marks, truces and indirect damage. |
| Travel | Appendix 03 restricted motor vehicles. The later direction in 04 prioritises wind, draught animals and physical movement over engines. Everything moving should react to a riding attempt under M-02. | A small body can pull a thread. A heavy body needs balance. M-03 separately tests five active jobs. |
| Force | A heavy blow breaks ice with the game's existing factor of 2.5. Appendix 03 specified double. Test clear counters and protection from repeated use. | Review the current light-hit rule. Compare side by side in C-07. P-01 proposes diminishing physical advantages. Report effects on older characters before deciding on migration. |
| Appearance | The golden grove sets the benchmark for Kite's End. Every other home gets its own materials and silhouette. A-02 assigns distinct roles to the four references. | Silhouette and action must remain legible in shade, at a distance and in crowds on low settings. Compare gameplay images with A-07. |
| Acceptance | Retain A–J. K–Q require observations in play. Standalone 3D studies provide scale references. | A bot can test correctness. Only people can show whether a detour tempted them or cooperation felt meaningful. |

When changing a row, add the date, revision link, previous intention, what was lost and a comparable test. Retain the failures too.

## Veyr · 2026-12-28 · Stage 1.5

Compare with [Stage 1](https://github.com/Jtensetti/breating-in-the-open/tree/77614b426f323aeb18256d300deabe881ed91672). See [tests and sources](EXPERIENCE_CONTRACTS.md).

| Topic | Previous position and decision | Risk and evidence |
|---|---|---|
| Player freedom | Stage 1 established G-02 and G-07. SC-01–18 provide concrete opportunities that work out of order, midway through a cycle and without dialogue. | A planned high point may never happen. Walk away, let someone else intervene, return and try to read the consequences. EC-01–03, 08–11. |
| Picture and sound | 72 frames join four concept paintings and two form studies. Proportions vary, hands are often hidden and the weather changes across references. | Follow A-04–07, M-01–05 and the actual warnings in C and D. Test muted audio and low graphics from the player's position. EC-04, 05, 13. |
| Computers and store | J covered Windows and Linux. Add macOS. Steam should offer all three alongside standalone play. | More combinations to maintain. Every package must launch its own server. Test without Steam installed. EC-14, T-06 and all ownership promises. |

## Stage 2 · 28 December 2026

* Start from `design/veyr-kit-1.5.1` and work on `development/veyr-stage-2`. Retain handmade locations on the playable map while a separate generator tests long-distance navigation. The furthest experimental address has no playable port.
* New local worlds start in the morning. Reopened worlds retain the time. Players who stay on the island can defer choosing their people.
* Pibble, the weights and the clapper belong to the world and multiple clients can observe them. The outcome at The Bellfoundry can be heard in Old Kettle. Begin with a limited number of objects and one physical suspension.
* The older client had a permanent row of key commands. Players should see the brook and the animal before receiving advice. Controls remain in settings and player help. `Show tips and directions` also controls key reminders at the reticle.
* Nobody in Veyr can inhale elements. Wind, water and pressure reveal the world's cycle. Changes require a source and a physical path. The old reserve meter and free air from empty containers are gone. Weather and ordinary breathing remain.
* Each new traveller in the playable build gets hand bellows, ember tongs, a water bottle, an ice scoop and a capacitor. This is a first balance trial. The tools stay with their owner and cannot yet change hands. See what players infer from a bottle by the brook and a loose stone by the bell before fixing the starting kit.
* Fire spreads in a fixed order across active cells. Iterating over a HashMap used to assign identical random values to different cells from the same starting state. One repeat failed in 64 runs. After the fix, the original test and the new ordering test each passed 64 independent runs.
* Map extent, party size in individual instances and concurrent world population have different technical limits. No new population cap is introduced. Large-scale operation still needs testing.
* Motion blur is optional and off by default. SENARE.md places the cinematic workflow and experiments with reflections, bloom and volumetric light in Stage 4.
* The bowls by the brook and at the stations follow L-02, year 143. Residents should see that the wind is about to turn without new tips. Direction and appearance need a legibility test.
* A listing belongs to a seller. Previously, a client could keep showing the owner's button after a name change until the next list arrived. The server interprets that command from a different player as a purchase. The client now refreshes listings on opening, clears ownership, prompts and chat on logout, and displays price and balance regardless of response order. Verify with two names, a restart and an actual sale.

## Rendering engine and hosting for Stage 2 · 28 December 2026

Continue with Godot 4.8 and Rust. Unreal would allow experiments with Lumen for indirect light and provide more ready-made environment tools. Switching would require replacing the client's Godot integration, rebuilding input, menus, camera and materials, and recreating exports and playtests. The simulation and server could be reused.

The test Mac has an A18 Pro and 8 GB of memory. [Epic lists](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine) a minimum of 16 GB and recommends 32 GB for Mac development. Those figures cannot predict performance of a finished game. A fair comparison would run the same village, wind, shadows and gameplay camera in both engines on the target machine. Only Godot has been measured.

A separate server can run world rules, load tests and builds. The local client still draws the grass, tree crowns, clouds and shadows. Measure both local frame intervals and the server's ability to maintain its tick rate. Preserve local play. Rent infrastructure only for a defined test after cost approval.

## 31 December 2026 · A street shared by the client and the host

Keep a reviewed survey of sites and dimensions. Run the siting tool when a plan or the ground changes. Each peer reads the same book and derives the same solid parts. Protocol 11 keeps an earlier client from walking through a wall that only the host knows about. The survey camera can move between examples without moving a saved traveller. The town register, limits and tests are in [Streets and thresholds](STAGE2_SETTLEMENTS.md).

## 1 January 2027 · Mounts keep their speeds

The owner decided that mounts keep the speeds they have in the game. This settles MOV-010, MOV-011 and MOV-012, whose reference figures are lower. An ordinary bonded mount travels at 16–26 km/h and gallops at 26–45. The Bellowram travels at 23 and rushes at 39. The three large temporary rides travel at 12–15 km/h and rush at 25. The Reach is 800 km wide, and these speeds already set the travel times in [Time on the road](STAGE2_ROADS.md#time-on-the-road). The [movement test](../karna/tests/travel.rs) holds every figure.

## 1 January 2027 · Port wards get real streets

Only 8 to 13 percent of the street sides in the six port wards had a house beside them, so a ward of 5,000 houses looked like a field of loose cottages. The six wards were surveyed again. Houses now stand in rows along both sides of a paved street, two to three metres apart. A court or a hamlet closes the far end where there is room. Streets only run where the ground can carry houses.

The other six wards are countryside. Every home there keeps its plot and number. House numbers in the ports have changed. Protocol 14 keeps an older client away from walls it cannot see. A traveller caught in new masonry is moved to a clear floor or the entrance, as before.

## 1 January 2027 · What holds an island up

No approved source says how the floating islands keep their height. The working answer is heat. Keel fires burn in iron beds hung from the rims, and their warm air presses up under the rock. A wing can ride the same column past the edge. The owner has not reviewed this. See [Keel fires](STAGE2_ISLES.md).

## 1 January 2027 · Rafts between the ports

Twelve rafts cross between neighbouring ports on the outer coast. Their places follow the world clock. They leave without a passenger, a fare or another player online, as [W-12](WORLD.md) asks. A raft makes about 22 km/h. The road between the same two ports stays open.

## 1 January 2027 · Farm country and a jungle belt

Open fields now lie in blocks around the towns of the wet west, with trees only in the hedges. Rain from the west meets ash soil from the south in a belt of tall figs and palms. Both use the existing growth rules, so the host and the client agree on every trunk.

## 1 January 2027 · The weakest computer

The owner's MacBook with an Apple A18 Pro, 8 GB of memory and no fan is the weakest computer the game has to run on. It has to hold 30 frames per second, with the slowest twentieth under 33 ms, at 1280 × 720 after 15 minutes of play. The owner set that limit in the [current goal](production/GOAL_NEXT.md). The recommended computer is not chosen yet.
