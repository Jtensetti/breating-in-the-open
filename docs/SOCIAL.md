# Veyr • Promises, debts and war

**Vision.** Follow a load from the jetty in Brindlewick to The Butter Market. The builder of the cart, the traveller who prevented a robbery and the one who chose betrayal should each be able to change the next journey in a different way. The figures below are initial test values. [GAP_ANALYSIS](GAP_ANALYSIS.md) describes the gap between the design and the code.

## S-01 · Four homes, four kinds of power

Players choose their people on first leaving The High Drift. Show a scene of daily life, a trade good and a problem each people would prefer to solve with help. Let players stay and try every tool. Family, body, clothing and role are free choices. Advantages belong to places, knowledge and facilities that guests can also access.

| People and home | Home advantage and fighting style | Shortage and counter | Internal conflict |
|---|---|---|---|
| The Hearthbound · Kharoven | Smelting heat charges tools while the bellows work. Folding cover and heavy anchors hold a ford. | Ore is plentiful. Cooling nets need imported reed. Metal conducts lightning, so force them into the rain. | The smithing crews want the pass closed when prices fall. The carters want it open. |
| The Merefolk · Merrowen | Workshops repair hulls with less waste. Channels give swimmers a tow and supply water for bridges and healing clouds. | Ship reed. Need Frostglass for valves. Divert or freeze water at a beachhead. | Pilots charge a toll for safe passage. Fishers demand free passage. |
| The Skeld Watch · Skeld | Marked air routes lower the cost of gliding. Scouts read winds aloft and can set out guide feathers for the group. | Sell Frostglass. Need charged stone for beacons. Force archers down under cover before crossing the pass. | Beacon keepers rescue everyone. Border guards want the lights out for the enemy. |
| The Stormkin · Tavara | Soft harnesses muffle steps across grass. Movable rope lines enable ambushes, quick climbs and cargo transfers. | Supply charged stone and mounts. Need ore for fittings. Dust, water or rattling cargo give them away. | Breeders want to sell draught animals. Free riders want to let herds through the fences. |

**Try the advantage in motion.** On a marked air route in Skeld, a tailwind adds five metres of straight arrow flight during Still Arc. The flag on the guide feather shows when the advantage disappears. A local water channel in Merrowen can cool a hot tool or prefill a mould for Rime Lift. A smith in Kharoven can repair such a tool with reclaimed slag. In Tavara, an outlaw workshop offers **Quietus Ink** under I-04. Local guards enforce the ban. A visitor can learn the recipe and risk the same inspection. A clear trail in dust should give away even the quietest rider.

The destruction or siege of any one people must never lock a recipe away. Scattered deposits, reuse, cargo transfers in Leth and slow companion caravans offer costlier alternatives. The same role with the same equipment has identical base attributes outside the home advantage.

## S-02 · Who can hurt whom?

The server determines protection, effective relationship, cause and any expiry time together. The menu, map, reticle, companions and hit validation all read **the same versioned decision**. A changed outline and a clear signal mark transitions. Players can always inspect the reason. No rounded value on the client determines the relationship.

| Order | Damage decision. Stop at the first applicable rule. |
|---|---|
| 1 | The High Drift, Leth, inner home villages and separate PvE rooms are sanctuaries. Protect at both launch and impact, including against indirect shoves, fire, mounts and moved objects. No duels there. |
| 2 | A safe pressure pocket, world rest or valid retreat protection stops combat between players. This includes hunting a marked person. |
| 3 | An accepted duel on permitted ground affects only the two participants. |
| 4 | Members of the same expedition or clan are protected from friendly fire. A valid Road Oath protects the agreed parties on their route. |
| 5 | A mark permits eligible outside hunters to attack, even within the same people. The quarry may defend against the attacker. |
| 6 | Members of the same people are protected across all layers. The Underfold allows PvP between all others even during alliances. |
| 7 | In The Reach, apply an active road exception first, then an exception for the pair of peoples, then the base relationship and zone under S-03. Deny damage without a valid ruling. |

Targeted enhancements follow party membership, shared people or a current alliance. Physical steam helps everyone in the cloud. When a damage rule denies a hit, it also prevents hostile displacement and forced dismounting. Ordinary wind, wetness and natural hazards continue to act. A chain of reactions retains the traceable player cause.

Show how the layer changes alliance protection **before** descent. A passenger must be able to get off before crossing the boundary. Avoid creating an invulnerable lookout with a free field of fire. Incoming damage must never inherit permissions from an old agreement when a new one applies.

## S-03 · Six relationships and a moment of betrayal

Each unordered pair of the four peoples has a score of 0–100. **Hostile** below 33 permits combat on unprotected ground. **Wary** from 33 to below 67 permits combat in a war zone. **Allied** from 67 grants protection and targeted aid on the surface. Show crossed blades, an eye and a knotted loop alongside colour. Display active exceptions above the base relationship.

- For the initial simulation, retain trade +0.6, a shared dungeon +1.2, a raid +0.8 and rescued cargo +1. Within one game-world day, the same two participants give full, half, quarter and then no effect. Require two genuine contributions and a completed delivery. Passing the same item back and forth does not qualify. A large party may contribute at most +3 in total per pair of peoples per victory.
- Killing −0.25, looted cargo −6, conquest −4. Count a helpless victim once per incident. Ordinary destruction can build mistrust. One griefer must be unable to trigger war across the server.
- Two commanders may sign a **Road Oath** at a crossroads. The agreement names the parties, cargo, route, security deposit and a truce lasting at most 20 minutes. Bystanders gain no protection by standing nearby. The server shows the signatories and their authority. Leaving the party does not erase responsibility.
- **Broken Seal** requires a signatory party to break the cargo seal deliberately after a warning and carry off the entrusted goods. An accidental shot is insufficient. A completed transfer of ownership of the specified cargo provides the evidence. The injured party receives the forfeited deposit up to the documented loss. Never count the same cargo again.
- The two peoples immediately become **Hostile** on the affected road. Travellers already there have 30 s of retreat protection, which ends if they actively choose combat. A detour may be wise for 15 minutes. Two independent broken agreements involving separate loads, different responsible clans and victims on two roads within one world day trigger 30 minutes of hostility across the entire pair of peoples. A reconciliation delivery involving both sides can lift the exception. Block further automatic escalation for a day afterwards. Measure durations against persistent world time, including across restarts.
- The lasting relationship changes separately. For instance, the first robbery might shift the score from 90 → 84. When the exception expires, the road returns to **Allied** if the score has held. The map must explain why a red road cuts through a yellow landscape.

### The playtest at the exit

Two friends from different peoples leave The Last Lantern just as a sealed load is stolen. They see the route change, hear a different horn call and learn who took the cargo. They may stay together, bring the goods home or split up. Two members who want to take opposing sides must openly leave the party and wait out retreat protection. Also test an innocent passer-by, two parties in different instances and a player joining midway through the countdown.

This deliberately clarifies appendix 04. A local betrayal has immediate consequences and can escalate. Companions never become valid targets simply because a stranger opened a cart.

## S-04 · Conflict over roads

The five **Windspires** in The Common provide local services. The Bent Acre opens embankments, Nine Crows moves signal flags, Pennybridge lowers a bridge, The Butter Market lends draught animals and Last Straw opens a reserve fodder store. Each state leaves at least one slower route open. Controlling a site means defending its function and physically holding the area. An uncontested majority builds control, equal numbers stop the gauge and returning before the outcome is settled allows a counterplay.

Holding four or five of the five lights up the leader's markers on the map. The others deal **15% extra damage only against the leading people**. The bonus never authorises an attack on a protected target. It disappears at three. The test matrix covers every ownership count, neutral creatures, a third party, projectiles in flight, retreat protection and reconnection. The four **Breath Pillars** belong to the shared world raid cycle and never count towards the denominator.

## S-05 · Cargo that can be traced

1. A manifest records cargo type, quantity, origin, owner and destination. Load at the jetty. Cargo height determines clearance under bridges. An overloaded cart leans visibly in a crosswind.
2. A driver chooses the route. A scout reads the water level on the bridge piers. A third player can ask a clan to open its yard. Segment length and declared risk fix maximum freight revenue at departure. Going in circles earns nothing extra.
3. Brace a broken axle with a spear, repair it at a smithy or divide the load between two mounts. Water can damage an open sack while protected ore simply becomes heavier to carry in the sack. Splitting a load creates sub-records with the same origin.
4. In an ambush, the attacker must take the cargo and carry it away. Distinguish salvaging abandoned cargo from robbery. Delivery, recovery, destruction and theft are mutually exclusive outcomes for each unit.
5. Pay for the delivered share. Escorts with linked accounts must be unable to earn more from a staged robbery than from delivery. Keep loot below the value put at stake. Check prices in [ITEMS](ITEMS.md) against both resale and dismantling. Test a process handover as two people lift the same sack.

The market in Leth displays local stock, the last completed trade and the age of the price. Offer barter and fixed-price purchases per unit. Reserve the exact quantity in a partial purchase. Tolls, wear and repairs remove currency. Report currency created, value tied up and consumption by region before each balance pass.

## S-06 · From camp to siege

| Phase | Work in the world | A failure that leaves a choice |
|---|---|---|
| Plot | The clan examines the land, escape route and public right of way. Buy usage rights. Set up tents, a cooking pot, a hitching rail and a **Heartstone**. | Never block a bridge, spawn point or the last free path. Show which corridor must stay open before payment. |
| Supply | Fell marked timber in the chosen direction, strip branches, haul logs and quarry stone. Add stock only when material reaches the yard. | A flooded ford requires a raft or a cargo transfer. A tree across the road could become a bridge. |
| Construction | Walls, gates, smithies and watchtowers have previews, staged construction and visible damage. Players cannot pull timber from the opposite coast straight out of a bag. | Dismantle an abandoned frame. A preview owns neither land nor materials. |
| Defence | Seven days of establishment protection precede the first attack. The owner specifies two recurring defence windows on separate days. Attackers pledge supplies and choose a time with at least 24 h notice. | Show the attack in local time and UTC. A restart or daylight saving change must never shift the announced start. Missing the window costs part of the pledge. |
| Assault | 45 minutes. Build a counterweight launcher, lift stone together, cut a rope, cool a burning gate or steer a charging animal into it. Repairs require physical deliveries. | Defenders can surrender a yard to save the storehouse. Another clan can bring relief by private agreement. |
| Aftermath | A broken Heartstone grants temporary right of way and a share of the declared war stores. Homes, personal belongings and discoveries survive. Show repair needs and rebuilding time. | At least 48 h of recovery. World rest interrupts combat and preserves the outcome up to that point. Issue fresh notice or a refund for remaining time or combat yet to begin. |

## S-07 · Who protects a new player?

Measure actual combat strength including recently removed gear, maximum hearts and lasting advantages. Scale down unreasonable damage and also test heavy strikes after freezing. Repeated excessive force in The Reach marks the attacker worldwide. Show the region of the last sighting without tracking a precise position continuously. A valid intervention transfers at most a quarter of the marked player's Breeze, capped at 200. Party members, clanmates, repeat partners and self-attacks receive no payout. Deaths in the same incident must yield at most one resolution.

Chat participation is never required for protection. Pings, signal horns with visual equivalents, text, blocking and reporting must work in every home. Silent players must be able to lead a shipment. A blocked user must be unable to reappear through new invitations or trade requests.

## S-08 · Empty world, full world

At low population, local characters have homes, tasks, manifests, sleep schedules and costs. A solo player can affect a real relationship by escorting a shipment or freeing a party. A simulated outcome must be traceable in the same accounts. No invented player names or invisible support purchases. At high population, scale back new NPC assignments and honour commitments already made.

Run an offline cycle and a group cycle. In both, record which two peoples changed their route and why, a transaction before and after a restart, who could damage whom at 32.99 / 33 / 65 / 66.99 / 67 and how peace returned. The test fails if trade changed only a gauge or if players saw different protection from what the server granted.
