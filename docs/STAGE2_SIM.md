# Stage 2 · Rules and playtests

This record starts from `design/veyr-kit-1.5.1` at 1ac5c26. Build client, server and world nodes together. Protocol 3 sends tool selection, material quantities and notifications of throws and impacts. Clients and servers running version 2 need a coordinated upgrade. The existing SQLite world ledger gains the key `strand_v1`. An optional `klapp` field in `samhalle` preserves the outcome at The Bellfoundry. Worlds without the key start with an untouched shore. Existing island order, fixed objects and previous Sigh numbers are preserved.

## Tools and materials

The former breathing ability was removed from the client and server. All five tools are permanent starting equipment. Tab selects a tool or empty hands. Q gathers material within reach and selects the appropriate tool. Right-click uses it. An empty container produces no effect, even after resting. Left-click still attacks with the equipped weapon.

* [Field equipment](../karna/src/verktyg.rs) transfers with the player between processes. Each container initially holds three uses. Contents reset on respawn and login like other temporary body states. Appearance, bag contents and seeds keep their previous save format.
* The bellows have short range. They can strike the clapper and move steam without granting the carrier an extra jump. A plume keeps its owner and remaining lifetime. The next tile must be free and reachable. Cold causes condensation. The bottle can collect the water. A ground tile supplies at most one portion even when two players see it. At a node boundary, the player must be on the node owning the tile. The neighbour only displays a copy. Transferring ownership during the same withdrawal needs more tests.
* Hand height follows the saddle. Water, embers and ice fall under the same gravity as the body. The capacitor's brief discharge reaches just beyond the hand. Other players see the tool. The server sends the start and end of each throw. With network delay, particles may travel beyond the point of impact.
* Aim down to prioritise a ground source over a nearby fixed one. Direct contact with an ember can ignite the first vine. Obstacles still shield whatever lies behind them. In The Flour Vault the scoop can reach the crystal's surface from the side. An intervening wall stops it.
* [Simulation tests](../server/src/verktygsprov.rs) cover empty hands, waiting, extinguishing, ice, reach, consumption, condensation and two simulations claiming the same ground tile. The last test uses two local copies of the field and the same ownership map. It measures no network latency.

## Playing the routes

* At **Kite's End**, walk from 112/318 towards 115/310. Pibble retrieves misplaced stones and returns each to its own spot. Take a stone with E. Carry it to the line at 116.5/297 and press E again. Heavy and light stones produce different torque. Remove the weight and put it elsewhere. Try striking the clapper with the hand bellows from a few metres away along Z. Wind affects the attempt. A body in the swing path can stop the clapper.
* At **the brook** near Z 307, fill the bottle with Q and put out burning grass. With ice, cool the brook into a sheet that bears weight. Sky islands, surface and depths have distinct fields even where their X/Z coordinates coincide. Field ownership accompanies the update to the neighbouring node.
* At **Old Kettle**, stand at the station at −12/562 and use E for a round trip to Little Kettle. A second lift at 12/562 leads to The Flour Vault. Descending requires choosing a people. The upper lift is open in both directions. Lifts move the body instantly. Real-time lift travel remains to be built.
* In **The Flour Vault**, the inner 12 m radius protects against pressure and PvP. Walk outside the ring and return. Maximum health returns while lost health stays lost. Three depth bands seal 20, 40 or 60 health with a lower limit of 40. The depths have no passive healing. Steam and food still work. Ember tongs provide light while they hold an ember. The northern gate opens into the rest of The Underfold only while the Gap is open. A return point at 0/0 beneath Old Survey works even after closure.

## Two group encounters

### Choosing a crew

At any of the nine entrances, move right from **Bring companions** to set a limit. The defaults remain four in a dungeon and eight in a raid. **Without companions** requests zero. For a new run the host seats nearby party members first, then fills only the places left, up to your limit. The starting party determines encounter scaling. Rejoining an existing run leaves its companions unchanged.

**Crew notes** at the Bellfoundry and Crucible open a sketch and a few practical hints. Back returns to the same selection. The Bellfoundry report follows the world's delivery while you read, including a replacement clapper or a new cycle. After **The last crust**, Nella can tell you about the bell and still answer about her father's loaf. Reading alone grants no credit.

### The Bellfoundry

In the final chamber, the cart can shield a player from beams. When the guard starts aiming, the party has 1.5 seconds. A player parrying towards the beam can direct its reflection with their shield. The same beam can change direction twice. Try a 45-degree angle towards the rope. Throw an ember directly at the line with the tongs or release it by hand with E. Water can save a burning rope before it breaks.

Hold both brakes and have a third person cool the axle during the descent. Excess speed jams the cart. One person can then hold a brake and crank the cart through the last stretch. Once the room is secure and the cart has reached its lowest position, the party can open the chest.

A smooth landing gives Old Kettle an intact clapper. A jammed cart gives it a casting pattern. The chest sends the outcome without a separate delivery stage. Visit Nella Voss. A later intact clapper can replace the pattern. A subsequent mishap cannot remove an intact clapper. The result lasts until the world cycle turns. The same chest message can grant credit only once.

### The Crucible of Kharoven

When Orrek reaches his health threshold he drops to his knees. Keep air vents physically open for eight seconds to restore the draught. Count the starting crew, including companions. One traveller needs one vent, 2–10 need two, 11–13 need three and 14–16 need four. All four are available, so the party can choose sides. With too few open, the draught gradually fades. After a cumulative 24 seconds of inadequate flow, Orrek rises at 35 percent health with a new shield. Neither kneeling nor recovery grants loot.

### Reading the ground shock

The client used to leave the centre quarter of the radius clear, even though a player standing next to the attacker could be hit. The warning now covers the whole disc out to the nominal radius plus the player’s 0.4 m radius. The same correction applies to Orrek, Icefather, Orrumbel and the First Breath. The server rules are unchanged.

In the Crucible the low arcs rise to the 0.7 m ground-shock threshold. Two tall ranks of sparks rise to 3.5 m along the cleave. An amber mouth on an unattended hatch indicates that the crew still needs hands. A held hatch has a narrower, double-banded float that rises with the measured airflow and sinks when it fades. Shape and motion carry the distinction as well as colour.

The [geometry tests](../klient/src/smedja/crucible.rs) compare the projected area against actual hit rules, including the player radius, heading, jump height, attack timing, the required number of hands and loss of pressure. Both earlier large parties took 36 falls in the Crucible. A headless run exercises the rules. It cannot establish how well a player can read the warning.

### Reading the other four raids

Look at the ground before the blow. The [Icefather](../klient/src/smedja/tells.rs) shears off low plates of rime for a shock. A rank of taller needles frames his cleave. From beneath the First Breath, layered stone lifts into shelves or arches. The [Sparkmother](../klient/src/smedja/sparks.rs) casts seven links around the outside of her discharge. A tall bank of glowing seed heads folds in on either side of the Emberborn’s sweep.

For a projectile, [opposed points](../klient/src/smedja/charge.rs) contract at the launch height. The server chooses a direction on release, so the floor no longer promises a particular line of fire. A received death event for the current route clears the outgoing attack on that body. Sound and particles still have a location. Loss of that event can still leave the last snapshot on screen until visibility updates.

The [floor mesh](../klient/src/warning.rs) follows the reported position and clips to each three-metre room tile. It splits pools again at two-metre material boundaries. A ground shock passes above a settled swimmer. Freeze part of the water and someone standing on the patch can be hit. A low wall also clears a shock, but a tall sweep can reach its top. The warning describes where a person standing or swimming steadily would be hit. Jumping, climbing and rolling change the outcome.

The client tests compare 8,904 projected points on the final triangles against the hit function in the five arenas. They also check a partly frozen pool, a climbable wall and the full height of each attack. The projection uses a polygon with under a centimetre of chord error. These source results postdate archive 32. Test in motion, with the camera close, in crowds, at reduced graphics and with different colour settings. The trials below cover earlier builds.

### Jumping the shock

The [companion decisions](../karna/src/hjarna.rs) used to start a jump with less than 0.20 seconds of warning left. A ground shock strikes while the body is still rising. With a fixed 100 ms round trip, all nine combinations of snapshot and decision phase were hit. Starting at 0.50 instead cleared all nine at 0, 100 and about 167 ms. The companion releases the jump after leaving the ground so the wing stays folded. Retreat still starts in the last 0.20 seconds. Human controls, attack timing, damage, geometry and vent requirements are unchanged.

[Five group runs](stage2/mac-sails-20261228.txt) reached the chest. The first two showed intermittent losses of grip after Orrek knelt. Two instrumented repeats kept their grips. A separate delayed-reply test reproduced a decision error. If a closer teammate appeared before the server confirmed a grip, the original volunteer could walk away. Source revision `375ce7d` holds position until an answer, a new order, danger, loss of reach, closure or a 1.5 second timeout. The test also covers a lost request and a teammate winning the grip. The network runs predate that fix. The extent to which this explains earlier losses of grip is unknown.

### Hands and companions

Press E to grip and again to release. Strikes, tools, parries, rolls and jumps require free hands. A grip also releases if the body falls, freezes, leaves the spot or disappears. Aim at a brake or vent and whistle with V to send a companion there. Whistle at the occupied position to ask them to let go. Whistle away from all positions to request readiness or return. Companions walk the same map as everyone else.

The party secures a campfire when a player comes within 4.2 m and the current section and all earlier sections are clear. Either condition can come first. Players return at a secured fire in the furthest cleared section. Other local progress persists throughout the attempt.

### Reading the party

The other players in your group appear beneath your hearts. Read down the first column and then the second. Turning the camera keeps everyone in roster order. Open **People and group** for full names.

The brass gauge beside a name shows that player's health when a nearby reading is available. An ivory pennant marks 30% or less. A dash means the reading is missing. Distance, a crowd or a fall can all cause that, so check with your crew before leaving a brake to help.

## Implementation and tests

Run `godot --headless --audio-driver Dummy --path spel res://prov/party.tscn` to exercise the HUD against synthetic group and nameplate data without starting a world. This checks layout and reading changes. A live crew is still needed to check the native data and visibility in combat.

The same simulation runs locally and online. The node owning a body sends its contacts, grips and air jets to the shared shore simulation. The world rechecks each grip against current position and ownership. It continues at 30 steps per second without observers. A silent hand releases after 0.6 seconds. Restarting releases hands while preserving attached weights and clapper state. A local world launched by the game starts in morning light and resumes its saved time on subsequent launches. A public server keeps wall-clock time. A lift journey sends a checkpoint directly to the world owner before any cell handoff. An input interruption stops movement after 300 milliseconds. E and V remain held until the client sends a release.

Run these commands from the repository root with the project's Rust toolchain. The test commands below retain the original command-line identifiers for reproducibility.

```sh
cargo test --release --locked -p karna -p server
cargo build --release --locked -p server
target/release/server robot rum --mall 0 --n 5 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 8 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 16 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 0 --n 1 --fyll 4 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 1 --fyll 8 --ms 100 --forlust 0.02 --tid 600 --arbete
```

Two network tests use regular Session clients. In one, a player hangs a stone, removes it and pumps the bellows at the clapper. The grip and selected tool must each survive a 780 ms input gap. In the other, a heavy stone and a line suffice. Both recorded the same strike time. A real restart with the same world file restored the strike, player ID and time. The test measures the network event. Audio playback needs a separate check.

`server/src/steg2.rs` tests station floors, held E, respawning, separate fields, wall seams in 360 directions and actual walking through an open gate. `karna/src/back.rs` tests direction, obstruction, competing hands, recovery and all six weights.

`karna/src/mote.rs` covers smooth landings, cooling, fire, jams, recovery and airflow requirements at four party sizes. `server/src/sim/moten.rs` tests cover, shield angles, orders, range, camps and a sequence of 900 steps with fire and very high damage. `server/src/hjarta.rs` verifies that earlier community state remains readable, the clapper persists, duplicate transactions are rejected and a cycle change resets the village bell.

### Group network tests before the tool change

All 14 party sizes in F and two extra companion runs reached the exit with `--ms 100 --forlust 0.02 --tid 600 --arbete`. Measured RTT was 160–180 ms. The table shows seconds to victory and falls for one run per group on macOS arm64. This series preceded the final change to the lift checkpoint. To repeat it, use the commands above with the appropriate template and client count.

| Template and location | 5 clients | 8 clients | 16 clients | One with companions |
|---|---:|---:|---:|---:|
| 0 The Bellfoundry | 86 s / 0 | – | – | 80 s / 0 (+4) |
| 1 The House That Walks | 73 s / 0 | – | – | – |
| 2 The Blind Menagerie | 40 s / 0 | – | – | – |
| 3 The Last Lantern | 42 s / 0 | – | – | – |
| 4 The Crucible of Kharoven | – | 45 s / 2 | 67 s / 9 | 44 s / 0 (+8) |
| 5 The Sea That Swallowed Heaven | – | 35 s / 2 | 31 s / 1 | – |
| 6 The Court of Hollow Kings | – | 30 s / 1 | 33 s / 4 | – |
| 7 The Mother of Thunder | – | 35 s / 0 | 36 s / 3 | – |
| 8 The Last Exhalation | – | 77 s / 7 | 73 s / 5 | – |

Five clients brought the cart down without jamming it. The party with four companions had to prise it loose. At Orrek, a companion and the player each held a vent from second 27 to 35. These tests establish what computer-controlled participants can do. Human play sessions still need to assess legibility, enjoyment and difficulty.

### Group play with tools

In `9b2f36f`, five test players stalled in The House That Walks. Water remained available, but the slag and gate were still in place after 600 seconds. A separate party finished in 69 seconds. The first log could not pinpoint the cause. [Two focused tests](../karna/src/hjarna.rs) revealed reproducible faults.

* An enemy six metres away behind a closed gate caused companions to abandon their work opening it. Companions now check whether they can reach the enemy. Once the gate opens, that same enemy must be able to interrupt work again. After the change in `ec378e0` all 16 groups passed. Four further five-player runs of The House That Walks took 77, 91, 88 and 86 seconds.
* When hand state appeared three decisions late, a party member could skip past the bottle and use an empty scoop. Companions now wait for the selected tool. If the selection fails to arrive, they retry after 0.6 seconds. The test covers both the ground and the back of The First Breath, four delays from 0.1 to 0.5 seconds and loss of the first switch in half of the cases. Every attempt must use water from the correct bottle.

The next series on the server from `cd4a1c3` passed all 16 tests under the same network conditions (`--ms 100 --forlust 0.02 --tid 600 --arbete`). Each entry shows seconds and falls. Two groups of 16 participants recorded 16 falls each, warranting another check of warning visibility and the route back after falling. See [all group results and the earlier stall](stage2/mac-grupper-20261228.txt).

| Template and location | 5 clients | 8 clients | 16 clients | One with companions |
|---|---:|---:|---:|---:|
| 0 The Bellfoundry | 87 s / 0 | – | – | 77 s / 0 (+4) |
| 1 The House That Walks | 75 s / 0 | – | – | – |
| 2 The Blind Menagerie | 43 s / 0 | – | – | – |
| 3 The Last Lantern | 58 s / 1 | – | – | – |
| 4 The Crucible of Kharoven | – | 49 s / 1 | 63 s / 16 | 47 s / 0 (+8) |
| 5 The Sea That Swallowed Heaven | – | 37 s / 2 | 39 s / 1 | – |
| 6 The Court of Hollow Kings | – | 25 s / 1 | 36 s / 5 | – |
| 7 The Mother of Thunder | – | 34 s / 0 | 36 s / 2 | – |
| 8 The Last Exhalation | – | 81 s / 9 | 83 s / 16 | – |

Three independent groups of five also ran The House That Walks with `--ms 240 --forlust 0.02`. Their measured round-trip times were 328–350 ms. All reached the chest after 107, 124 and 146 seconds respectively. The 124-second group fell twice. These were short runs with simulated network impairment on a single Mac. They provide no server capacity measurement.

### One portion, two players

In the [Kite's End network test](../server/tests/kites_end.rs), Aster fills a bottle in the brook, walks to dry grass and pours out one portion. Briar approaches the same puddle. When both clients see the same wet tile, they request water on the same input step. Only one portion can be collected. Both must see it disappear, and the total must stay at three despite repeated attempts. Either player may get there first. The test passed in five separate local worlds. It leaves concurrent ownership transfer between processes untested.

In a second trial Aster draws water from the brook. Briar gathers embers at the campfire. Aster pours one portion onto dry grass and selects the bellows. Briar throws an ember onto the wet patch. Aster points the bellows at the steam. Both clients must see a wet tile, then steam, then that same steam two metres away with the original tile empty. Aster should have two portions of water left and Briar two embers. The test starts a regular server in a new world. Both players walk from spawn to the sources with ordinary button presses. The test harness sets no items or positions. It passed in four new worlds with the development build and one with the optimised build.

## Outstanding experience contracts

EC-01–03 remain open. The bell uses six physical test weights and one attachment. Work remains on loose objects, all rope shapes, dynamic currents, animal navigation around obstacles and the full chain between weather, steam and vegetation. The first air blast can now move a steam plume one tile. Free flow, sustained wind effects and movement across node boundaries remain. Pibble walks straight to the stone. Stones can only be carried on the starting island. The shared shore simulation is reserved for this location. Measure performance with many such sites active simultaneously, blind human tests, perceived clarity and all original goals separately. No existing threshold has changed.

EC-05 and EC-06 need more playtests and content. The cart accelerates along a fixed rail. The chamber floor remains flat. Marn, the full casting process, workers in the gallery and the three earlier phases of Orrek's new encounter remain to be built. The current raid uses the earlier arena's shield fight before Open Air. Party size is fixed when the room opens. If someone disconnects, another participant must take the grip. Test voluntary restarts, late arrivals and the visual clarity of reflections in dedicated scenarios.

## Water bowls in year 143

In [L-02](LORE.md), residents read a wind shift on the water's surface. Five copies of the same turned bowl now stand at the bridge abutment on Kite's End and at the lift endpoints. Watch during the four still seconds before each change. The signal comes from `vindvarsel(t)` in [varld.rs](../karna/src/varld.rs). It uses the same time and function as server wind, shifted four seconds ahead during still air. Login starts no timers. The water has its own surface with local displacement and changing normals.

A Rust test compares 600 instants per minute at three different start times. It checks that the ring predicts the correct wind, grows during the pause and stops when the wind arrives. The Godot test counts the bowls, checks their placement and verifies a dedicated material surface for the water. Distance legibility, shadows and low-light contrast need further testing. Ask a player to predict sail movement before and after a layer change without explaining the bowls.

## Trade and caravans on Mac

A separate network test with three simultaneous clients passed 22 of 22 trade checks, including prices, bags, fees, distance, restart and reconciliation. The caravan test passed 15 of 15. When a test process disappeared, the owner recovered the correct stake. Another escort arrived with a profit. All players were computer-controlled. For the next test, open two real windows with different players and withdraw a listing while someone else tries to buy it.

```sh
target/release/server robot prov --del handel --port 23000
target/release/server robot prov --del karavan --port 23200
target/release/server robot prov --del tak --port 23350
python3 tools/takprov.py
```

The last server test used a new database with 100,000 saved characters. Character 100,000 logged in and the next new character received ID 100,001. All four checks passed. This does not measure concurrent load. The static check initially required manual review of eight matches. These referred to the required number of brake grips and the height of ceilings and vaults. After clarifying three local names, the same unchanged check identified 29 matches and no unclassified limits. It can only detect the forms of conditions it searches for.
