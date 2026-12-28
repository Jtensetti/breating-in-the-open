# Progression · What do I bring home?

**Proposed progression curve.** Two cloaks should look different in the market square in Leth. One has three sooty patches and a bell clapper in the clasp. The other has faded sail twine sewn over the seams. Both might offer the same defence. Their wearers have different stories and can show a new traveller different ways through the world.

## P-01 · Growing stronger and learning more

The current progression in [data.rs](../karna/src/data.rs) grants one improvement for every three units collected. Health and stamina keep growing for a long time. Tool capacity stops at five portions. [Server rewards](../server/src/hjarta.rs) also grant progress for the first victory in each instance per cycle. As the world expands, the game must distinguish what a player has found, the physical advantage it grants and the value of a new discovery. Otherwise every new island widens the gap between strong players and the newest member of the group.

**Initial proposal for Sigh.** Keep the current sequence of early gains. Give each find a unique origin and occasion. Rediscovering the same object after a server restart or in an overlapping section of terrain changes nothing about the player's body. Taking someone else to the find still matters. The guest makes an observation of their own and can open the way for others in turn.

| Total progress | Hearts | Portions per tool | Stamina | What the player can try |
|---|---:|---:|---:|---|
| 0–2 | 5 | 3 | 100 | Pick up embers with the tongs, ride an updraft and choose a landing spot. |
| 3–5 | 6 | 3 | 100 | Travel farther on foot without a minor mistake deciding everything. |
| 6–8 | 6 | 4 | 100 | Carry a fourth portion of water for a long lift at the foundry. |
| 9–11 | 6 | 4 | 120 | Take the higher path, fetch a pole or hang on to a side fin. |
| 12–14 | 7 | 4 | 120 | Risk taking a more dangerous working position for a friend. |
| 15–17 | 7 | 5 | 120 | Save a fifth portion for the return through the pass. |
| 18 and above | 7 | 5 | 140 | Base attributes have reached the test cap. New finds yield other routes, knowledge and crafts. |

All five tools are usable from the start. At six and fifteen seeds, the tongs, flask, scoop and capacitor each gain capacity for one more portion. Fill the new space at a source. The hand bellows always draw ambient air. Neither working the bellows nor carrying multiple tools requires a find.

The table proposes a cap on physical combat strength in the standard world. World content, discoveries and population have no corresponding cap. Measure protection, temporary hearts, borrowed equipment and resource costs separately. A newcomer with basic tools must be able to make a decisive move in every core encounter.

**What happens at find 19?** A reflection shows the waterline before The Still Accord. A day's march away, a hidden landing shelf lies at the same height. On the way home, the player can map it, sell a copy or leave a marker for others. At find 20 the reward might be a song an animal answers or a casting technique. New areas need local connections that make the journey worthwhile beyond the last physical improvement.

**Pressure in The Underfold.** Test three distinct depth bands. Each band inward may seal one regular heart after an audible pressure shift and a visible warning. Keep at least two full hearts of capacity. A player with five Hearts and 87 health entering the second band therefore has at most 60 health. A player with only 9 left keeps those 9. A pressure pocket reopens every slot without automatically filling it. Borrowed Heart gives a separate temporary slot and never removes a seal. Distinguish light from safety. A Coldwick on an arrow or a glowing seed makes a path visible to both sides. Only a marked pressure pocket grants protection under S-02. Also test that an extinguished lantern, login and layer change cannot seal the same slot twice.

**Decide on migration before changing the code.** Preserve previous totals and earned discoveries. Calculate derived base values when loading a copy, document all reductions and let owners restore their original worlds. If legacy data contains only a total, never invent specific observations or titles. Players must be able to review how past progress was counted. See [AGANDE](AGANDE.md).

## P-02 · Equipment, training and visible skill

**Two slots.** Body and hand equipment can mix across all four schools. Heavy armour and a bow work together. When the group takes cover, the player might put the bow down and pick up a hammer. Tools found in the environment can be carried and used immediately. Changing equipped armour or weapons requires the player to leave combat. Selecting a different tool with Tab works even in combat. Everything stored in the world, from a tied stone to a burning bridge, persists through the switch.

**Advanced training.** Home village workshops let players try every school with borrowed tools. The first choice is free. In the first test, changing active training later takes 60 seconds at a staffed workbench and two units of a local material. Cancelling before the last step costs nothing. Commit the new training and material cost in the same persistent event. Learned techniques remain in the journal. Returning to a school requires no repeat of the training sequence.

| School | First trial | Advanced play | Visible sign of experience |
|---|---|---|---|
| Ward | Turn an attack away from a pack animal. | Catch attacks from two different directions by shifting the point of support and leave an opening for the team. | A scratched shield fitting with rivets from the works where the blow landed. |
| Weaver | Carry a cloud over an extinguished field. | Hand an air current from one player to another as a physical gate closes. | A staff ring with two movable settings. |
| Windshot | Cut a swaying band from the ground. | Follow a gust, hit a moving locking pin and land with enough stamina to retrieve another player. | A split feather and a visible knotted band on quiver or spear. |
| Steamer | Turn a spilled ladleful into warmth at the ford. | Share one portion between two shelters while keeping the pursuer out of the cloud. | A ladle with a split spout and two different enamels. |

Advanced training may open new possibilities while retaining a useful basic version at the lower level. See [COMBAT](COMBAT.md) for costs and counters. A task that takes two participants must allow delegation in solo play. New players may try a role in a party before completing that school's trial.

### Three grades of craftsmanship

| Grade | Route to it | Use and cost |
|---|---|---|
| Plain | Local timber and the material of the home region. Borrow a set on site. | Reliable basic technique, easy to repair on the road. |
| Fine | Preserve the item's history when rebuilding it. Add a material from another region. | Choose a specialisation, such as a longer, heavier rope or a shorter one allowing faster changes of grip. |
| Deepforged | The Underfold supplies deep materials. Take part in an expedition, barter or buy them. | Another way to use the tool with a visible condition, such as a flexible shield rim that catches two narrow angles but withstands less ramming force. |

[ITEMS](ITEMS.md) covers recipes, materials and named items. The twelve named weapons and items have a power budget comparable to other skilled craftwork. Evaluate each special property in at least two situations where different choices win. A named hammer that is always the best answer crowds out both the smith and the player's judgement.

**Recognition at a distance.** In the square, players should recognise the school in the silhouette of the body and tool, the story in a mark of origin and the immediate risk in wet metal or a drawn bow. In battle, small decorations disappear before the signal of a charged weapon does. See [ART_DIRECTION](ART_DIRECTION.md).

## P-03 · What a veteran can do to a newcomer

[strid.rs](../karna/src/strid.rs) already compares calculated strength with a tolerance of four and scales down damage from the stronger side. After changing the curve, never use total discoveries as a measure of combat threat. Measure current physical attributes, equipment and active enhancements. Retain the highest recently used value through the current fight so a quick swap before impact cannot change the assessment.

Follow [SOCIAL](SOCIAL.md) for damage permissions, protection and marking. First determine whether an attack is permitted, then the combination and relative strength, then any territorial modifier. Finally check the actual outcome. A full-health, innocent beginner in The Reach must survive a single direct event from a veteran even when a shatter, a gap in defence and a dominance bonus coincide. Test indirect shocks, ramming and falls separately. Absolute protection against all terrain would give players the wrong incentive to jump off cliffs.

| Comparison | Desired outcome | If it falls short |
|---|---|---|
| Plain against Deepforged, same player and same practice target for 60 s | At most 20% difference in raw damage with comparable mechanics and equal numbers of hits. | Reduce passive damage and shift the value to techniques that depend on the situation. |
| New participant alongside an experienced group in The Bellfoundry | The newcomer braking a cart, cooling something or reflecting a beam measurably changes the sequence. | Make the task accessible with basic tools and adjust physical placement before adding equipment. |
| Veteran in rain against a less well-equipped archer | Conductive metal has a tangible cost that positioning can prevent. | Show the conductive path more clearly and try the terrain without weather. |
| Two identical bodies with 18 and 180 finds respectively | Same maximum health, stamina and damage permissions with identical gear and circumstances. | Look for indirect power from collection scores and legacy bonuses. |

The percentage is an initial balance hypothesis for comparable tools within a school. Also measure survival, control, accuracy, time to rescue and cargo transport. A ladle and a hammer need not solve the same problem equally fast.

## P-04 · The evening after the first victory

A world exhalation opens a period of rebuilding and exploration. Homes, animals, training, map knowledge, personal belongings and stories carry over into the next cycle. When danger returns, circumstances, demand, weather and routes change. Every new route must have at least one visible cause on site. Villages that change physically must be repairable. A player returning to a server that stood empty must never find a collection destroyed by absence.

| The player wants to … | A possible long-term goal | Evidence in the world |
|---|---|---|
| explore | Follow an old shoreline from The High Drift to The Underfold. | Three impressions on the same vertical line form instructions for opening a sluice works. |
| care for an animal | Raise a healthy draught animal that can round a previously impossible bend under load. | The harness bears the maker's mark and others can learn the new route. |
| lead a party | Guide four newcomers through The Last Lantern and bring them out without burning the path. | The lantern glass preserves a pattern of the trees left standing. |
| replay a raid | Free Orrek with all work platforms intact. Next time, sacrifice the two lowest to save the whole casting mould. | Two distinct workshop keepsakes and a changed route to Old Kettle. |
| live by trade | Bring a caravan to port through the lands of two peoples who recently broke a treaty. | The unloading site displays the type of goods available again. |
| play alone | Draw a passage and follow the tracks of a rare creature with personal tools. | A field note about behaviour actually observed lets the player predict the next track. |

**Titles need a story.** *Keeper of the Wick* follows an unbroken flame through The Last Lantern. *Third Hand* rewards saving a load by handing over a load-bearing rope under tension. *The Unarmed Witness* belongs to an ending in The Court of Hollow Kings where the reflections surrendered their weapons. Check the underlying event. Presence, tool count or the last hit alone never qualifies. A title grants neither extra damage nor queue priority.

**Individual credit for shared work.** When several people save the same load, each contributor receives a personal record of the story. A physical piece of cargo can only have one owner at a time. Repeat attempts can yield new routes and common materials, but two friends passing the same object back and forth must never generate new currency. Craft marks follow the object in trade. Titles and firsthand observations stay with the actual participants.

## P-05 · Acceptance with people and saved worlds

1. Start with an empty world. Test a complete beginner alone, then another newcomer with an experienced party. Record the concrete help the participant gave, who noticed and whether the player understood why it worked.
2. On their first visit to Leth, have the participant choose a passer-by and guess where a visible item came from. Let the wearer show what actually happened. If the answer is always a higher level, the visual storytelling is missing.
3. Test a cycle with a disconnect exactly at reward time, two simultaneous chests, a world rest during a raid and a legacy copy with many finds. No physical item may duplicate or silently disappear. Participation must never require earning an old discovery again.
4. After the last encounter, ask what the player wants to do next time. Write down two possible journeys, one of which can begin without waiting for others or buying anything. Ask the player to return another day and see what they actually choose.
5. Report interruptions, dead ends and what the group chose to skip. Long playtime tells us little if a single expensive ingredient forced everyone to repeat the same easy fight.
