# Riding in Veyr

A tree grows in the middle of the road through the ravine. When the leaves begin to move without wind, a travelling party realises the tree is growing on a back. They can wait for the road to clear, climb higher and jump aboard or put out salt to steer the next step. If they climb on and five people rush to the same side at once, the animal should react.

That is the test for all riding in Veyr. Anyone who sees a moving body should be able to try a physical idea and get an understandable response. This document describes Stage 1. Designs beyond the documented code still require implementation and playtesting.

## M-01

### The nine existing entries

The table ties new names to existing numeric IDs in [data.rs](../karna/src/data.rs#L81-L104). The numbers must survive changes to text, rigs and rules. Capacity is the declared number of places including the driver. Load, individual seats and the new taming system need separate validation.

| Kind | New name | Current code | Next design |
|---|---|---|---|
| 6 | Grudgeback | Wild, 1 place, 11 s | Sleepy giant. A rider holding the neck ring influences its steps. |
| 10 | Orrumbel | Wild, 5 places, 7 s | Walking fortress. Rocks, branches and ledges provide five distinct supports. |
| 11 | Siltwhale | Wild, 3 places, 9 s | Two back holds and one tow point. Dives in sand. |
| 12 | Brindlehorn | Tameable, 1 person, 1 place | First riding lesson on open ground. A vibrating horn warns of lightning. |
| 13 | Copperjaw | Tameable, 1 person, 1 place, rams | Shelled ore eater with strong traction. Hard to stop in intense heat. |
| 14 | Gullump | Tameable, 1 person, 2 places, swims | Deep channels and short leaps. Mount cargo behind the throat sac. |
| 15 | Skerrick | Tameable, 2 people, 1 place, glides | Light pack hunter. One person breaks the pack's hunting pattern while the other meets it at the landing. |
| 16 | Bellowram | Tameable, 5 people, 2 places, rams | Teamwork under M-03. Long run-up without a separate charge button. |
| 21 | The First Breath | Special raid target, declared for 16 | Climb the kneeling colossus and break its bonds during the opening. It cannot be stabled or steered as transport. |

The current logic in [sim.rs](../server/src/sim.rs#L440-L464) counts people within nine metres. A [countdown](../server/src/sim.rs#L348-L357) determines when taming registers. [Player data](../karna/src/proto.rs#L78) stores a species. The new design needs an individual with a traceable history. Recalculating the existing countdown cannot satisfy M-03.

## M-02

### What the body allows

For each moving body, the content tool should show what bears weight, what can be held, what can pull a line, what can break off and where someone can land. Each surface has a local position on the rig, a normal, maximum load, headroom and an ejection direction. A player can even grip a wing that then folds. Signal failure with visible deformation and a short sound before the break.

| Contact | Requirement | Player actions | What can go wrong |
|---|---|---|---|
| Sit | Saddle, agreement or trust | Steer, brake, lean and give a trained signal | Panic, low stamina or terrain sends the animal off course. |
| Stand | Load-bearing surface and footing | Walk, aim, block, reach out a hand | A tilt shifts the centre of mass beyond the support. |
| Hang | Handle or grippable edge | Climb, change grip, use one hand | Jerks, blows and low stamina tear the hand loose. |
| Be towed | Tow point and intact line | Ride a shield or sled, change direction with sideways pressure | A tight turn, cliff, heat or dive strains the line. |
| Travel with a flock | Several small lifting forces on one line | Raise a lantern, then ride up in a basket with a lighter load | Scattering animals lower the basket. One animal is never enough for an adult. |
| Carry a friend | Explicit invitation and a movement that supports weight | A curled-up defender rolls while another balances and shoots | Either can stop. Sanctuary boundaries prevent unwanted shoves, damage and forced travel. |

**Physics test.** Calculate a rider's world velocity from the carrier's linear velocity, rotation about its centre and the rider's own local movement. Carry tangential velocity over once at release. When the animal changes cells, one simulation owns the entire group for that step. Never apply the previous position or direction a second time when the player jumps off. A shot from the animal's back inherits the shooter's instantaneous velocity.

**Weight test.** A rope between moving bodies transmits tension both ways. Anchor one end to a tree and a light animal turns. Use a larger body and the branch gives way before the animal does. Show tension through a straightening rope, creaks and vibration. Ropes cannot attach to other players without consent. Limit each chain to one living carrier and one towed load to prevent recursive towers of riders.

## M-03

### How a Bellowram becomes yours

**Setting.** A cliff edge, a soft hollow, a clump of tall grass, water and a clear way out. The animal repeats its grazing circuit until something happens. A wedge in the grass and two low breaths are the first warning. Anyone directly in front of the animal has already made a mistake.

Five different participants must make the following five contributions during the same attempt. The leader may take any task. A hired companion must perform the corresponding action in the world. Standing nearby contributes nothing.

| Task | One possible action | Another way | Evidence in the simulation |
|---|---|---|---|
| Clear the path | Lift the obstacle away with a rope | Burn dry brush and put it out before the animal reaches the smoke | An open passage wide enough for both horns and a record of who cleared it |
| Turn the charge | Catch one horn on an angled shield | Let the animal dodge taut fabric | The next step veers away from the cliff towards the hollow |
| Slow it down | Wet the ground and chill the outermost foothold so the animal slides uphill | Open a sluice and let water resist the step | Speed drops below a trot with both forelegs in the hollow |
| Divert the roar | Direct a pressure wave sideways | Raise a screen of felted sound-damping fibers | The rider stays within reach throughout the roar |
| Keep contact | Jump on from the cliff, lean against the jerk and ease the hand as the animal exhales | Take the horn base from the side and move the grip forward between jolts | The rider stays on through two distinct movements and dismounts under control when the animal lowers its head |

Dust, hoofprints and head movements should show why the attempt succeeded. The animal initially walks away, then returns on hearing the same signal. On the way out, the party may leave the herd or bond the new individual to a chosen keeper. The others learn the training method and their contribution goes on record. Only one individual is created.

**Failure and recovery.** Smoke in the hollow changes the route. A forgotten sluice can flood the landing site. A missed grip leads to a rescue from the side or a fall. An injured animal retreats to another part of its actual territory. After recovery the party can reuse changes to the terrain. Old events never count as new contributions. Players must be able to see whose help is still needed without opening a quest.

## M-04

### The ride after landing

**Gallopenny and Brindlehorn.** In a meadow beneath the first island chain, a solo player should be able to watch the direction of grazing, stay downwind and let the animal smell their hand. Jumping straight onto its back is a possible but harder start. Lean forward as the animal inhales. Give a little as the hooves land to conserve stamina. A rigid hand costs stamina at every landing. A loose grip lets the animal shake the rider off. Visuals, sound and a simple directional movement should suffice. Offer hold and toggle modes for gripping.

**Rimehart.** Two herders each cover an escape route. A third person can bring in a calm herd, or the two can prepare an open pen themselves. If everyone leaves before the animal feels safe, it jumps out. A player who merely stands at the gate never counts as a herder.

**Ferryback, Snowmantle and Drellak.** A swimmer who follows a turtle through a change in current without obstructing it may be invited onto the shell. A bear whose blocked winter route has been restored can learn to stop after a tackle. A cliff climber needs a real counterweight across the crevice before carrying a rider. All three show trust by voluntarily lowering a surface for boarding.

**Terrain has a say.** A Duneskip can pull a sled with three passengers over sand. On rock the group must walk or lay out runners. A Chime Ox can do the same work on snow. A fully loaded Skerrick loses lift in a headwind. Copperjaw protects against loose rockfall but seeks a nearby forge when bolting out of control.

## M-05

### Wild rides

| Situation | What the party does | Counterplay and outcome |
|---|---|---|
| Camp beneath a sleeping Grudgeback | Jump from a ledge, grab a ring, have a friend dazzle one eye with reflected light and shift weight the other way. | It shuts its eyes and charges towards sound. A scored ring can break loose. Loss of grip leads to a fall and landing. |
| Five friends on Orrumbel | Two each hold a branch, one stretches a line over the shoulder and two throw pressure charges from its back. Change places before the next roll. | Two steps with increasing showers of gravel warn of a shake. Take shelter behind the tree. Animals and riders may strike the ravine wall. |
| Siltwhale in loose sand | Match speed on a Duneskip, fasten the line in the rear groove of the fin, transfer to the shield and angle the line across the whale's path. | The furrow goes quiet before the dive. Release for a long leap. A line left attached snaps or drags the rider towards the jaws. |
| Blacktide Courser at a siege | Reduce health to at most 10 percent, chill the armour joint and secure a grip as the plate bends. Several people can keep the opening clear by taking pressure off the sides. | The ride ends after at most 180 seconds, on loss of grip or if the animal falls. Refreezing never extends the time. Base damage requires valid siege rules. |
| Sled with three archers | One driver steers the animal and three passengers distribute their weight. They fire arrows and charges by hand with their own ammunition. | Heavy loads extend braking distance. Hitting the towline releases the sled. No engines or mounted weapons. |
| Shield in a snowy pass | Place frozen provisions or a frozen jelly membrane under the shield for nearly frictionless travel. Jump diagonally towards a shield wall. | The membrane melts. Sand, an uphill ramp or a sideways shield deflects the ride. In protected areas only the rider's own speed changes. |

Wild holds drain stamina continuously. Pinches, strong jerks, two-handed weapons and heavy loads increase the cost. A companion can ease the pressure and buy time. At zero grip the hand releases and ordinary falling physics take over. A wild animal cannot be summoned by whistle, registered, bred or duplicated during a transfer. Raids allow players to climb a boss during the physical openings specified in [DUNGEONS.md](DUNGEONS.md). A wild ride must never bypass a region's mandatory fight.

## M-06

### Stables, breeding and welfare

Each tame animal has an ID, a keeper, a location, learned signals, fears and a source of provisions. A whistle guides it along a passable route. A mountain, closed gate or active fight may block the way. Show tracks in the right direction and allow retrieval from a staffed stable once the journey ends. A disconnect leaves no duplicate in the field. Players should be able to take months away without their animals dying or disappearing.

A breeder can pair two experienced animals with documented ancestry. An offspring may inherit a longer sprint with longer recovery or a calmer temperament with a slower start. Wild and bred animals share the same total attribute budget. Training changes commands and travel habits. No generation can permanently raise every trait. Compare a wild horse and a trained descendant on the same route with loads, obstacles and open fields. Each should win a different stretch.

## M-07

### What needs saving

- During migration, create an individual record for each species in an existing save, retaining its owner and assigning initial trust. Load older worlds twice and verify matching IDs and counts. New players start without an animal.
- Keep the animal's state, contact per rider, towed load and short list of actions during a taming attempt separate. Each place has one occupant. Transport can change owners only after everyone dismounts and the load is acknowledged.
- Time limits follow world simulation time. On cell transfer, move remaining stamina, contact, cargo, occupied holds and the start time of wild rides together. If the carrier falls, release each rider separately with the correct velocity.
- Keep range, load, liability for ramming damage and friendly zones in the same rules as ordinary combat. Damage must be traceable to both the owner and the active driver. An animal must never drag an unwilling player across a PvP boundary.

## M-08

### Acceptance protocol

| Test | Expected observation | Fail immediately if |
|---|---|---|
| Five passive people stand within nine metres for a minute | Bellowram continues grazing or gives a warning and moves away. | A timer, menu entry or proximity grants ownership. |
| Repeat the attempt omitting each of the five contributions in turn | Each missing task has an understandable physical consequence. | Four actions and a passive person suffice. |
| Complete M-03 with two different tool sets and then with companions | Five distinct actors leave evidence of their actions in each round. | A role code opens a door or a companion completes a step without contact. |
| Two people reach the last place on Orrumbel simultaneously | One boards. The other retains their actual movement. | Both become locked or a sixth place appears. |
| Change cells while towing and at second 179 on Blacktide Courser | The line stays taut through transfer. The ride ends by second 180. | Ownership, load or time resets. |
| Interrupt a friend's ride mid-roll in peace and war | The friend can leave independently of the driver's approval. | The ride forces movement or causes prohibited damage. |
| Play M-04 with remapped controls and sound off | Body and terrain signal tilt, loss of grip and safe dismounts. | Only sound or a hard-coded key name reveals the timing. |

## M-09

### First build order

Begin with Brindlehorn, Bellowram, Orrumbel and the shield. These require an ordinary bond, a genuine five-person attempt, moving footing for several players and a rideable surface without an animal. Film the same gorge from the ground and the fifth rider's perspective. Add towlines, swimming and gliding only once a rider can move from back to ground without position jumps or doubled velocity.
