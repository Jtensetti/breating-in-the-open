# Combat in Veyr

**Design targets for the next build.** Unless stated otherwise, costs, timings and ranges below are settings for the first playtest. The code defines what works today. An effect is complete when a player can see it coming, intervene as it unfolds and explain the consequences afterwards.

> Put a friend in steel armour out in the rain. Give another player a rope and a bow. Let a third hear the first clap of thunder. If the obvious answer is always to shoot more arrows at the enemy, we have made too little of the storm.

## C-01 · From source to tool to point of impact

**Shared rule for Stage 2.** Nobody can breathe in elements. Anything moved needs a source, a carrier and a path to the surface it hits. This applies to players, inhabitants, companions and test bots in local worlds and on public servers. Veyr's own breathing reverses the wind. A panting rider and a guard drawing breath before a shout are signs of physical exertion.

Players start empty-handed. **Tab** advances one row in the table and wraps to the first row after the last. The numbers indicate order. At a valid source, **Q** gathers material and selects the corresponding tool. **Right mouse button** uses the selected tool. See [Help](HJALP.md) for controller support and rebinding.

| Mode | In hand | Source | Effect to try |
|---|---|---|---|
| 0 | Empty hands | None | No jet, even with water in the flask. |
| 1 | Hand bellows | Open air, select with Tab | A puff from the nozzle can set a bell clapper swinging. It grants no extra jump in midair. |
| 2 | Ember tongs | Fire or embers | Carry an ember to dry grass. Selected tongs holding an ember cast light in the dark. |
| 3 | Water flask | Liquid water | Put out a flame or wet a conductive surface. Steam cannot go straight into the flask. |
| 4 | Ice scoop | Snow, ice or a cold crystal | Chill a wet surface until it freezes. |
| 5 | Capacitor | Thunder plant | Discharge into a conductor. Follow the charge even if it reaches the bearer. |

**Quantity and ownership.** A large source fills a tool completely. A patch on the ground yields at most one portion. Each refillable tool starts with room for three portions. Seeds can raise capacity to four and then five under [P-01](PROGRESSION.md). Bellows compress ambient air and have no reservoir. Pressing Q without a source preserves both the selection and its contents. Switching tools transfers nothing. Resting and changing grip cannot refill an empty container.

**Gathering.** Show which source the player can reach. [Source selection](../karna/src/strid.rs) favours the ground under the aim point when looking down. Raising the view gives priority to the nearest fixed source in reach. An obstruction can stop the hand. The server decides what remains when the action takes place. If two people reach for the last portion, only one receives it. A rejected request gives no refill. A full tool can still be selected without consuming a small source. A lake supplies both people. Preserve the result across server node transfers and distinguish sources at different elevations.

**Use.** Aim the hand and tool. The player should be able to follow the material from the nozzle, tongs or rim of the container all the way to the obstacle. Each use of tongs, flask, scoop or capacitor costs one portion, even on a miss. An empty flask leaves no water on the ground. A prepared throw can be cancelled before release without consuming the item. Players can disable controller aim assist. It may slow the reticle over a visible silhouette. It must never pick an invisible target or track through terrain. Shared time continues while using the map, opening the backpack or switching tools.

**Reach and recovery.** [Tool rules](../karna/src/verktyg.rs) start at an outstretched hand. Embers, water and ice fall in flight. The bellows jet reaches a short distance ahead of the hand. The capacitor has short contact pins. Compare a close hit with an attempt from across the yard. Allow time for the hand to return. Switching tools never shortens recovery. Climbing, gliding, rolling, striking, eating and parrying occupy the hands.

**Feedback.** Cloth and particles show wind direction. Fire crackles, water darkens stone, frost forms a jagged edge and a charge raises fur. Show the tool name and quantity on selection or use. Explain a failed attempt where it happens. Avoid a permanent button guide. Test with sound off, in greyscale and with a teammate who sees only the hand movement and its effect on the world.

| Body | What the player understands | How it changes a decision |
|---|---|---|
| Hearts | One full heart is 20 health. Thin outlines show capacity temporarily lost in The Underfold. | Eating needs cover, steam needs positioning, rest needs light. |
| Stamina | Starts at 100. Movement, shooting, parrying and gripping consume it. | An archer must save stamina for landing. A rider who lets go may still have time to deploy the wing. |

**Two equipment slots.** Body and hand each grant effects. Tool selection is independent of armour and weapon. Gear and training together grant a special technique under [PROGRESSION](PROGRESSION.md). Everyone can pick up a bow, carry a shield, chill water and throw a prepared dose. Doors never check role names. Players of every origin can perform the same physical actions.

## C-02 · Ward

A Ward chooses the path an attack can take. The player can hold an attacker back while others work, but metal collects charge and a planted shield can get in the way when the floor gives out.

- **Bellstroke.** Strike hammer against shield for 18 Stamina. Enemies within 9 metres that hear it register the impact point as a new threat for four seconds. Anyone already committed to a heavy movement finishes it. Deaf enemies respond to a jolt through the ground. In PvP the opponent hears the signal and can go around. Players retain control of their camera and target.
- **Set the Line.** Plant the shield in soil or a crack. The player can pivot it through a 70-degree sector and catch a charge with support from behind. Sand gives way. Ice can crack. Hold until the strap stretches and a rivet flashes. A well-timed strike restores 12 Stamina. A trained Ward also recovers Stamina 25% faster for two seconds after a successful block. The next block refreshes the duration. Passive shelter behind the shield gives no refund.
- **Turn the Blow.** A basic parry opens a 0.25-second window to redirect the blow. A trained Ward with a hammer gets 0.35 seconds. Shield angle determines where a beam goes. An early block absorbs the impact at a stamina cost. A late strike lets it through. Another player can catch a stray reflection.
- **Weapon choice.** A two-handed grip adds weight and breaks brittle materials. It costs the protection of the shield arm. A spear can brace against a ledge. A physical barrier can also catch a friendly arrow in the back of the shield.

**Test.** Play the same attack twice. First, send the charging enemy into an open furnace. Then move the shield late so hot iron pours across the escape route. Change only angle and timing.

## C-03 · Weaver

A Weaver works with what is in the room. The ring at the staff's tip stretches sideways under load. Anyone leading three others across ice has also given the pursuer a bridge.

- **Thread.** Secure a fabric duct to an open vent. Use the staff ring to aim its mouth at a sail, flame or cloud within 12 metres. Stretching the fabric costs 10 Stamina and holding against the pull costs 6 per second. Falling vent pressure lets the cloth sag. A door closing across the flow breaks the connection. A teammate can take over by catching the same draught before release.
- **Overdraw.** Hold the staff until the ring closes, up to two seconds. An extra portion from the connected tool broadens the effect. An extra bellows stroke can increase the mass lifted instead. An overheated staff loses the ability to overcharge until it cools. Rinse it in a brook, make steam over a thirsty party or wait for it to cool. A trained Weaver can overcharge twice before cooling. On the third attempt the metal sounds a warning. Basic tools still work.
- **Changing course.** A thrown returning tool can carry an ember outbound and go out in water on the return. Check collisions in both directions. A closing gate leaves the tool on the far side until the player retrieves it or leaves the encounter.

**Test.** Reverse an enemy projectile with stored impulse and move a steel-mounted conductor during a lightning attack. Two trials with different masses should produce different paths without the encounter code knowing the objects' names.

## C-04 · Windshot

Bow and spear share the hand slot. Players can see the bow draw, arrow trajectory and wind drift. The spear works at close range or can be thrown through a buckle to secure a line. Depth, angle and run-up determine whether the anchor holds.

| Choice | Advantage | Cost and counterplay |
|---|---|---|
| Long Draw | A steady shot reaches a small, distant fastening. | A full draw takes 1.2 s and costs 8 Stamina. Move cover when the string sings. |
| Split Nock | Three shorter shots can cut three ropes in one sweep. | Three arrows, 12 Stamina and a wide spread. A body takes only one full hit. Further hits deal no additional bodily damage. |
| Still Arc | For 2.4 s during free fall or gliding, draw speed increases by 40%. Arrows fired in this window have no gravitational drop for the first 20 metres, or 25 with the guide feather in Skeld under S-01. Crosswinds still apply. | Requires a tensioned spring support at launch. Shots cost double in the air, including Split Nock. Resets after two seconds on solid ground. A shove or lost sight line can waste the whole window. |
| Elemental Fletching | Prepare the tip with ember tongs, ice scoop or capacitor. The first surface hit receives the contents. A charged arrow in water can reach an opponent behind a shield. | One portion from the chosen tool on top of the shot cost. A wet archer in the chain also takes the hit. S-02 protection applies to the whole chain. |
| Kiln Needle | An expensive arrow cracks an exposed ceramic joint on a construct. | One tip consumed per attempt. Ordinary arrow damage against flesh and players. No instant execution. |

Weak points are hit surfaces on a moving body. Losing a locking pin folds a wing. A hit to an exposed eye forces the head aside. Climbers and melee fighters can reach the same weak point if the party holds the head still. A shot through the body must never hit the eye on the far side.

**Test.** Two clients share one timeline during Still Arc. The archer gets two Long Draw shots for 32 Stamina. The observer continues jumping at normal speed. A missed arrow can hit the rope behind the target and change the situation.

## C-05 · Steamer

A Steamer reads the wind and prepares the next move. The player throws the contents of a ladle, heats the mixture and steers the cloud. A cloud under an enemy heals that enemy too.

| Preparation | Use | Tradeoff |
|---|---|---|
| Clear Broth | One dose makes a puddle. Fire creates a healing plume for four seconds, restoring 5 health per second of contact. | Anyone running straight through gets only the time their body spends inside. |
| Saltwake | Throw into the wind so the team can catch up. Restores 6 Stamina per second for up to three seconds. | Cannot restore a lost grip after a fall. Another player can aim hand bellows at the cloud. |
| Hearthmilk | Warm mist thaws and reduces further cold exposure. | It may also thaw the platform under the party. |
| Cold Brew | Cools overheated gear and dampens flames on bodies. | Wet metal wearers need a safe path away from lightning. |
| Borrowed Heart | A prepared brew grants one extra temporary heart for 20 seconds to anyone who stays in the plume for two seconds. | Refreshes the same heart. Multiple ladles cannot stack extra hearts. |

Each throw uses a prepared portion. Anyone can throw a bottle. With a ladle and training, a player can split a portion into two smaller throws, each lasting half as long. Fire and water still produce natural steam with an empty pack. For clouds of the same kind, only the strongest simultaneous effect applies to each body. Assistance aimed at a particular player follows [SOCIAL](SOCIAL.md). Physical steam affects everyone in the cloud.

**Test.** Let a short throw into the wind save a retreating Ward. Reverse the wind for the next attempt and let the same throw save the pursuer. Report where each body stood in the cloud and for how long.

## C-06 · Four ways to change a room

Each proposed technique requires a prepared device. Specify what supports the load, where the energy comes from and how the device can break. Basic operation is available regardless of training. Limits still apply when an object crosses a cell boundary or changes hands.

| Technique | Terrain and creatures | Against a player and possible responses |
|---|---|---|
| Spring Catch | Hook a loose body with a spring line for up to 4 s. The other end needs a load-bearing anchor. Up to five blows store motion along their strike vectors. An ordinary small enemy can be held for three seconds and breaks free on the first hit. Large bosses can only be slowed during a telegraphed move. Launch a stone, arrest a falling counterweight or reverse a boss projectile. Marks along the spring show tension. | Players cannot be stored as projectiles. A precise interrupt lasts at most 0.5 s. Show trajectory and release time. Strike from the side to redirect or seek cover. |
| Iron Current | Connect the capacitor to an iron-core coil and pull on magnetic material. Starting the coil uses one charge. Resisting the pull costs 8 Stamina per second. Move an iron-bound barrel or a lightning conductor with a steel base, turn an iron gate or pull a loose weapon from a creature's weak grip. | Equipped items stay with the owner. An exposed metal weapon can slow movement by at most 15% for 1 s or cause a lateral shift of at most 0.7 m. Drop the block, sheathe the weapon or break line of sight. |
| Rime Lift | Set out a folding mould. Use one portion from the ice scoop to freeze water into a pillar up to 2.5 m high. Rain or a spilled scoop makes a lower slab. Lift a raft, catch a beam or create a foothold. | Water bubbles for 0.8 s before rising. Fire, heavy blows, ramming and pressure waves can topple the pillar. It must never trap a body inside a solid surface. |
| Burst Pod | Use hand bellows to pressurize a loose vessel. Pull a line to open the valve from a distance. Break visible cracks, fell trees, fling loose parts or move steam. A Weaver can add one portion from another tool and prepares the next vessel in three quarters of the normal time. | A growing glow, three clicks and a visible tremor give at least 1.2 s of warning after activation. Low direct damage and a distinct shove. Roll it away, shield it off or strike the valve to vent it. |

Initial test limits per player are one tethered body, two ice pillars and one pressure vessel. Give the oldest pillar a visible thaw period before replacement. Players cannot silently retract other people's bridges. Sum impact impulses in three dimensions. Opposite blows cancel and greater mass reduces speed. Compare the same five blows against wood, stone and a fixed mountain. The last should produce recoil alone.

## C-07 · The world as a teammate

The engine already has material reactions in [kemi.rs](../karna/src/kemi.rs). Keep these as the common basis for terrain, instances, settlements and combat. An action that always needs a specific character on a marked spot needs another path through the material rules.

| Starting state | Player intervention | Observable consequence | Risk |
|---|---|---|---|
| Dry grass below a cliff | Fire, then a crosswind | A travelling updraft carries a glider past a guard. | The same fire reaches the rope bridge. |
| Wet ordinary enemy | Cold, then a heavy blow | Freeze for up to 4.5 s, a single shatter for 2.5 times base damage and knockback away from the impact. | Striking early wastes the setup. |
| Giant in water | Chill the load-bearing joint and attach a line. | It slows and shifts its weight. The party gains time to climb. | It never freezes solid for an entire attack. |
| Metal raft in rain | Move a conductor and bring the capacitor close to the stern. | The chain jumps between conductive or wet targets within 9 m per hop. Each target takes at most one hit per discharge. | The charge can return to the shooter. |
| Smoking slag | Water or cold, then a blow or ram | The slag becomes brittle. A hole opens. | Water on fire can make steam that hides the next warning. |
| Flooded passage | Freeze a bridge or pump water away using a taut sail and a draught. | Both routes let the party advance. | The dry route takes longer but leaves an escape route. |

**Difference from current code.** In `slag`, the generic branch for a frozen body already deals 2.5 times damage without checking impact weight. The requirement here allows a light hit to crack the surface while preserving the opportunity for a heavy strike. Keep existing tests and report conflicts before adjusting the rules. A shatter consumes one freeze, even when two blows land simultaneously.

## C-08 · Height, grip and stamina

Outside combat, vertical climbing costs 8 Stamina per second. Shiny rainwater on exposed stone signals poor grip. Rest on a ledge, choose a drier route, freeze the drip or ask someone to hold a rope. Combat uses 55% of the base cost. Brief changes of grip cause no random slips. A direct shot or pressure wave breaks the grip on impact. After falling there is a brief chance to catch a projecting edge or open the wing.

An exhausted glider descends more steeply. An untrained swimmer can cover a short distance for 4 Stamina per second. A wet climber reaching a copper spire stays wet through the change in movement mode. For shield surfing, towlines and riding see [MOUNTS](MOUNTS.md). The basic rules exclude flight engines and autonomous weapon platforms. Passengers aim, load and absorb recoil themselves.

## C-09 · Counterplay and acceptance

| Limit | Test that must catch an oversimplification |
|---|---|
| Eating takes 3 s. The first bite at 1 s consumes the food. Finishing the meal gives 30 s of satiety. | Interrupt at 0.9 and 1.1 s. Neither heals. Only the second costs food. Open the menu during a swing and verify that time continues. |
| Freezing and direct interrupts on players last at most 0.5 s followed by at least 2 s of protection from another lock. Direct interrupts on a colossus have the same limit. Otherwise it can be slowed during an interruptible move. | Three attackers alternate cold, lightning and stored impulse. The victim must have time to move and respond. Measure a boss's telegraphed mechanical recovery after a broken shield separately. |
| A well-timed dodge grants a counterstrike. | Send two quick blows after a roll. Only one gets the bonus and the opponent can still parry it. |
| Damage permissions apply throughout the causal chain. | Roll a charged barrel from a combat zone into a sanctuary. Also test chain lightning, ramming, falls, shield surfing and a shattered platform. No player can move a protected person into lethal terrain. |
| No class check may decide the outcome. | Change equipment between trials, keeping the same origin and position. Protection, reach, sound, grip and resource costs may change. The basic interactions remain available. |
| The server determines distance and timing. | Repeat a coordinated strike with 100 ms latency and 2% packet loss, including across a cell boundary. No duplicated dose, hit or reward. Both clients must see an understandable result. |

**Tool countertests.** Start empty-handed and try the right mouse button without a source. Try gathering from open air and over steam. Select the bellows and try them against the bell and during a jump. Fill tools at the brook and campfire, cycle through them several times and spend the last portion. Try lighting the way with the ember tongs before and afterwards. Have an inhabitant and a bot compete for the same patch. Repeat across layer and node transfers. Fail the trial for duplicate extraction, free refills, an effect from an empty tool or an action available only to an automated character.

In human tests, run a silent round before explaining the rules. Ask each participant who changed the situation, what looked dangerous and what other solution they would try. If only someone who read the design can explain how the group survived, the world needs clearer feedback.
