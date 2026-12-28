# The Quartermaster's Ledger

In Old Kettle, someone has hung a stone on a thread above the bar. When it strikes a cup, the innkeeper brings in the firewood and closes the shutters. Look closer and the stone turns out to be a Thrummaw tooth. The same tooth can warn a miner of a cave-in, reveal a charging enemy or set a bell ringing during a siege.

**Stage 1.** I-01 and the basic recipes in I-04 describe what already exists. The other properties, prices, uses and named variants are design goals. They need economic testing and playtesting before release. Use consistent English names throughout the game.

## I-01

### The first 37 numbers

[The base table](../karna/src/data.rs#L124-L174) holds thirteen basic entries and eight equipment types with three variants each. Always retain an item's ID when renaming it. Orders, saved characters, trades, recipes and icons must point to the same item even when the text changes.

| ID | Name | Purpose |
|---|---|---|
| 0 | Breeze | Currency. Accounted for in whole units. |
| 1–2 | Timber, Stone | Basic construction. Timber also goes into early smithing. |
| 3–6 | Ore, Mere Reed, Frostglass, Thunderstone | Regional goods from Kharoven, Merrowen, Skeld and Tavara respectively. |
| 7–8 | Berries, Deepglow | Food and an ingredient for Deepforged gear respectively. |
| 9–11 | Soup, Warming Soup, Cooling Soup | Campfire meals. |
| 12 | Sigh | A personal discovery. Keep separate from trade goods. |
| 100–102 / 103–105 | Ward Armour / Ward Hammer | Ore as the base material. Next comes Mere Reed for armour, Frostglass for the weapon. |
| 106–108 / 109–111 | Weaver Cloak / Weaver Staff | Mere Reed as the base material. Next come Frostglass and Thunderstone respectively. |
| 112–114 / 115–117 | Wind Garb / Wind Spear | Frostglass as the base material. Next come Thunderstone and Ore respectively. |
| 118–120 / 121–123 | Steamer Coat / Steamer Ladle | Thunderstone as the base material. Next come Ore and Mere Reed respectively. |

Each set of three runs from **Plain** to **Fine** and **Deepforged**. Distinguish them through visible stitching, settings and engraving even when colour disappears. Give the first weapon a silhouette the player wants to keep.

An addition such as the **Wind Bow** needs its own persistent key. The current calculation assumes a continuous sequence from 100 to 123. Simply adding a number risks sending the item to the wrong equipment slot, leaving its name blank or showing the wrong image. Introduce a versioned registry with explicit slots, models, image frames, materials, role associations, recipes and trade conditions. Read legacy numbers without reassigning them. Cross-version exports and imports must reject unknown goods with a clear message and leave the original file intact.

### Five tools from day one

[C-01](COMBAT.md) sets the order from empty hands through hand bellows, ember tongs, water flask, ice scoop and capacitor. Those indices apply only to tool selection. They have no connection to the item numbers above. Filling a flask at a stream creates no trade goods. Carrying an empty ice scoop alongside a charged capacitor is possible. Track the contents of each tool separately. [P-01](PROGRESSION.md) determines capacity.

## I-02

### A find has many lives

Give items mass, carrying capacity, tensile strength, heat capacity, conductivity and a clear breaking point where these properties matter. A specimen may be wet, hot, bent or discharged. Bags may stack items only in equivalent states. A single charged tip must never charge a whole bundle of tips.

These are initial **guide prices in Breeze**. The first figure is a local merchant's offer for a single unit. The second is what a player pays for a unit in stock. A dash means that transaction is unavailable. Players set their own market prices. Test demand, transport and limited stock under [SOCIAL.md](SOCIAL.md). Show the remaining useful life of timed goods before purchase.

| Material | Signs and harvest | Primary property and alternative use | Sell / buy |
|---|---|---|---|
| Pibble Stone | Leave a counterweight beside an orderly row of stones | Skips across water. Carries a light thread under a gate. | 2 / 6 |
| Whifflet Down | Comb the sheltered side of a windbreak | Catches air when unfolded. Reduces the effective weight of cargo in an updraft or slows a fall. | 3 / 10 |
| Hushling Fur | Pick it from the bark after a night's rest | Muffles the clatter of armour or a winch wheel. Loses its effect when soaked. | 17 / 46 |
| Copperjaw Enamel | Gather shed dental plates near ore | Resists heat. Line a kiln or insulate a handle. Cracks when cooled rapidly. | 14 / 40 |
| Gullump Bladder | Collect an empty membrane after moulting | Fill with air to lift cargo in water. A second membrane serves as a spare for a pressure vessel. A puncture deflates it. | 6 / 18 |
| Bellowram Horn | Look for a shed sheath at the herd's resting place | Amplifies directed pressure. Signal across a valley or strengthen a stroke of the bellows. Reveals your position. | 45 / 120 |
| Vaskyr Flight Feather | Follow a storm to a roost | Attracts charge. Ground a mast or guide a discharge to a wet target. The conductor may reach the shooter. | 30 / 90 |
| Mournscale Oil | Skim reeds where the song has faded | Carries sound along the surface of water. Find a hidden sluice or lure a flock away from a jetty. | 28 / 86 |
| Drellak Sinew | Wash dried anchoring threads from an abandoned den | Stores tension in a bow, climbing rope or catapult. Chars in fire. | 22 / 65 |
| Thrummaw Tooth | Follow gnaw marks after a tooth is shed | Vibrates at heavy ground contact. Suspend from a line as an alarm or place on rock to reveal a cavity. | 38 / 110 |
| Orrumbel Heartwood | Fasten a strap to a naturally dead branch while the animal rests | Moisture draws buds from the remaining live wood. Repair a bow or wedge open a door. Holds a single reserve of growth. | 60 / — |
| Grumple Wax | Scrape around a sealed mound of earth | Seals a bladder or fastens a tool to an arrow. Heat softens it. | 4 / 13 |
| Brindlehorn Crown | Follow the herd's winter trail after shedding | Trembles in a charged field. Can warn a rider or trip a feather-light contact. | 8 / 25 |
| Spindlefox Tread | Take an impression in soft wax | Spreads weight on snow when fitted to a shoe or sled runner. Poorer lateral grip on stone. | 5 / 16 |
| Mosswick Thyme | Clip the outer leaves of the plant | Retains moisture in hot air. Add to broth or bind moisture around delicate seeds. | 3 / 11 |
| Lacefin Film | Gather dried deposits at the tide line | Reveals flow by fluttering in an arrow nock or along a water intake. | 4 / 15 |
| Hailspinner Silk | Take down an abandoned frost thread | Collects droplets in fog. Works as a simple rain trigger. | 9 / 28 |
| Wickmoth Dust | Brush out an emptied flower head | Glows in a draught. Sprinkle at a crack or mark an arrow's flight in the dark. | 5 / 14 |
| Ferryback Scale | Rinse a loose plate from the shingle | Floats with a light load. Shields a wick. | 12 / 36 |
| Sleepglass Trail | Scrape off the thin film at dawn | Briefly turns hoarfrost transparent. Read a print or admit light through a frozen hatch. | 32 / 96 |
| Siltwhale Fin Rib | Dig for a naturally broken rib | Bends with the flow of sand. Reinforce a sled runner or wingtip. | 48 / — |
| Cresset Scale | Sift deposits around hot springs | Keeps a vessel warm or draws a small air current up over a sail. | 10 / 32 |
| Veil Cricket Husk | Gather empty husks in dry passages | Clicks when pressure drops. Hang beneath a bridge or place in an open palm before a dive. | 5 / 15 |
| Gallows Thread | Detach an empty cocoon | Contracts in heat. Spring a trap or reset a clasp from across the flames. | 7 / 22 |

Use [B-02](BESTIARY.md) to locate the species. None of these proposed harvests require players to empty a territory of animals. Other players may still offer materials marked with a dash in the buy column.

## I-03

### Processing and states

**Weather Jelly** begins as a clear gel. Heat gives it a glowing core that releases heat when the casing bursts. Cold produces a glossy fracture and a thin plume of frost. Lightning leaves a branching charge that seeks conductive paths. Water carries the excess away. Players must be able to see how an enemy archer prepared an arrow and choose cover accordingly. The same jelly works on the foot of a shield, behind a locking pin and in a scoop.

**Combining materials.** Start with a physical carrier, a fastening and an active part. Wax can fix a quill to an arrow, a tooth to a door or a jelly membrane beneath a shield. Use a hook instead of wax where the joint needs to bear tension. A heavier tip changes the arrow's path and penetration. A larger sail slows travel into a headwind. A conductive part remains conductive as long as it stays attached. Cut, heat or pull the fastening loose. A worn part must give warning through sound and movement before breaking.

**An example in play.** A Windshot fixes a Vaskyr Flight Feather to a spear with Grumple Wax and drives it into a mast. A Weaver pulls the mast towards a pool. After the discharge, a nearby fire softens the wax. The feather falls into the water and the next lightning strike takes a different path. A player using a metal fitting instead keeps the feather attached but also conducts current to whoever is holding the mast.

Properties stay with a part when it is dropped, stolen in an encounter that permits theft or sold. A discharged item must remain discharged after restarting the game. The same rules of support, weight and conduction apply to riders, vehicles and handheld items.

## I-04

### Recipes that teach through use

In the current code, Soup costs three units of Berries. Warming Soup replaces one berry with Ore and Cooling Soup replaces one with Frostglass. A meal takes three seconds and registers at the first bite after one second. Interrupting the meal after that bite consumes the food. Finishing the meal gives 30 seconds of satiety. Opening a bag never pauses time.

In basic smithing, Plain requires four Timber and two units of the base material in I-01. Fine takes the previous piece, eight units of the base material and six of the second material. Deepforged takes Fine, twelve units of the second material and six Deepglow. A Deepforged Ward Hammer made from scratch therefore costs four Timber, ten Ore, eighteen Frostglass and six Deepglow. A smithing test must trace every exchange between players and verify that the old hammer actually leaves the bag.

| New recipe | Inputs per batch | Try first | Alternative use or cost |
|---|---|---|---|
| Wind Bow | 3 Timber, 1 Drellak Sinew, 2 Mere Reed | Cut a rope at a distance | Players without sinew can borrow a practice bow at the range. The bow occupies the same slot as the spear. |
| Reedshaft | 1 Timber, 1 Mere Reed yield 6 arrows | Knock down a small bell | An arrow must carry a transferred charge to ignite anything. |
| Kiln Needle | 1 Deepglow, 2 Copperjaw Enamel, 1 Frostglass, 1 Reedshaft | Crack an exposed joint | Expensive tip lost even on a miss. Ordinary arrow damage against living targets. |
| Weather Jelly | 2 Mere Reed, 1 Grumple Wax, water | Freeze a film on a shield | Also accepts heat or lightning. A single stored dose is spent on rupture. |
| Burst Pod | 1 Gullump Bladder, 1 Grumple Wax, 1 Mere Reed | Shift a loose stone | Reuse the vessel after careful emptying. A burst membrane is spent. |
| Ferry Sling | 2 Gullump Bladder, 1 Drellak Sinew | Float a crate of ore | Puncture one side to tilt the load beneath a low bridge. |
| Footfall Bell | 1 Thrummaw Tooth, 1 Mere Reed, 1 Ore | Hear a patrol before the bend | Can also sound the alarm for your own ranks. |
| Coldwick | 1 Wickmoth Dust, 1 Ferryback Scale, 1 Mere Reed | Illuminate a sunken gate | Needs air to glow. Place it in an air pocket. |
| Clear Broth | 1 Mosswick Thyme, 1 unit of Berries, water | Make a healing plume over fire | Forms a puddle before heating. |
| Saltwake | 1 Mere Reed, 1 Mosswick Thyme, salt water | Support a tired climber | The recipient must stay in the cloud's path. |
| Hearthmilk | 1 Cresset Scale, 1 unit of Berries, water | Thaw a companion | Your own ice bridge thaws too. |
| Cold Brew | 1 Frostglass, 1 Mosswick Thyme, water | Cool an overheated staff | The wet bearer becomes a conductive path. |
| Quietus Ink | 1 Mournscale Oil, 1 Mosswick Thyme, 1 Grumple Wax | Coat a harness or fitting for 20 s. The wax catches the first three scraping sounds. | Water or a fourth sound releases all three. Leaves a violet print on wood and a distinctive scent on inspection. |
| Borrowed Heart | 1 Deepglow, 2 Mosswick Thyme, 1 unit of Berries, water | Prepare the party for a heavy blow | Brief protection. Two throws can never double it. |

Draw water and salt water from a source or a prepared container. I-04 specifies ingredients. [COMBAT.md](COMBAT.md) governs timing, material use, throws and effects. A throw consumes one prepared batch. A player who shares a batch cannot eat the rest for a second full meal.

## I-05

### Three people sharing a supply chain

A trapper gathers an empty bladder membrane on the way to Willowmere. A trader buys it directly for 11 Breeze, loads the cart and sells it to a Weaver in Leth for 16. The trapper gets five more than the local merchant offered. The trader's gross margin is five before tax, freight and losses. The Weaver saves two against the proposed shop price and can obtain the item even when the shop is out of stock. The group uses the membrane in a pressure vessel, topples a blocking wall and opens a shorter trade route. The next trip takes less time and gives competitors access to the same buyers.

Check trade value over several world cycles. Track supply, completed deals, empty stalls, losses along the road and the profitability of gathering compared with hunting. Selling to a merchant must reduce the merchant's budget and increase real stock. A menu, recycling process or round trip between two shops in the same town must never generate unlimited currency.

## I-06

### Named items with a history

Each item changes one property or handling technique within its existing power budget. Give the name a story, a model and a way to affect the world. Jewellery attaches to the outfit's existing equipment slot. A siege component belongs to the clan's construction. Both carry the same limits as an ordinary part in the equivalent slot.

| Name | Form and origin | Unique action | Trade-off |
|---|---|---|---|
| The Last Argument | Heavy hammer made from the last bell of The Bellfoundry | Guide the shock along a crack several steps away | The long follow-through leaves your flank open. |
| Mercy | Short-bladed axe from a rescue boat in Merrowen | Split a rope without hurting the person bound by it | Short reach against armour. |
| The Widow's Needle | Rigid ferry spear from Widow's Crossing | Pin a line through an openwork fitting at range | The spear stays put until retrieved. |
| Seven Silences | Dagger with seven loose rings from a guard in The Blind Menagerie | Hold back the sound of the rings to grasp a lock silently | Let go and the whole sequence rings out. |
| The Uninvited Guest | Portable battering ram recovered at Varnhold | Attach it to the timber and have two players swing it at the hinge | Three positions to defend during assembly. Only during a permitted siege. |
| A Gentle Reminder | Chair's gavel from The White Parliament | Send a short pressure wave through a taut rope | Must hit the rope. Weaker against a body. |
| Yesterday's Thunder | Bow made from the wreckage of a storm mast in Tavara | Hold a discharge in a conductive fitting until the arrow is pulled out | An opponent can ground the fitting or avoid it. |
| The Weight of Promises | Shield with worn handprints from Leth | Plant it as cover a friend can also hold | The bearer leaves the shield behind and cannot parry with it. |
| Old Faithful | Patched hunting bow from Crow's Rest | Maintain a steady draw length through rain and snow | No room for a heavy special tip. |
| The King's Apology | Curved ceremonial sword from The Court of Hollow Kings | Catch a light weapon between blade and crossguard during a parry | Both players' hands are bound for the same brief motion. Neither player loses a weapon. |
| A Borrowed Tomorrow | Cracked locket from The Drowned Bells | Shift some stamina recovery to the next grip while climbing | Subsequent recovery drops by the same amount. No resource is created. |
| The World Was Younger Then | Walking staff made from a living branch, found in Orrumbel's tracks | Plant it in damp soil and let a branch stretch out a cloth or rope | The staff remains bound until the branch releases it. |

All sources must persist or return after the world cycle turns. A recipe or recovered part must be obtainable again. An inscription tracing the original bearer's journey can be unique. Later players must be able to recover the physical function.

## I-07

### Presenting a trade good

**Gullump Bladder**

> *Often mistaken for a second moon by people walking home across the marsh. A dry one will lift a crate. A wet one will lift a smaller crate.*

Show the thin neck, the seam where the membrane came away and distinct silhouettes for the empty and filled bladder. In the bag, show quantity, load, condition and possible fastening. In the world, show how water pushes it upwards. A market offer shows whether the item has holes. Personal notes from previous owners stay private.

**The Last Argument**

> *The bell cracked at the first strike. The bridge held for another nine minutes.*

The slanted bell profile should be recognisable on a player's back in a crowd. The sound before a blow is half a chime. A crack runs from the haft towards the edge and points in the direction the shock will travel.

## I-08

### Test the whole chain

1. Read a legacy bag with all 37 IDs. Return an equipped piece to the bag, trade, craft and export. Compare ID, owner, quantity, icon and equipment slot before and after the round trip in the English client.
2. Interrupt meals after 0.9 and 1.1 seconds respectively. The first meal must remain in the bag, the second must be consumed. Neither may heal. Then finish a whole meal and check satiety.
3. In three separate attempts, use the same Grumple Wax as a seal, arrow fastening and shield fastening. Heat all three. Melting must follow the same rule. No part may remain on the item and in the bag at once.
4. Craft a Kiln Needle, miss the joint and hit a player. Confirm ordinary arrow damage and a spent tip. Repeat against an exposed ceramic joint.
5. Capture harvest, transport, a split transaction, a cancelled transaction and a restart during delivery in the same accounting test. Account for every physical item and every Breeze before and after. Verify that a full or empty stall actually changes the route a player chooses.
6. Have an experienced player and a newcomer tackle the same passage with named and ordinary gear respectively. Record which items they combine, which counter worked and whether the newcomer could make a decisive contribution.
