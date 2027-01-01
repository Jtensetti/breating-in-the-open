# From Veyr's first region to a finished game

Working decision, 28 December 2026. The stages govern what is prioritised in development. [GOAL](GOAL.md), the [ownership promises](AGANDE.md) and the [experience tests](EXPERIENCE_CONTRACTS.md) still apply. Stage 2 uses author feedback and independent development playthroughs. Run the game, inspect the results and iterate without waiting for a test panel. Record automated input separately from free exploration. The wider release studies in GOAL have their own results.

## How one place moves through the stages

Lore starts with the first road. The [Still Accord](LORE.md) explains why a shepherd above the clouds, a sled crew in Skeld and a keeper below ground remember the same rescue. In stage 2 a traveller can walk up to the evidence, inspect it in any order and hear each witness. In stage 3 we ask how choices affect those people, including a companion who arrives later. In stage 4 we check whether the cloth catches the eye in fog and whether the witness can be recognised by movement and dress. In stage 5 the same story and its separate readers must survive an upgrade or a move to a private host.

The nine milestones below set the finish line for stage 2. They require a playable first region with working physics, chemistry, encounters, inhabitants and stories across the three layers. Further settlement and travel routes stay inside the shared [800 × 800 km world](WORLD.md#w-02--one-map-at-three-heights). Completing every dungeon, raid and boss belongs to stage 3. We can work on later stages while the first region is still in review.

## Stage 2 production order · 30 December 2026

Each pass covers all three layers of the playable world. Preserve existing journeys as each layer changes. The order below guides construction. The nine player outcomes in the next table remain the acceptance tests for stage 2 as a whole.

| Pass | Work | Evidence before moving on |
|---|---|---|
| [2.1 Geography](STAGE2_GEOGRAPHY.md) | Shape the 800 × 800 km continent, mountain chains, valleys, cliffs, coastlines, caves and floating islands in grey relief. | Inspect distinct profiles, joins, collision, buried saves and existing journeys. |
| [2.2 Infrastructure](STAGE2_GEOGRAPHY.md#stage-22--the-coast-exit-and-the-long-roads--30-december-2026) | Trace roads, trails, bridges, passes, tunnels, fords, flight paths and crossings between layers. | Walk and ride both ways. Test failure and recovery at a crossing. |
| [2.3 Ground](STAGE2_GROUND.md) | Place stone, sand, clay, soil, gravel, peat, grass and mineral seams. Give each physical and chemical properties. | Compare footing, slopes, weather and tool effects on all eight surfaces. Check both rider and walker on all three layers. |
| [2.4 Natural processes](STAGE2_WATER.md) | Connect seas, lakes, rivers, streams, waterfalls, wetlands, snow, glaciers, lava and hot springs to their basins. | Follow each stream from a visible source to a real outlet. Check banks, ice, snow and vents. |
| [2.5 Vegetation](STAGE2_VEGETATION.md) | Connect ecosystems, forest types, glades, understory, fallen trees, stumps and ground cover. | Check habitat edges, sight lines and movement at walking and riding speed. |
| [2.6 Building volumes](STAGE2_SETTLEMENTS.md#26--plans) | Block out towns, villages, farms, castles, palaces, monuments, ruins, camps and dungeons at full scale. | Check streets, door clearances and approaches with the largest intended body. |
| [2.7 Architecture](STAGE2_SETTLEMENTS.md#27--buildings) | Build floors, stairs, roofs, doors, windows, interiors, shops, forges and stables. | Enter, use and leave each space, then reload. |
| 2.8 Population | Anchor mixed communities, merchants, patrols, wild animals, mounts, critters, monsters, camps and bosses. | Verify routes, density, habitat, group behaviour and persistent identities. |
| 2.9 Living world | Connect dialogue, local stories, quests, trade, daily routines, conflict and shared game systems. | Revisit events out of order, with a second traveller and after a restart. |

**2.2 closed on 30 December 2026** at `1de76c7`. Keep the route tests active through the remaining passes. The [playtest backlog](STAGE2_ACCEPTANCE.md#infrastructure-follow-up) carries the remaining checks.

**[2.3 Ground](STAGE2_GROUND.md) passed its gameplay checks on 30 December 2026** after the shoreline, slope, shelter and tool fixes. Keep the three-layer tests active during 2.4. Rendered crossings and an in-game listening pass remain open.

**[2.4 Natural processes](STAGE2_WATER.md) passed its gameplay checks on 30 December 2026.** The continental drainage, ice, geothermal contacts, waterfall landings and layer surveys are in the client and host. Keep the stream corridors, dry banks, island approaches and vent clearances open during 2.5. The visual review and listening pass remain open.

**[2.5 Vegetation](STAGE2_VEGETATION.md) is in play on all three layers.** Test the turn at the timber road and the return view through the trees. The second pass adds flowering banks, fruit rows reclaimed by bramble, growth on deadwood and shared harvesting. Inspect crown density, wind, contact with undergrowth and distant transitions in a rendered client before closing the stage.

**[2.6 and 2.7](STAGE2_SETTLEMENTS.md) are in the client and host.** The controller has walked 1,572 original entrances and 38,563 new ones, including the stairs and the two palace balconies. The second survey gives the population pass 263,395 individually addressable beds and 255,768 work positions. Check the market approach and the view from the forge in the rendered client. Doors remain open. Work, trade and occupancy are separate passes.

## Stage 2 · A world to travel in

A new traveller should be able to stay among the islands, trade or set off on foot without first completing a story. It should pay to recognise a wind, a workshop and the face of the person who works there.

| Milestone | How we test it |
|---|---|
| Four home villages | Enter each through Appearance, recognise the local trade and solve a physical problem with the same tools. Verify that nobody gains an allegiance at creation. Reopen a returning character with another village selected. |
| A detour worth taking | Find a resident at a fork and look beyond the next landing. Check that flying overhead earns nothing. A solution found before the request still counts. Leave the route without a quest or marker and continue travelling. |
| Larger playable map | Cross the former coast in all four compass directions. Reach twelve outer settlements along connected trails. Test an overland route to the next harbour, return and saving. Measure how many areas the client and server keep active. |
| A sky with several routes | Follow at least three distinct flight routes and find the way home again. Give the islands different shapes, livelihoods, buildings and ways of getting lift. Test landing outside the updraft. Test a way onward after missing the island. |
| People with reasons of their own | Let residents in the village, up on the heights and out by the coast offer local jobs. At least a dozen named contacts and six distinct kinds of objective. Walk away, do the job before the conversation, switch character and come back. |
| Quests that follow the world | Optional commitments, several jobs at once, finds in any order, alternatives where they fit, a journal in English and directions only on request. The server decides what has happened. Test two players, a lost connection, a restart, a double hand-in and an old save file. |
| The first region | Preserve the journey from Kite’s End through Old Kettle, The Bellfoundry and Mount Orrek, along with Leth and all three layers. Test tools, animals, trade, equipment, crafting, group travel and a lasting change. |
| A place to return to | The same place should be able to look different once time has passed or a neighbour has helped. Someone who arrives late should still be able to do something meaningful. Review this with two characters. |
| Game feel on Mac | Unpack, start from the menu, create a traveller and play a whole outing. Compare real game images with A–D and G-07. Measure frame times in motion and on return visits. On a fresh save, explore without directions. Record what drew attention, where a detour led and what made the way back legible. |

Prioritise the foundation for more places over a large empty radius. A place that exists only in a coordinate test does not count. The first region remains the yardstick as new areas are added.

## Stage 3 · Deepening the game rules

1. Give every boss a threat that can be perceived in the world before the damage lands. Test three solutions with different group compositions, one of which is not in the storyboard. Follow the D and EC requirements for combat and rescue.
2. Complete the rooms, routes around obstacles, rewards and recovery in every dungeon and raid. Run the full group matrix according to GOAL F, including with latency and packet loss. Play with people too.
3. Build longer branching quests, shared work projects and local conflicts on the actual events of stage 2. Test a failed delivery, an abandoned quest, two conflicting interests and a late participant. Protect each participant's contribution and ownership.
4. Let economy, factions, crafting, mounts and weather affect the same journey. Play one evening without combat and one without a market. Review which decisions actually led to different consequences.

## Stage 4 · Veyr's own visual language and the final whole

1. Compare the 72 visual references with movement in the game, including rain, dawn, everyday work and night. Document deviations place by place. Prioritise silhouettes, materials, faces, wind and signs of use.
2. Give the world's clockwork, sails, metal, weather glasses and local workshops a shared design language. Judge whether people recognise Veyr without a logo or text. Remove anything too reminiscent of the reference works.
3. Refine models, rigs, light, water and atmosphere. Measure the cost of reflections, glow, volumetric light and colour correction on the same routes. Maintain readability at lower graphics settings and with reduced motion. Light, climate air, wildlife, townsfolk and outer mobs are described in [painted light and a living world](STAGE4_LIGHT.md) with measurements and open work.
4. Bring together sound, language, gamepad support, accessibility and a few skippable cinematics. Test locally and together on macOS, Windows and Linux. Carry out the remaining GOAL A–Q and document whatever does not hold up. Steam and official operation require separate decisions.

## Stage 5 · Release readiness and ownership

Working scope pending the next design revision. The player should be able to keep a world for years and leave the official service without losing it.

1. Unpack a signed build on each supported system. Start offline with an empty profile, choose a home and reopen an older world. Inspect the archive for the client, server, assets, controls, credits and distribution rights. Keep receipts with revision and digest for each tested file.
2. Start a private hosted world. Bring a second traveller in, transfer an item, exit, back up and restore into a separate directory. Compare balances, jobs, physical changes and identities after reconnecting with both clients. Do the same with a lost worker and an interrupted upgrade.
3. Rehearse a patch and a rollback without using a live player save. Record minimum hardware, a sustained journey including frame-time tails, late arrivals in combat and offline recovery when Steam is unavailable.
4. Maintain an explicit list of unmet release criteria against [GOAL](GOAL.md). Store publishing, live operations and paid infrastructure require a separate decision.
