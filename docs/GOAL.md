# Goal 1 · Build the game

Build the MMORPG Breathing in the Open so that it can be played from beginning to end, alone and together. Follow docs/SPELET.md and docs/TEKNIK.md. Use the router skill and the skills it points to.

The world is shared, open and has no fixed upper limit on the number of players. 5 and 8–16 are group sizes in dungeons and raids, never a ceiling for the world.

**Platforms.** Windows, Linux and macOS must be able to run the same game, locally and through Steam. Goal 1 covers a standalone build and offline tests on each system. Goal 2 covers Steam delivery, store page, operation of an official world and payment according to [SENARE](SENARE.md). Build nothing that stands in the way of the promises in docs/AGANDE.md: the game must be able to run without a network, Steam or an account, with the server on the player's own computer.

See [milestones and tests for stages 2, 3 and 4](ETAPPER.md).

## What stage 1 delivers

The [vision](VISION.md), the [game design](SPELET.md), the [field tests](GAP_ANALYSIS.md) and the [model study](../design/veyr-study/) are the basis for the build. Stage 1 covers the whole target. It gives no new approved playtests. Goal 1 also covers the finished playable world. Goal 2 concerns distribution and operation.

**Stage 1.5** ties situations, pictures, sound and movement to [14 counter-tests](EXPERIENCE_CONTRACTS.md). It must be possible to leave the first attempt midway. The number of documents, illustrations and models never counts as a playtest.

**Stage 2 begins with one continuous journey.** Follow G-07 from Kite's End via Old Kettle and The Bellfoundry to Mount Orrek. Build the detour to Leth and a test shaft with counterparts above and below the route. Test the reach of the terrain far away in parallel. Preserve results from the current version for comparison. Begin with the first still untested precondition in the order below. A part that already works must be able to pass its old test even after expansion.

## Order

Push, show screenshots and report the status after each step.

1. **The core.** Movement, climbing, gliding, the world's breathing, tools, chemistry and combat in a small area. Preserve the solution to the import crash in TEKNIK.md. Move on when it is fun just to play around with the system. Build a version that I can try.
2. **Scaling.** Cells, cell changes, storage and robot players. If it does not work: stop and say so.
3. **An entire region** in final quality: home village, people, dungeon, raid, mounts and secrets.
4. **The whole world.** Four homelands, The Common, twelve outer landscapes, four seas and onward travel according to W-11. The High Drift, The Reach, The Underfold, The First Breath and the world's cycle.
5. **The MMO systems.** Faction meter, wars over Windspires, PvP protection, marking, caravans, trade, clans, clan bases, sieges and chat.
6. **Polish.** Sound, music, menus, English text, controller, accessibility and performance.

## Technical requirements A–J

All old thresholds apply. When names change or new areas are added, coverage is extended. Check what the script actually runs on the tested version.

`tools/verify.sh` is run from a clean clone, exits with code 0 and writes PASS in the conversation for each item:

- **A.** All tests pass, including every chemistry rule for players, folk, animals and enemies.
- **B.** An automatic playthrough with real inputs goes from a new character to The First Breath being freed, alone and without a network.
- **C.** No code, no protocol and no data sets a ceiling on the world's population.
- **D.** At least 1,000 robots move, fight and trade in a world distributed across several processes, and at least 200 in the same battle, without the server falling behind. Report capacity for 1, 2 and 4 processes and what runs out first. The figures are a minimum, not a ceiling.
- **E.** Robots cross cell boundaries during combat and trade while processes are killed. No item disappears or is duplicated.
- **F.** Every dungeon is cleared by 5 and every raid by 8 and 16, with 100 ms latency and 2% packet loss.
- **G.** Every MMO system in step 5 has tests, including for attempts to exploit it.
- **H.** Manipulated clients cannot teleport, create items or deal illegitimate damage.
- **I.** All text is in English only. Keyboard, mouse and controller work and can be remapped.
- **J.** Client and server are built for Windows and Linux. The Linux builds are launched and played here. Extend with a client and bundled server for macOS. Report separately launch, local play without a network and reloading on every platform actually tested according to [T-06](TEKNIK.md#t-06). Keep the original J result and report the extension openly until the verification covers it.

Also show screenshots from every region, The High Drift, The Underfold, every raid, a large battle, a clan base and the menu. Review them and fix whatever looks broken or empty.

## Playtests K–Q

Final approval requires both A–J and the observations below. The script above cannot approve K–Q. Test first in one area and repeat where a new region, a new material or a new type of encounter changes the conditions. The numbers below are the smallest first sample for discovering faults. Report every attempt.

| Test | Situation and minimum basis | What must be visible |
|---|---|---|
| K · V-01 | Five first-time players, ten minutes each, without spoken guidance or objective markers. Continue with a free evening of up to three hours. | At least four choose a detour of their own and can from there point out two new destinations. Ask what they saw, what they passed up and how they would find their way home. Also note when they stop voluntarily. |
| L · V-02, V-03 | Two groups with different tools at the same obstacle. A third brings a foreign object. Vary wind, rain and load. | Different solutions arise through the same physics. The foreign object works where the material allows it. The players predict a consequence, lose their grip and can abort or save the trip. Also check C-06–09. |
| M · V-04 | Five people in The Bellfoundry and around a Bellowram. Repeat with four passive participants, then alone with companions. Corresponding trials with eight and sixteen in The Crucible of Kharoven. | Two participants can independently describe another's decisive action. Five bodies present are never enough for the taming. Two different divisions of labour work. Companions take visible orders, can fail and need the same resources. |
| N · V-05, V-06 | Follow a new and an experienced player through P-05, across a turn of the cycle and on return. Test an old save file and a disconnected network. | An outsider reads a thing from its appearance. The newcomer influences the journey. Both can choose two real goals afterwards, at least one immediately on their own. Confirm with their next choice. |
| O · S-02–08 | Test all six pairs of peoples at 32, 33, 65, 66 and 67 and right next to the limits. Follow a load, a broken agreement, a shift from three to four Windspires and a siege. | Map, aim, companions, hits and payout give the same answer. Travel with yesterday's enemy through a betrayal. A protected participant can walk away. A coalition can lose its bonus in the middle of the battle. |
| P · W-12, T-01–05 | The entire travel matrix, including three independent groups beyond the known coast, both signs of the coordinates and changes of process, version and layer. | Terrain, load, discoveries and changed bridges hold together. People tell places apart by work, choice of path and traces. Report the longest journey tested and the first technical or experiential limit. |
| Q · A-07 | In the game's camera, with real images at every quality level. Test 10, 40 and 120 m, individually and among 200 fighting. | In at least nine attempts out of ten, tools, direction of threat and safe surface are recognised within two seconds. Mix in false alarms. Report frame time, machine, control method and what disappeared at lower levels of detail. |

### Record for the next build

| Version, machine and world seed | Requirement ID and place | People, robots, companions | What changed between attempts? | What happened and what did the player say? | Image, log, deviation and next attempt |
|---|---|---|---|---|---|
| Fill in for each run | K–Q and the corresponding detailed requirements | Number of each kind and previous experience | One change at a time | Also save interruptions and unexpected solutions | Distinguish between passed, failed and not tested |

A change that removes a promise must be visible in [BESLUT](BESLUT.md), with the earlier wording, reasoning, loss and a new comparative test. Preserve the original outcome. Prioritise fixing the game. If a new mechanic contradicts an earlier requirement, the conflict must be reported openly for a decision. Update [GAP_ANALYSIS](GAP_ANALYSIS.md) with version-bound evidence. A successful test may only close the requirement that was actually tested.

## Rules

- Nothing is copied from Zelda, WoW or other games. The source and licence for all content are stated in CREDITS.md.
- Never change tests or requirements to get PASS. If a requirement cannot be met: say so and why.
- Distinguish between robots and people, and between measured and estimated. Do not claim that something has been tested on Windows, a controller or a real graphics card if it has not.
- Run independent tests at the same time so that the check goes quickly, without skipping anything.
- Only ask about decisions that are hard to change. Write the rest in docs/BESLUT.md.
