# From five sketches to playtests

**Baseline [7984034](https://github.com/Jtensetti/breating-in-the-open/tree/7984034950e216e371e2e41ffa3c25b79e1d4538)** · Static review of the default branch at the point of branching. Stage 1 changes the design and adds separate model studies. No new mechanics in client or server have been approved. Read [GOAL](GOAL.md) before marking any work as done.

**Historical baseline.** The Current state column refers to the code in the linked version. The rules for storing elements in the lungs and spending a shared reserve of power belong to the older attempt. For stage 2, [tools, sources and quantities in C-01](COMBAT.md) apply, to computer-controlled participants too. Preserve the five original attachments for comparison.

**How to read the table.** The first two digits give the attachment, the next numbers the lines in the uploaded text, with the heading as line 1. **Part** means that parts can be evidenced in code. **Basis** means that an adjacent building block exists. **Open** means that I have found no evidence of the requested outcome. **Choice** marks an intentional difference. All rows still lack human approval. Read rows with several requirements separately when testing.

## Sources and precedence

| Attachment | Track | Subject |
|---|---|---|
| 01 | C, P | Freedom of role, four distinctive playstyles, tools and counterplay |
| 02 | S, W, L | Cultures of our own, four-way war, need for trade, the clan's physical work |
| 03 | V, G, P | Six promises, three heights, combinations and barriers against overwhelming power |
| 04 | C, M, S, D | Climbing, taming, shifting loyalty and the evening together |
| 05 | M, B, I | Everything that moves, grip, pull, trust, rodeo and shield riding |

The attachments are identified at the bottom. The examples from other games have been turned into creatures, places and actions of our own. Later decisions replace earlier ones where they clash. Explanations are found under *Deliberate trade-offs*. The naming and visual requests were added after the attachments.

## 01 · Abilities that change another player's choices

| Source | Current state | Requirement and test that can sink the design |
|---|---|---|
| 01.03–11 | Part · [equipment](../server/src/hjarta.rs#L412) can be changed out of combat | P-02. Switch training in a village with time and materials. Keep discoveries and use borrowed tools before graduation. |
| 01.13–18 | Part · [protection, attention, parrying](../karna/src/data.rs#L179-L197) | C-02. Lure an enemy, gain stamina with a timed defence and redirect the attack. A misdirected reflection hits something else. |
| 01.19–24 | Basis · reserve and strength | C-03, C-06. Overload and cool the staff. Move a conductor with a steel attachment during an eruption. Twist another metal body with the same method. |
| 01.25–30 | Basis · reach and [older attempts in the air](https://github.com/Jtensetti/breating-in-the-open/blob/7984034950e216e371e2e41ffa3c25b79e1d4538/server/src/sim.rs#L326-L337) | C-04. Bow, multishot, weak points, elemental tips and local focus. Another client continues its fall in normal time. |
| 01.31–36 | Part · [duration of steam](../server/src/sim.rs#L177-L187) | C-05. Aim the throw in a headwind, restore stamina, counteract temperature and give at most one temporary heart. A bad throw can help the wrong side. |
| 01.37–45 | Basis · brief freezing | C-06. Spring Catch stores several directed impacts on an object through a springy tether. No such hold on a person. Interrupt a telegraphed attack or return a projectile. |
| 01.46 | Open · pull on loose metal | C-06. Iron Current moves a barrel. Compare a droppable object, an exposed shield, a holstered weapon and a load given up voluntarily. |
| 01.47 | Part · [load-bearing ice](../karna/src/kropp.rs#L349-L358) | C-06. Rime Lift raises a raft, blocks a shot, carries a person and can be broken from the side. |
| 01.48 | Basis · shove and air | C-06. Burst Pod gives warning, a movable charge and several material outcomes. Also test low raw damage in a duel. |
| 01.50–54 | Part · [equipment values](../karna/src/data.rs#L179-L201) | C-01, C-07. Two actions compete for the last charge in the capacitor. The heaviest protection conducts a discharge through the wearer. |
| 01.56–57 | Part · first regional raid | D-07. Eight people cool the smelting works, change the load distribution and evacuate the workers. Higher weapon damage must never solve the sequence by itself. |

## 02 · From four colours to different reasons to cooperate

| Source | Current state | Requirement and test |
|---|---|---|
| 02.03–12 | Part · [four regions](../karna/src/varld.rs#L18-L34) | S-01, L-03. Recognise a home by its work, material and local combat even without colour or name. |
| 02.13–18 | Basis · metal and base parts | S-01, S-06. Build a durable front, protect the trade route and test the same structure during a thunderstorm. |
| 02.19–24 | Basis · fast movement | S-01, C-08, I-04. Ambush and sabotage with a silent harness, a forbidden brewing recipe, height and terrain. A load gives the attackers away. |
| 02.25–30 | Part · gliding | W-06, C-04. The sky trail gives real endurance, scouting and firing angles. A path under cover gives protection. |
| 02.31–36 | Basis · water, raw materials, heavy body | S-01, M-02. Test a shared bridge, controlled flooding, ramming and throwing from a moving carrier. |
| 02.37–39 | Part · [4 of 5 and 15%](../karna/src/samhalle.rs#L71-L72) and [damage](../server/src/sim.rs#L887) | S-04. Check bonus effect and marking at 3 → 4 → 5 → 3. The [current map](../spel/skript/karta.gd#L24-L28) shows owners without a separate light for dominance. |
| 02.40–41 | Part · [trade and robbery](../server/src/hjarta.rs#L380-L392) | S-03–05. Voluntary 20-minute agreement, dual interests and theft that changes road conditions. Show why trade pays. |
| 02.43–47 | Basis · [base in return for resources](../server/src/hjarta.rs#L445-L451) | S-06. Buy a plot, check free passage, put up a tent and pot, tie up an animal. Cancel before being charged. |
| 02.48–49 | Part · [building cost](../server/src/hjarta.rs#L454-L466) and [siege](../karna/src/samhalle.rs#L113-L145) | S-05–06. Follow a log from axe stroke to gate. Besiege with counterweight, fire and loose metal. A log that was never delivered must not be counted. |
| 02.51–55 | Basis · interacting systems | G-04, D-07, S-05. Follow the same metal through a reaction, a change of tools, a raid for eight and a trade agreement. Compare with a blocked road. |

## 03 · Six promises, three layers, five limits and one thing left out

| Source | Current state | Requirement and test |
|---|---|---|
| 03.07–13 | Part · [placed discoveries](../server/src/innehall.rs#L13-L32) | V-01–03, W-12. A detour leads to new destinations, an unexpected solution works and physical movement is changed by load and weather. |
| 03.14–18 | Basis · equipment and [the first victory](../server/src/hjarta.rs#L362-L374) | V-04–06, P-03–05. Retell a rescue, recognise how something was earned and choose between two real goals after the cycle. |
| 03.19–22 | Part · real time and aiming | G-02, C-09. No forced rotation, obligatory slaughter, food pause or level wall. Test the same journey with a beginner and a veteran. |
| 03.23–33 | Part · [eleven islands](../karna/src/varld.rs#L38-L43) and height rules | W-02, W-08. Safe return, puzzles and visible events below the island. Try to carry damage across the layer boundary. |
| 03.34–40 | Part · [zones and strength](../karna/src/strid.rs#L10-L43), [payout](../server/src/hjarta.rs#L340-L353) | S-02, S-07. Marked abuse gives an understandable quarry across the whole world. A fellow player cannot profit from agreed deaths. |
| 03.41–45 | Part · [inverted height](../karna/src/varld.rs#L166-L170), [darkness](../server/src/sim.rs#L286-L299), deep materials | W-02, P-01, S-02. Lower available maximum health, open new light and restore at a pressure pocket. The code's darkness damage to current health does not prove this. |
| 03.46–53 | Part · [freezing and shattering](../karna/src/kemi.rs#L119-L155) | C-07. Prepare, shatter and rescue. Compare light and heavy hits. The baseline's frozen branch lacks a weight check for the multiplier. |
| 03.58–60 | Part · food, brief freezing, older way of firing | C-04, C-09. 3 s food, 30 s satiety, double cost for shots in mid-air, at most 0.5 s control, even in a chain. |
| 03.61–62 | Part · [one counterblow](../server/src/sim.rs#L402) | C-09, I-08. One follow-up attack is strengthened. An expensive tip requires an exposed joint and erases no living target. |
| 03.63 and 04.13 | Choice · no motor vehicles | V-03, M-05. Animals, lines, runners and physical transport. No flying automatic weapons or motorcycles. |

## 04 · An evening with four friends

| Source | Current state | Requirement and test |
|---|---|---|
| 04.07–12 | Part · [combat factor 0.55](../karna/src/kropp.rs#L148) | C-08. Rain, jumps, hits, shots from a wall, lost grip and rescue. |
| 04.13–17 | Part · animals have different traits | M-04, M-06. The first wild horse, fear, breeding, the draught animals of the sand and two to three herders. Test ground that makes the choice a poor one. |
| 04.18–20 | Basis · [five nearby](../server/src/sim.rs#L457-L464), [timer](../server/src/sim.rs#L782) | M-03, M-05. Five different actions. Blacktide Courser requires low health and a chilled joint. No one owns it after at most 180 s. |
| 04.22–29 | Part · [six pairs](../karna/src/samhalle.rs#L6-L72), [the menu](../spel/skript/menyer.gd#L495-L504) | S-02–04. The limits 33/67 in the rules and 30/60 in the client must be reconciled. At 65 they currently give different answers. A robbery from 90 gives 84 and no immediate break in the baseline. |
| 04.31–34 | Part · [template 0](../karna/src/instans.rs#L16-L46) | D-02. Protection, simultaneous parries and burnt vines. Measure where a misdirected beam ends up. |
| 04.35 | Part · moving walls | D-03. Mechanical influence and changes of path even when the party is split. |
| 04.36 | Part · [guards and alarm](../server/src/sim.rs#L615-L640) | D-04. Food, sound, beams and ten mobile reserve guards. The alarm changes the risk of the layout. |
| 04.37 | Part · darkness | D-05. Hand over light, put it out, find another way and get it back. |
| 04.39–43 | Open as a whole | S-03, G-04, D-05. Mixed group, simultaneous contributions, valuable loot and a breach of agreement on the return. Measure the decision after the exit. |
| 04.01–05, 31–33 | Part · [four smaller and five larger templates](../karna/src/instans.rs#L16-L132), [shared shield logic](../server/src/sim.rs#L796-L817) | D-01–12. Fourteen smaller outings and seven raids in the target. Distinct conditions for success and group trials at both sizes. |

**Technical barrier to the expansion.** The [save format](../karna/src/proto.rs#L78) has room for 16 marked encounters. The plan requires 21. Also test that a new dungeon after the five old raids gets the right group size, classification and reward. See [DUNGEONS](DUNGEONS.md) for tests with older save files.

## 05 · Actually being able to try an idea

| Source | Current state | Requirement and test |
|---|---|---|
| 05.01–10 | Part · [explicit species](../karna/src/data.rs#L81-L104) | M-02–04, B-02. Load capacity, refusal on uphill slopes, flight, tackling, swimming and grip must work from the body. |
| 05.12–15 | Basis · passengers and gliding | M-02–05. One friend balances and shoots while another rolls. Sled with three fellow travellers, sand, snow and voluntary jumping off. |
| 05.17–21 | Basis · [player follows a body](../server/src/sim.rs#L259-L269) | M-05. Sleeping giant with a grip point, five local positions on a wandering back and being towed behind a diving animal. |
| 05.23–26 | Part · shield riding | M-05, I-03. A melting shield sole makes a measurable difference. Test snow, sand, a hit against a shield wall and a protected bystander. |
| 05.28–35 | Part · [tamed species is saved](../server/src/hjarta.rs#L323) | M-06–08. Individual, whistle and limited grip. Lose the connection, fall, recover the individual after a restart. A wild ride must never become permanent. |

## Deliberate trade-offs

- **Damage and mid-air shooting.** Attachment 03 describes double damage on a shatter. C-07 tests 2.5 from the game's existing rule and requires a heavy hit. Attachment 01 gives weightless arrows within a time window. C-04 limits the straight trajectory to the first 20 metres to give distant targets counterplay. A marked tailwind trail gives another five metres according to S-01.
- **Four peoples.** The original fighting styles are spread across cultures of our own, local infrastructure and free training. No single ethnicity has a monopoly on, for example, stealth or healing.
- **Betrayal.** The evening together requires a political turn. Local conflict after a broken seal replaces automatic world war after every robbery. Protection remains until the group actually splits. See S-03.
- **Full risk in the deep.** In the target, unfamiliar allies outside the group become valid targets there according to S-02. The [existing rule](../karna/src/strid.rs#L25-L34) gives allies protection. This is a proposed change that requires clear warning and a new test.
- **Movement.** Small or unwilling bodies can give way, flee or move a light object instead of a full-grown rider. Contact must have consequences. An invisible ban on a species fails.
- **Ownership.** Independent operation, older worlds and access to all experiences offline remain. If a new rule requires other people, a working companion solution must be shown too.
- **Added requirements.** W-08–12 and T-01–05 replace finite geography as the goal. A-01–07 concern reference images and models. N-01–04 govern all new names. B-01–06 and I-01–08 make field studies and materials a professional track of their own.

## Source keys

SHA-256 for the submitted originals. The five texts are rendered as reviewable requirements above. The original files with external characters, names and sketches are not included in the game distribution.

| Attachment | SHA-256 |
|---|---|
| 01 | `8f1b05a235bc46a07df2b977d77b53527293de53e1921518ada87441dde011c6` |
| 02 | `551382fb284b4b600dc8201fda77c73865863f2065a421101bdf0f2ee015f606` |
| 03 | `2d025da284672e33b0dede13ec39b7c9fc6a23ee5f1ddc4aaaa86b5b5d8d1acb` |
| 04 | `334e33bee07c7473b6726559974fe09f8355e5c9fc1399943962927d0c83820b` |
| 05 | `62e66fd999c3d8d512323cc62d9e40159ea48268e5d2c33c0ac481da49221640` |

## Stage 1.5 · what still needs to be proven

[EC-01–14](EXPERIENCE_CONTRACTS.md) connect pictures and scripts with the earlier requirements. All the gaps above keep their status until a version-bound playtest says otherwise. The plan for Windows, Linux, macOS and Steam is added in [T-06](TEKNIK.md#t-06). Godot's export options, the absence of a Mac configuration and the separate local server must be reviewed together. In the report, distinguish between file check, launch test and actual play.

## 31 December 2026 · Stage 2.7 · P and W

The [street and threshold checks](STAGE2_SETTLEMENTS.md#checks) for protocol 11 cover the new port plans, farms, roadside stops, 1,277 round trips inside and 19 mounted stable visits. The Wispwater bog and the Ovenbird return flight passed after resiting. Evidence for the longer journeys and existing social tests stays separate. Recognition of each trade by sight, everyday use with inhabitants and a human visit across a restart remain open.

## 31 December 2026 · Stage 2.7.1 · P and W

The [Cityscapes checks](STAGE2_SETTLEMENTS.md#checks) for protocol 12 cover 1,596 structures, 241 shared boundaries, 1,572 walks, 19 stable visits and reload clearance over the high roofs. The nine architectural stops use the same streamed blocks as the game. The test environment denied network sockets. A complete host-backed visit and a visual walk at normal frame rate are still open.

## 31 December 2026 · Stage 2.7.2 · P and W

The [second survey](STAGE2_SETTLEMENTS.md#land-and-work) joins the original streets to twelve new districts. A session on the local server walked from a farm lane in Thimble Wood to a specific bed, saved, restarted and returned to the lane. The 235,522 distinct home and job pairs come from a planning test. Inhabitant identities, reservations across days, schedules and the cost of simulating a populated district remain open.

All 40,162 plots passed the client geometry checks with mean triangle counts of 2,819, 244 and 20 across the three detail levels. A short visit originally let native workers outlive the extension. Shutdown now joins the terrain, horizon and pending audio workers. Five successive headless runs covering settlements, vegetation and geography exited normally. These Linux checks used Godot 4.8 and a temporary build with the subset of Rust engine bindings required by the client, due to memory limits. The repository retains its standard dependencies. A full desktop build, normal frame-rate inspection and a new Mac package remain open.
