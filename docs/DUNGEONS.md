# Dungeons & Raids · Paths through Veyr

**Stage 1, content design.** D-02 through D-05 and D-07 through D-11 propose ways to develop the first nine templates in [instans.rs](../karna/src/instans.rs). The new names and sequences describe planned encounters. They do not indicate that these levels are complete. D-06 and D-12 extend the roster. Keep the existing numeric templates 0–8 for saved worlds. Append new IDs using a versioned migration.

**Templates and creatures have distinct identities.** In the original code, the `W` marker selects a boss by template index. When moving to the new encounters, keep templates 4, 5, 6, 7 and 8 tied to Kharoven, Merrowen, Skeld, Tavara and the finale respectively. Stop deriving creatures from the index. Template 5 needs a separate persistent record for Admiral Venn, template 6 needs three bodies sharing one encounter state and template 7 needs an explicit reference to the thunder creature. Save the version of each attempt in progress so a previously defeated boss cannot award the same chest twice.

**21 encounters exceed the current save format.** [JagMer](../karna/src/proto.rs#L78) uses 16 bits for completed templates. [The server](../server/src/hjarta.rs#L355-L374) sets one bit per template and uses the order to identify raids, regions and rewards. [The client](../spel/skript/menyer.gd#L347) fills five slots before template 4 and eight from there on. The very next small dungeon after template 8 would already have the wrong group size and classification before we ran out of bits.

Introduce a stable encounter ID, version, group size, type, reward source and optional link to a pillar or the finale. Keep separate records of encounters completed per player and cycle rewards already granted. Run the migration on a copy. Read old bits 0–8 exactly once. Never convert a completion into a new reward. Test old template 8, new five-player dungeon 9, the 15→16 transition and the final raid in every menu, after reconnecting and in an offline world. Replaying an encounter must never wake the wrong pillar.

**Built on 1 January 2027.** Templates 0–3 end with a leader in the last chamber, marked `W` in the same maps. [LEADERS](../karna/src/instans.rs) holds the name, the body and the shield. Each body keeps the behaviour it has elsewhere, so the four fights differ. The shield is one of the four knots from the doors of the halls and returns eleven seconds after it breaks.

| Template | Leader | Body | Shield and its answer |
|---|---|---|---|
| 0 | Marn, Keeper of the Pour | Grudgeback, charges and swings | Molten. Cool it, then strike |
| 1 | The Watching Lintel | Beamer, stands still and sights along the floor | Frozen. Carry fire from the hall before |
| 2 | Velket the Listener | Shade Warden, hunts by sound and calls the others | Silent. Carry a spark from the thunder plant |
| 3 | Old Moth-Eater | Bellower, spits water at the lights | Burning. Water or snow |

Marn's vat, Velket's net and the chase after the brightest light below are still plans.

## D-01 · Players, place and responsibility

Plan for five players and 20–40 minutes per dungeon. A raid should take 8–16 players 45–90 minutes with time to regroup between sections. These times are hypotheses for playtesting. A solo player can bring companions. They use the same tools, take the same paths and lose their grip on the same stone as the group. The player points out a place and issues a simple order such as *Hold*, *Follow*, *Catch* or *Release*. If a stone is too heavy, the companion must be able to show why without teleporting.

**Outside the entrance**, always provide a small example of the physics ahead. A sack catches the wind, a jetty tips under a load or an animal disappears into a wall. A trial in the open world must teach something players can apply inside. After failure, the group can start again at the last camp it secured. Essential consumables must never run out permanently. Open shortcuts and stable bridges persist within an attempt. A voluntary restart resets local objects and can never replenish loot already awarded.

**Two solutions are the minimum test.** Read motion, temperature, load, sound and sight lines. Let an unexpected third approach work too. An encounter fails review if a check for the right role, an exact headcount or a prescribed recipe takes the place of physical conditions. When two jobs need doing at once, the sequence of events must show two distinct actions.

**Group size changes the work.** Test two crews with 8–10 players, three with 11–13 and four with 14–16. Open more connections, distribute loads and introduce overlapping tasks. Tune boss health cautiously after measurement. The need to cooperate must remain apparent when all damage to the boss is set to a constant value. A new participant takes over a task at the next safe point. After a disconnect, a companion can maintain the current grip but cannot make the next decision alone.

## D-02 · The Bellfoundry

**Kharoven, near Old Kettle · template 0.** The village has stopped receiving new alarm bells. A row of casting moulds stands open to the sea in the canyon. A note carried on the wind precedes a sharp beam that jumps between polished surfaces. A half-scorched banner outside the entrance shows the path of the first beam.

1. **The Pouring Walk.** Try taking cover behind a stone cart. Light climbs the rim of the mirror for 1.5 s before it fires. One player angles the first beam towards a second shield that bounces it onto a rope. Another group might roll the cart along the track, with two players braking on the descent and one cooling the axle.
2. **The Root Kiln.** Vines have grown through the holes in the bells. Burn the roots downwind while a friend cools the support cable, or break the brittle clay mould away and lower the entire bell by hand. The path of the fire determines whether an updraft can carry anyone to a hidden storeroom above the kiln.
3. **Marn, Keeper of the Pour.** Marn recasts his armour beneath a suspended vat. Two quick blows and a drawn-out third signal the pour. Pull the vat aside with a counterweight or get Marn to punch a hole in the cooled channel himself. A player who opens the side outlet in time saves a stranded friend but also fills the escape route with steam.

**Afterwards.** An intact clapper can go back to Old Kettle. A cracked one yields a casting pattern instead. The choice changes the sound of the village for the rest of the cycle. If a reflection goes astray, the rope lands within climbing reach and the other route remains. Also test with a party that has no Ward and one that wants to save both the support cable and the storeroom.

## D-03 · The House That Walks

**Merrowen · template 1.** On the shore, five doormats lie before a single door. The next time the house sets its foot down, the door stands on another mat. The walls shift as the building breathes. Weighing down a hinge affects the movement locally.

- In **The Bent Hall**, scuff marks on the floor reveal the next position of the wall. A player outside can see the whole sequence reflected in the lake. Others can weigh down a plate with cargo or freeze a moving hatch. Mark a door with soot and watch it travel with the wall.
- In **The Linen Press**, hands of wet cloth seize feet, packs and ropes. Drop the bag, dry the grip with heat or have a friend pull the entire washing line free. Cutting every hand leaves more loose cloth in the drain and raises the water level.
- At **The Fifth Landing**, the group needs two staircases to meet while the house walks. Distribute weight across two floors or turn the floor into a raft and ride it up. The lookout moves last. A scout left behind can swing across on a curtain cord.

**Wrong turns and rewards.** A staircase facing the wrong way leads to a crawlspace where a stranded player can crank the group back into reach. A model showing the house's true direction of travel belongs in Brindlewick. Try turning the same staircase in two phases of the wind. Verify that objects, characters and shadows follow the wall without getting trapped inside it.

## D-04 · The Blind Menagerie

**Tavara · template 2.** A collection of rare animals must be moved out before dawn. The lead guard wears a blindfold. The ten reserve guards can see perfectly well. The gate to the loading dock opens when the counterweight of the cage lift comes free.

1. Read the direction of patrols by watching the birds turn their heads. Throw fruit into a tin dish, move a creature that muffles sound or hang beneath an empty overhead crane. A character with a heavy pack makes the timber beams creak. Animals that have been fed may follow and give the group away.
2. A raised hand and a 1.8 s intake of breath precede the alarm. Drop a curtain, break line of sight or cover the bell. At full alarm, ten guards leave their quarters and move towards the sound. Their vacant posts open a new route across the roof. Lose them behind two doors and open the cages before they find their way back.
3. **Velket the Listener** locates the last sound and fires a net at it. Guide the net over the counterweight or have a teammate ride out with the caged animal while two others hold the lift brakes. Knocking Velket down alone saves no animals.

**Test.** Play quietly, play through an alarm and then try brute force. The third attempt must still require a usable transport route. A frightened animal heads for the next quiet hiding place and can be coaxed back. The animals' tracks lead to a rest stop in Tavara.

## D-05 · The Last Lantern

**Skeld · template 3.** Treetops hide the sky. One player can see the map when the lantern comes close to the bark, but the same light draws insects to the group. The bearer must sometimes pass the flame on.

**On horseback.** The wide approach fits both a Brindlehorn and a Bellowram carrying two riders. The span of the horns determines whether the old trail is passable. One rider holds the lantern while the other steers beneath the branches. A smaller horse can jump a root where the larger one must turn back. A player on foot can reach a rope at the fork of a tree and raise the hanging load. Lead the animals all the way out or tether them at a safe gate and collect them before leaving. Test splitting the party just as the owner of the gate disconnects.

- **The Wick Road.** Shoot seeds between the trees to carry the light forward. Alternatively, one player leads with the lantern a short stretch at a time while the next cuts down hanging resin. Lumps of resin float on the water as they burn.
- **The Black Ford.** A crosswind bends the flames before each one goes out. One player shields a flame with a buckler, another builds a windbreak of ice. The group can also open a sluice and let the current carry burning resin ahead. An extinguished lantern leaves a warm wick that can be relit at the green glow of the fungi.
- **Old Moth-Eater.** A heavy body follows the brightest light. Lead it away from the nest or freeze the ford, break the ice with a heavy blow and pull the captured bearer clear. Throw a healing dose where the rescuer will land. The vapour can also heal the pursuer.

**Back outside.** A trail from the nest leads to a guarded lookout. Flags and available paths reveal the current diplomatic situation before the group steps out. Test an alliance falling apart during the trip as described in [SOCIAL](SOCIAL.md). No PvP damage inside the instance. Carry a still-glowing wick out and try it at the dark roadside beacon before choosing a route. A second path through the forest remains open. Test without sound to ensure players can still anticipate falling nets and failing lights.

## D-06 · Ten more outings for five

Each of these ideas poses a question to explore through play in a future level. Each needs a blockout, a failed attempt and two witnessed solutions before it can count as finished content. Discoveries add routes, stories or crafts.

| Place and warning | First route | Another route, recovery and discovery |
|---|---|---|
| The Drowned Abbey · Merrowen. Bubbles rise from the organ before the tide comes in. | Dive in shifts and keep an air pocket alive with the bellows. | Seal the leak with ice and rise with the water into the choir. The bell rope reaches the surface and a choir book reveals the next safe ebb. |
| The Crooked Mile · The Common. The shadows of the signposts turn. | Two scouts take bearings between fixed towers while three others lead freight through the fog. | Follow an old drainage ditch upstream. The water washes lost travellers to the mill with a toppled toll sign. |
| The Orchard of Teeth · Kharoven. Stone fruits rattle before the bite. | Guide a burrowing animal between the roots while someone gathers ripe fruit. | Warm the sap and weigh the branches down with rain. Closed jaws open with the next gust. Find a pit to start a new orchard. |
| The Salt King's Larder · Merrowen. The salt vaults drip white. | Dissolve a lock and catch the falling shelf. | Shift the weight with the winch and walk dry-shod through the cargo hatch. A cracked brine pool leaves a swimming route to a preserving recipe. |
| The Hanging Village · The High Drift. Houses tilt as the ropes tighten. | Distribute weight across three footbridges and carry a family out. | Tie the roofs together and glide with the wind. A broken bridge becomes a rescue ladder. The residents show the group the sheltered side. |
| The Burrows of Morrowick · The Common. Dust rises from the wrong hole. | Track the tunneller through ground vibrations and open a second airway. | Lay a scent trail and steer it around the camp. A collapse leads to a side passage and the animal's old den. |
| The Thirteenth Well · The Underfold. Droplets fall upwards. | Lower a heavy basket against the current of air by alternating the brakes. | Shut two side vents and ride the reversed airflow like a lift. A net catches a dropped basket. The wall bears an older waterline. |
| The Gilded Asylum · Tavara. Copper trim vibrates before each lock engages. | Move a grounding conductor while others hold the grilles apart. | Place a conductive cart in the corridor and route the surge past every room. A triggered lock frees a caretaker who knows the service passage. |
| A Mouthful of Earth · The Underfold. The floor pulses underfoot. | Ride across the back of a sleeping giant and remove a stone rubbing against a joint. | Rock the ground out of phase with heavy landings. An awakened giant shakes the group into an older quarry where the same joint is accessible from below. |
| The Cathedral Beneath the Lake · Merrowen. The panes darken before each pressure wave. | Aim sunlight through three moving windows to melt the wax in the gate. | Reverse circulation in the heating pipes. A broken pane opens a route to the surface. The image in the window restores a name erased from The Still Accord. |

## D-07 · The Crucible of Kharoven

**Template 4. Orrek, the Ever-Burning.** The group meets at the foot of the mountain. Generations of smelters have cooled the metal with the same water that flows on to Old Kettle. What the group releases during the fight determines which route the workers can use for the rest of the world cycle.

**Prelude.** An open miniature channel shows what a fully open sluice does to a cracked mould. Workers on the gallery can be rescued along a dry haulage track or by updraft before Orrek wakes. Rescued workers can later call out which channel will overpressurise next. Always retain the visual signal.

| Phase | Sign and shared task | Consequence of a mistake |
|---|---|---|
| 1 · The Draw | Orrek inhales. Chains pull towards the centre for three seconds. One crew secures the players' ropes while another opens the upper hatches. Alternatively, the group fills a counterweight with cooling water and backs away with it. | One crew lands on the lower work platform. A new route climbs the back of the channel from there. |
| 2 · The Pour | A bright line runs along the shoulder. Guide hot slag into a mould and cool it when the surface stops flowing. A prepared ram or heavy blow breaks the brittle surface, bringing down one of Orrek's yokes. | Cooling too early seals the channel. Open it with heat or send a loaded counterweight through the blockage. |
| 3 · The Bell | The yoke hangs in the path of the bell. Catch the strike on two angled shields or build an updraft so a climber can free the locking pin. A third player keeps the exhaust away from the rescue line. | If the bell cracks, its note can no longer guide the group. The shadows of the plumb weights still show when to pull the pin. |
| 4 · Open Air | The whole floor shifts as the last yoke falls. Keep an air duct open while the final crew brings the workers out and restores the draught through the pillar. | A blocked duct triggers another intake of breath. Lost work platforms return only on a local restart. |

**Scaling and review.** With 8 players, two crews use two of four channels. At 16, all four channels carry loads and two crews can trade water between them. Victory must be possible at either extreme and with one fewer shield than the first strategy used. Also try sharply increasing all weapon damage. Without airflow, the pillar must remain choked. An intact bell brings a distinctive chime to the group's workshop. A shattered one yields a casting mould with a patina. Both choices can be revisited.

## D-08 · The Sea That Swallowed Heaven

**Merrowen · template 5.** Beneath a shipyard, a fragment of an island from The High Drift hangs caught in a chain. Its lift drains the lake with every exhalation. The shadow of a keel on the ceiling reveals how high the water will rise.

1. Divers free anchors while the deck crew keeps an air hose clear. Add ballast to the wreck to reach a deeper entrance before the water turns.
2. When the timber starts to creak, the island rises. One crew follows the flag halyard up while another rides a makeshift ice raft. Move the stone off a cargo boom or burn the dry hawser when everyone is ready.
3. **Admiral Venn** draws his last chain through two masts. Force him to cut it with his own ram or send an electric shock through the winch at the foot of the mast. Save a wet crew on the wrong side by using wooden rafts to break contact.

A missed dive brings the player up inside a capsized hull with reserve air. Larger groups face more open hulls and an equal number of leaks to divide among them. The freed island casts a new shadow on the ferry route. Show that both dry and wet strategies can restore the pillar.

## D-09 · The Court of Hollow Kings

**Skeld · template 6.** There is no single body whose health the group can drain. Three empty suits of armour repeat the most forceful movement they just witnessed. A heavy hammer in one hall can spell disaster in the next.

1. Snow falls from the ceiling in the shape of the next reflected movement. Have one crew demonstrate a slow, aimed strike that another crew ducks under to break a frozen door.
2. Two halls must coordinate climbing and loads. A reflected shield can serve as a platform, or an ice pillar can deflect a blow into a lock. Warm breath fogs a mirror and prevents the next copy.
3. Make at least two suits of armour bow towards a common centre. A hidden air duct opens. Lure the third onto a frozen bridge or disarm it when it mirrors an empty hand.

A misdirected attack cracks the mirror and leaves a single echo in the shards. The shards can be moved. More groups mean more sight lines between the halls. Try putting weapons away before the final step and disabling all audio cues. A restored hall reveals the original line of succession in the ice.

## D-10 · The Mother of Thunder

**Tavara · template 7.** Follow the herd into a storm whose centre moves. The most valuable resources here are dry islands, movable conductors and a ground route for the young animals.

1. Fur and flags rise two seconds before a discharge. Place conductors in the lee or drive a cart loaded with metal between two dry ditches. If the conductor disappears, a Ward in metal can take its place under cover.
2. Open three paths through the growing rain. Players on the ground can move dry straw bales while gliders cut down wet ropes, or reverse the process by shooting ropes across the field and letting the animals pull the bales.
3. When the last calf has a clear path, guide the centre of the storm to the pillar. Lay a chain across the ground or ride a winged creature and anchor a catch line at the top. Injuring the mother makes her more cautious and increases her distance from the herd.

A missed strike turns the herd towards another ford. The next warning must be perceptible from the same distance. Extra crews must cover more sections of a longer herd. Verify that the storm can be resolved entirely from the ground and that the animals can actually follow their route. The player's keepsake is a clasp whose threads stir before a storm.

## D-11 · The Last Exhalation

**The Underfold · template 8. The First Breath.** Four regional pillars open the way at Old Survey. A freight basket with ropes precedes the first drop. Players who join after the opening need not have taken part in all four victories.

- **The kneeling.** Shift the colossus's weight over one supporting leg. Guide a sweep towards a buttress of rock or load a hanging bridge with the group's own weight. A long sigh and a sinking shoulder signal the window for climbing. Reducing health to zero alone can never free the colossus.
- **The ascent.** One crew secures a path from hand to shoulder while others read four bands in the rock. A standard playtest starts with 18 seconds on one knee, as on the current server. Catch lines, ledges and teammates can save a late climber.
- **The bands.** Melt or shatter the ice. Smother fire with water or cut off its draught. Cool slag before a heavy strike or ram. The last seal conducts a discharge or breaks under a heavy counterweight. The body has no endless supplies. Players on the ground must find new ways to deliver whatever is missing.
- **The release.** As the bands come loose, air moves through the chest. Keep a passage open. Aim the hand bellows at the opening and squeeze them together, or let a prepared pressure chamber respond to the first breath. The sound travels across all three layers. The colossus stands and walks away. Every player present regains a safe route to the surface.

**Difference from the playable version.** In the [current server encounter](../server/src/sim.rs), the climber must use tools and strikes on the materials of the bands. The encounter ends when the fourth band comes loose. The separate airway challenge above is a design goal for EC-10.

A freed band stays loose through the next kneeling within the same attempt. Require support from both heights even with eight players. With sixteen, rope teams can climb on either side. If another group has already freed the world, the next group can finish its encounter and claim its own rewards without extending the cycle.

## D-12 · Two more raids and a shared review

**The Choir Below.** A distant valley in The Underfold responds to sounds players make in The Reach. Inside the instance the group splits between a copy of the upper valley and the resonance chamber below. The first crew moves bell weights, the second directs the echo through water. A wrong note draws rings in the dust where the next collapse will occur. Silence the whole choir with wet cloth to climb through the throats, or make the out-of-tune voices cancel one another out. A cracked drum opens the way back. Each extra crew gets a separate voice with a timing offset. A preserved echo can be played at home.

**The Palace of Unfinished Things.** A structure in The High Drift takes shape from whatever visitors put down. Begin by building a floor of doors. The next hall reuses everything left behind, including any cover that gives the enemy. Carry everything and risk tipping the vault under the weight, or release the wind so the floor folds into a bridge. As shadows start to lengthen, gravity reverses. Veils catch dropped items, which can be retrieved from beneath. With more crews, one bridge must carry the next crew's load before they can secure their own vault. Build an unfinished miniature at home with the silhouette of the final solution.

The two extra raids bring their own stories and crafts. They leave the number of regional pillars unchanged.

| Required test for each new template | What to record in the test log |
|---|---|
| Five in each dungeon, eight and sixteen in each raid, 100 ms and 2% packet loss | Attempts per group size, failed sequences, recovery and actual routes to victory. |
| One human offline with companions | Order issued, response to a blocked path and whether the player could change the plan. |
| Two human groups without a walkthrough | Distinct decisions, a description of a rescue and a moment when another player was needed. |
| Negative control | The same number of passive characters must be unable to complete the coordinated step by proximity. A change of role alone must never block the route. |
| Disconnection, restart, late arrival and an already freed world | Exactly which items, openings, rewards and world changes persisted. Distinguish the instance outcome from the world outcome. |

A bot playthrough provides evidence that a route works. It cannot tell us whether players spontaneously cooperate, discover alternatives or want to return.
