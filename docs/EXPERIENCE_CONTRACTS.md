# From a frame to a playtest

**Working notes for Claude Code, Codex and human contributors.** Choose one row below. Read the source requirements, record the current behaviour and write down what would make you abandon the proposed solution. Work with the smallest part of the world that can give an honest answer. Keep both the old and new attempts.

The starting point is [stage 1](https://github.com/Jtensetti/breating-in-the-open/tree/77614b426f323aeb18256d300deabe881ed91672). Stage 1.5 adds examples of what players should be able to experience. Every EC test begins as **untested in the game**. [GAP_ANALYSIS](GAP_ANALYSIS.md) distinguishes earlier code from desired results. [GOAL](GOAL.md) retains technical requirements A–J and human tests K–Q. Reproducing an image alone cannot satisfy any of them.

## Eight starting points

| Question during development | Look up | Bring back to the code |
|---|---|---|
| What does the neighbour know and why is she leaving? | [NARRATIVE_BIBLE](NARRATIVE_BIBLE.md) · NB-01–10 | A desire, a witness and the limits of what that witness can know. |
| What can she say if someone gets there first? | [SCREENPLAY](SCREENPLAY.md) · SC-01–18 | Conditions for each line, its English wording, interruptions and a silent alternative. |
| Which movement should catch the eye? | [STORYBOARD](STORYBOARD.md) · A1–R4 | A relationship between bodies, a choice of route and an attempt with the opposite result. |
| What will someone do in an hour or after a whole cycle? | [PLAYER_JOURNEY](PLAYER_JOURNEY.md) · PJ-01–06 | A personal reason to go somewhere and a reason to want to return. |
| How can we see what has already happened? | [ENVIRONMENTAL_STORYTELLING](ENVIRONMENTAL_STORYTELLING.md) · ES-01–16 | A physical consequence, who may see it and how it changes or disappears. |
| How can I look the wrong way and still play? | [CINEMATOGRAPHY](CINEMATOGRAPHY.md) · CAM-01–05 | Free look, camera collision, distance tests and a reduced-motion mode. |
| What comes through the floor? | [SOUND_DIRECTION](SOUND_DIRECTION.md) · SD-01–06 | A sound source in the world, a real interruption and an equivalent visual cue. |
| How will we know we built the wrong thing? | [EXPERIENCE_CONTRACTS](EXPERIENCE_CONTRACTS.md) · EC-01–14 | A test that challenges the assumption, a case with no intervention and a human judgement backed by evidence. |

**When requirements conflict.** Preserve the [ownership commitments](AGANDE.md), the [vision](VISION.md), the requirements in [SPELET](SPELET.md) and the measured limits in [GOAL](GOAL.md). Follow [BESLUT](BESLUT.md) for documented departures from the original sketches. Apply the detailed rules for combat, the world, animals and relationships. If the rules produce a different outcome from a line or painting, show the actual result and change the line or description. If two requirements clash, document the loss and test both in the same situation. No hidden exemptions for a particular scene.

## A first task small enough for a code review

**Assignment** · G-02, V-01–03, SC-03, B4, ES-02, SD-02, EC-02. Put a bell somewhere a player can walk past. Start with a loose clapper and a fastening. Add neither quest steps nor exceptions for veterans. Lay out a rope, a scoop, an obstacle and an object of a kind the bell has never encountered.

1. Keep the wind constant and vary the mass. Record where the bodies touch and whether the impact actually carries through. Check whether a player can listen for the weaker answer beneath the island without first using the bell.
2. Keep the mass constant and vary the wind. Have another player block the clapper. If the two surfaces never meet, there must be no sound of a completed strike and no sign of success.
3. Swap players at the rope, leave the area during the swing and return. Have someone log in halfway through. Never reset the area to repeat the first discovery.
4. Film one solution from below and another from the path. On a third attempt, turn the camera away before contact. Review once without sound and once without the interface. Ask participants what they think the wind caught.
5. Keep the attempt in which the bell never rang. If nobody then thought it worth carrying on, try moving a sightline, a source or a trace. Locking the path until the bell rings would eliminate the very test.

### Who decides what?

| Existing entry point to inspect | Responsibility as the system grows | Common fault to catch |
|---|---|---|
| [kropp.rs](../karna/src/kropp.rs), [kemi.rs](../karna/src/kemi.rs), [data.rs](../karna/src/data.rs) | The same bodies and materials must work in other rooms. Describe surface, support, impulse, moisture, heat and conduction through reusable properties. | The scoop works only if a script names it. |
| [sim.rs](../server/src/sim.rs), [strid.rs](../karna/src/strid.rs), [samhalle.rs](../karna/src/samhalle.rs) | Accept an intention, check authority to act along the entire chain and resolve the actual consequence on the owning process. | A prohibited strike becomes possible by routing it through a boulder. |
| [varld.rs](../karna/src/varld.rs), [innehall.rs](../server/src/innehall.rs), [instans.rs](../karna/src/instans.rs) | Placement, anchors, versioned terrain addresses, rooms and conditions for lasting change. | A fire spreads wholesale to another layer just because map coordinates coincide. |
| [hjarta.rs](../server/src/hjarta.rs) | Ownership, transactions, remaining state, separate records for the world's consequence and personal evidence. | Reconnecting yields duplicate receipts for the same cargo. |
| [lib.rs](../klient/src/lib.rs), [modeller.rs](../klient/src/modeller.rs), [huvud.gd](../spel/skript/huvud.gd) | Player intent, grip, gaze, prediction and visible contact. Check what the client already reuses before replacing models. | An animation grants a reward when the hand reaches its final frame. |
| [ljud.gd](../spel/skript/ljud.gd), [karta.gd](../spel/skript/karta.gd), [menyer.gd](../spel/skript/menyer.gd) | Present authorised information from the same revision in speech, text, map and sights. | Cargo the player has never seen appears on the map when someone else discovers it. |

### Tools throughout the journey

Use [C-01](COMBAT.md) and [P-01](PROGRESSION.md) in every attempt. Also play with a companion and a bot controlled through ordinary inputs. Replace the person putting out a fire with an inhabitant. Show the source, the contents of the tool before and after, and the impact point. A character receiving water without fetching it would fail the same test as a human player.

1. Start empty-handed. Try using a tool and collecting material from open air. Select the hand bellows. Compare the same pump stroke near the bell, far away and during a jump. Reject hidden assistance that grants an extra jump or a sound without a strike.
2. Fill the flask at the brook and the tongs at the fire. Change equipment, leave the area and return. Check that the ember in the tongs gives light when drawn in darkness. Use the last ember. Try a full flask at a small wet patch, then two empty flasks at the same patch. At most one portion can be collected.
3. Try snow and a storm plant. Miss a shot, then try filling the flask with steam. Fail if a miss restores the contents, steam becomes water without condensation or one tool's contents end up in another.
4. Film hands and impact surfaces on both clients. Mute the sound, turn off hints, rebind controls and check the English text. Ask a spectator to explain what could be predicted without a permanent row of buttons on screen.

**Suggested trace for a local test.** Record the world seed, version number, tick, stable object identity, cause, prior state, affected surface, protection decision, consequence, visible cue and earliest time a participant could react. Refer to people by their roles in the report. Respect voluntary participation under AGANDE. A dialogue line number is a reference for the reader. The server must still be able to resolve all of this if the screenplay file is deleted.

## Tests that challenge assumptions across the journey

Run the opening stretch in the order specified by [G-07](GAME_DESIGN.md). Test the remaining rows as each system becomes ready. Begin from a world saved before the attempt, change one thing at a time and compare against a separate world where no player intervened.

| Test and evidence | Do this first | Then try to disprove the assumption | Fail when |
|---|---|---|---|
| **EC-01** · A1–A4, SC-01, K | A new player enters a living world. Let her walk without guidance. Film the first route she chooses. | Skip at the first sound. Try night, reduced motion and a busy path. | Skipping changes time, inventory or access. The opening moves another person's body. |
| **EC-02** · B1–B4, SC-02–03, K–L | Move a white stone. Walk away, let the animal arrange what it can and try the clapper with an unfamiliar object. | Empty brook, blocked clapper, cut line, still air. Walk beneath the island without touching anything. | The animal duplicates a stone. A removed clapper strikes. The lower path requires a completed conversation. |
| **EC-03** · C, D, SC-04–05, A, L | Carry cargo on warm air towards Old Kettle. Compare the landing with a ferry. Trace the flour to the draught. | Rain on the fuel, crosswind, wet sack, cart already repaired. Extinguish the fire with the water flask and steer steam towards an enemy with the bellows. Try the ice scoop on wet ground and the capacitor against metal. | The route follows the same trajectory regardless of body or weather. Steam takes sides. A protected body suffers hostile chain damage. |
| **EC-04** · I, SC-12, M | Five distinct active contributions under M-03. Test dismounting, recall, support and tangential speed on jumping off. | Four passive participants. Two solutions per task. Interrupt at a cell crossing. Replace four with companions who can lose their grip. | Proximity earns trust on its own. A lost grip is ignored or a shared victory creates two individuals. |
| **EC-05** · K1–4, SC-06, 08, 12, 10, F, M | Protect two people in the foundry, lift a passenger with the house, move a caged animal and carry a burning wick through the forest. | Without a Ward, with a snapped line, with the alarm fully raised, with an extinguished wick. Run all four with five people, then alone with companions. | The game requires a particular role, magically frees prisoners or offers no way forward after a known failure. |
| **EC-06** · L, SC-07, F, M | Play all four phases with eight and sixteen people. Compare the route of the water with that of the workers once the draught is open. | Early cooling, lost shield, cracked bell. Increase damage in a test copy with a blocked air channel. | Damage alone frees the pillar. A local reset grants fresh permanent loot. |
| **EC-07** · E–G, M1–3, SC-08–13, F, N | Identify a chair, a pair of mittens and a calf's track. Follow the actual consequences of a changed anchor, a reflected movement and an open ford. | Arrive late to a new shadow. Put down the weapon. Lead the herd from the ground. Change the order of the pillars. | A solution requires a particular regional order, a single weapon or flight. A witness knows something they never saw. |
| **EC-08** · J, SC-14, E, G, O | Follow cargo under a Road Oath from a sheltered quay to an unprotected road. Compare intact delivery with deliberate seal breaking and confirmed transfer of ownership. | Accidental shot, broken axle and replayed delivery. Change the pair of peoples, test 30 s of retreat protection and peace inside the party. Go from three to four Windspires and back. | Broken wax alone starts a war. The map and the hit decision disagree. A base relationship of 65 counts as Allied. |
| **EC-09** · M4, N, SC-15, E, P | Follow a plumb weight from an island through a named passage. Test protection notices, jumping off and maximum health in the pressure pocket. | Rebase the origin during descent. Break the link, change processes and light just one lantern. Try the same map point in a closed shaft. | Light restores health. An impulse happens twice. An event passes through a sealed floor or traps someone below. |
| **EC-10** · O, SC-16, B, F, M | Load the support, climb, loosen four different bands and clear an airway. Try a coordinated stroke of the hand bellows and a prepared pressure chamber. | Stop after two bands. Have two groups finish in quick succession and a third person witness the consequence in another layer. | The colossus has to die. Loose bands reset within the same attempt. A second party extends the cycle or loses its own achievement. |
| **EC-11** · P, SC-17–18, B, N | Follow the world's rest and The Hush with a newcomer and a veteran. Return to an old collection, an animal and a familiar route. | Shut down a private world during the rest. Start offline. Let the feast be a new participant's first memory. | Time shut down consumes the rest. A home or knowledge disappears. The only reason to return is a calendar-bound item. |
| **EC-12** · Q, ES-15, W-11–12, P | Three independent groups travel past a known coast, through positive and negative coordinates and across a layer connection. Change a bridge. | Arrive in reverse order with an empty cache. Switch processes, restart, migrate a copy and follow the cargo back. | A new map moves the harbour. Nobody can distinguish two journeys without map labels. Report the furthest address reached and the first repetition. |
| **EC-13** · H, R, I, Q in GOAL | Test tools, danger and safe surfaces from 10, 40 and 120 m through the game camera. Check the English interface and use a real controller. | Change body, borrowed gear, weather and quality. Repeat among 200 combatants with flashing reduced, sound muted and false alarms included. | A nameplate or colour is the only clue. A small portrait hides reach. Retain the requirement of nine out of ten within two seconds. |
| **EC-14** · J in GOAL, T-06, AGANDE 1–7 | Start from a clean distribution on each platform. Play privately, save, restore, invite over a local network and transfer a character between player-owned worlds. | Disconnect the network. Start without Steam installed. Test updating and rolling back on a copy. Repeat through Steam once a test build exists. | Local play requires a store, the server is missing, saves go into the installation directory or package checks count as a playthrough. |

### Closing a piece of work

Leave a brief report covering revision, requirements touched, exact starting state, deliberate differences, actual consequence, what a player perceived and what remains. Link raw gameplay footage, logs and comparable images for the attempts that ran. Mark each part **untested**, **failed** or **passed**. A beautiful image and a correct simulation can still yield a poor playtest. Preserve the surprise the player found unaided.
