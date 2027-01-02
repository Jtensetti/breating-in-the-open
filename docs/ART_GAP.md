# The gap between the concept art and the game

On 1 January 2027 the owner handed over four reviews of screenshots from this branch. They compare the game with the concept art and find it far off. This page keeps the criticism and the pictures. It also records what the code showed when each claim was checked. The [next goal](production/GOAL_NEXT.md) works through the rows below.

The screenshots in the reviews are in [critique](production/critique/). The seven concept images are already in this repository and are linked as targets.

**In one sentence:** the subjects are in the game, but they stand as straight boxes on round, flat plates in grey light.

## Targets

| Target | Shows | Compare with |
|---|---|---|
| [Kite's End](art/kites-end.webp) | Leaf shade on a winding path, clear turquoise water, swept roofs, far islands in pale air | Kite's End |
| [D1](plates/D1.webp), [D2](plates/D2.webp) | Bakeries with swept tile roofs, round masonry, tapered chimneys, a busy street, an aqueduct | Old Kettle |
| [F1](plates/F1.webp) | Houses climbing a cliff on timber decks, blue shade on snow, warm windows | Crow's Rest |
| [L2](plates/L2.webp) | Metal that lights the room, steam in layers, a basalt giant with glowing cracks | The raid, and the halls and their leaders |
| [I4](plates/I4.webp) | Sand, cloth and light moving with one wind | The desert and its great creature |
| [R3](plates/R3.webp) | Suede, brass, glass and iron that cannot be mistaken for each other | Tools, bags and the close view |

Brindlewick also has [E1](plates/E1.webp). Reedle has [G1](plates/G1.webp) and [G2](plates/G2.webp). All 72 plates are in [plates](plates/).

## What to close

A row goes from `OPEN` to `READY_FOR_REVIEW` when pictures from the running game, taken with the normal player camera, stand beside their target and the named fault is gone. It stays `OPEN` if only the code or a test says so. Only the owner's approval makes it `CLOSED`.

AG-08 to AG-14 cover the whole world. One good place does not finish them. Show each in the wet west, snow, desert, ash, a town and a home village where it applies.

| ID | Status | What the pictures show | What the code says | Done when |
|---|---|---|---|---|
| AG-01 | READY_FOR_REVIEW | [All four home villages](production/critique/home-villages.jpg) are one round stone plate with houses set like the hours on a clock | Confirmed. `platsobjekt` in `karna/src/varld.rs` puts nine houses on a 27 m circle and towers on a 41 m circle, then flattens 44 m of ground. Leth has twelve houses on a 40 m circle | Streets come first and follow the land. Each village has its own plan: a road, a shore, a hillside, a crossing |
| AG-02 | READY_FOR_REVIEW | Squares the size of playing fields. The whole village shows at once | Follows from AG-01 | A street is one to two times as wide as its houses are high. A bend or a corner hides what comes next |
| AG-03 | READY_FOR_REVIEW | Houses stand straight on the lawn | Home villages have no plots | Walls, fences, gates, garden beds, woodpiles and sheds fill the space between houses, grouped against walls |
| AG-04 | READY_FOR_REVIEW | The same hearth and bunting in all four, in new colours | Each village has one landmark of its own, lost on the same plan | The trade shapes the place: ovens and aqueduct, boats and water, cliff and watch, bells and market |
| AG-05 | READY_FOR_REVIEW | Straight cones and prisms, chimneys like pipes | Home houses are eight-sided drums with a cone roof | Roof ridges sag, eaves flare and show thick tiles, chimneys taper, openings have arch stones |
| AG-06 | READY_FOR_REVIEW | Town houses are flat boxes with painted timber, set on bare ground | Walls are straight panels. Streets and plans are varied, the fronts are not | Timber, sills, plinths and eaves stand out and cast shade. No long flat wall at street level |
| AG-07 | READY_FOR_REVIEW | [Wide doors](production/critique/people-snow-town.jpg) open on large bare rooms | Ordinary doors are 2.35 m high, 1.3 times a person, and about 2 m wide. Shops are 2.67 m high and 2.5 m wide. Many rooms are furnished, the largest are bare | Doors suit the people who use them. What shows through an open door is furnished and lit, or the door is shut |
| AG-08 | READY_FOR_REVIEW | Flat midtones, and bright things that are only yellow | Tone mapping is linear. Glow is on and weak by day | Highlights roll off, fire and molten metal glow and light what is near them |
| AG-09 | READY_FOR_REVIEW | Shade on snow is dirty grey, and [shaded rooms](production/critique/weather-rooms.jpg) have one value everywhere | Sky and ground fill exist in `ljus.gdshaderinc`, too weak to read. Rooms have a flat fill | Shade is clearly blue or violet by day, lit sides are warm, and a room goes darker away from its lamp or window |
| AG-10 | READY_FOR_REVIEW | Distant hills and houses are as sharp as near ones | Distance fog exists and is too thin. Height fog is not used and does work here | Three planes of distance, each paler and closer to the sky colour |
| AG-11 | READY_FOR_REVIEW | People, houses and rocks seem to float | No contact shade under feet. Screen-space occlusion is off | Every foot, wall and rock darkens the ground it meets |
| AG-12 | READY_FOR_REVIEW | [Tree crowns](production/critique/fields-jungle.jpg) show every triangle. Shade on paths is a hard shape | The fan trees let light through. Other crowns are shaded per face | Crowns read as soft masses with leafy edges. Broken leaf shade falls on paths |
| AG-13 | READY_FOR_REVIEW | Grass clashes with the soil. [Roads](production/critique/road-drying.jpg) end in a knife edge | Grass takes some colour from the ground and already has upright normals. Roads have no edge | Grass leaves the ground without a seam. Road edges break up into gravel, stones and tufts |
| AG-14 | READY_FOR_REVIEW | [Water](production/critique/rivers.jpg) looks like blue-grey plastic and cuts hard into the bank | Colour, foam and opacity come from depth stored per corner. Opacity never falls below half. Nothing bends the view of the bed | Stones show on the bed near the shore, then turquoise, then deep. A thin white line meets stones, banks and bodies |
| AG-15 | READY_FOR_REVIEW | Coats and fur look like crumpled foil in murky colours | The [models are clean and warm](production/critique/models-before-game.jpg). In the game an orange coat turned olive. Look first at the dye turn, the brushwork and the rim in `resident.gdshader` | A resident in the game has the colours and soft folds of the model's own picture |
| AG-16 | READY_FOR_REVIEW | Three near-identical frogs stand together, and guards hold their arms out | Gaze, separate timing, dye and build differ already. Nothing stops one model from standing beside itself | No two neighbours share a model, and resting arms hang, hold, lean or work |
| AG-17 | READY_FOR_REVIEW | Faces are stretched, and the street behind is as sharp as the face | The pictures come from a test that uses the ordinary 62° camera. Talking to someone has no view of its own | A conversation moves to a 35–40° view and the background softens. It can be turned off |
| AG-18 | READY_FOR_REVIEW | [Halls](production/critique/halls-1.jpg) are brick-red boxes, and [Marn](production/critique/halls-leaders-1.jpg) is an angular purple body with yellow bars | Halls are built from square cells. Four raid leaders share one body | Each leader is known by outline alone. Halls have arches, depth and light from their own fires |
| AG-19 | READY_FOR_REVIEW | The furnace is a flat yellow square. No steam gives scale | Smoke and steam exist at some sources | Steam, flour, dust and sand come from a source, move with the wind and catch the light |
| AG-20 | READY_FOR_REVIEW | Some flags are stiff red boards | Scarves and sails move. Find the cloth that does not | All cloth outdoors answers the same wind |
| AG-21 | READY_FOR_REVIEW | Stone, wood, metal and cloth look alike | Most surfaces share one dull finish | Brass, glass, iron, suede and stone differ at a glance, without their colour |
| AG-22 | READY_FOR_REVIEW | Forms run together against the background | No outline exists | Try a thin, warm-dark line that fades with distance. Keep it only if the picture and the frame time are better for it |
| AG-23 | READY_FOR_REVIEW | Not in the reviews | 10–29 ms per frame when cool and 66–96 ms when the owner's fanless MacBook is probably hot | The limit in the goal holds on that computer after fifteen minutes |
| AG-24 | READY_FOR_REVIEW | Wild grass and grain stand in streets, on steps and against walls | Crops stop 2.2 m short since `f71df7d8`. Wild grass keeps only 0.18 m | No wild grass comes through a floor, step, street or wall in any town or village. Low weeds may grow in the joint along a wall |
| AG-25 | READY_FOR_REVIEW | Ice and springs are flat sheets of one colour | Ice has one tint and a crack pattern. Springs use the common water | Ice shows depth and dark holes as in [F3](plates/F3.webp). Stepped springs fall from pool to pool as in [Q3](plates/Q3.webp) |
| AG-26 | READY_FOR_REVIEW | Kite's End has the gate, the trees and the brook, without the picture's path, framing and depth | Not compared side by side yet | The first view at Kite's End matches [its image](art/kites-end.webp), [A4](plates/A4.webp) and [B4](plates/B4.webp) in layout, light and colour |

## Progress by place

A row that names several places stays `OPEN` in the table above until the last of them is done. This list shows how far each has come.

| Place | Rows | Status | Pictures | What still differs from the target |
|---|---|---|---|---|
| Whole world, light and water | AG-08 to AG-14 | READY_FOR_REVIEW | [Before and after in seven landscapes](production/evidence/light-before-after.jpg) | The ash land is still nearly one red, with ripples and dry plants to break it |
| Whole world, grown forms | AG-05, AG-11, AG-12, AG-14 and AG-21 again after the owner's review of 2 January 2027 | READY_FOR_REVIEW | [Before and after](production/evidence/organic-before-after.jpg), [beside the plates](production/evidence/organic-beside-plates.jpg) | Distant crowns are still simple masses. The walls of the outer towns keep their square blocks. The sky islands are greyer than in the plates. Near leaves are still folded planes at arm's length. The plates carry far more growth on walls, along brooks and under trees |
| Old Kettle | AG-01 to AG-05. Its part of AG-07, AG-19 and AG-20 | READY_FOR_REVIEW | [Beside D1 and D2](production/evidence/kettle-beside-d1.jpg) | Residents wear the same dark red apron. The underside of the eaves is plain. The waterfall is a flat sheet. No mule carts pass |
| Kite's End | AG-26, AG-12 to AG-14 close up | READY_FOR_REVIEW | [Beside its image, by day, at dusk, at night and in rain](production/evidence/kites-end-beside-target.jpg) | The brook spills a hand's height into the pool where the image has a small fall. Houses stand all round, so the far islands show only in gaps. Little frames the first view from close by |
| Residents, everywhere | AG-15 to AG-17 | READY_FOR_REVIEW | [Beside the review's picture](production/evidence/people-beside-critique.jpg) | Folds are still flat planes up close. The far background softens in talk, the near wall does not. Reduced motion turns both the framing and the softness off. The villages' own craftspeople use an older body |
| Brindlewick | AG-01 to AG-05 | READY_FOR_REVIEW | [Beside E1, by day, at dusk, at night and in rain](production/evidence/brindlewick-beside-e1.jpg) | The entry view has a wide plain bank in front, and the low sun flares in it. The many far keels look alike |
| Crow's Rest | AG-01 to AG-05 | READY_FOR_REVIEW | [Beside F1](production/evidence/crows-rest-beside-f1.jpg) | The mountain behind is rounder and lower than the plate's, no cloud lies below the cliff, and the hall stands out less |
| Reedle | AG-01 to AG-05 | READY_FOR_REVIEW | [Beside G1 and G2](production/evidence/reedle-beside-g1-g2.jpg) | The paving of the square is large and open. Few people and no herd are in the first view |
| Leth | AG-01 to AG-05 | READY_FOR_REVIEW | [Beside J1](production/evidence/leth-beside-j1.jpg) | The hill and its viaduct are lower than the plate's. The quay has fewer traders, and their goods stand further from the water |
| Large towns | AG-06, and their part of AG-07, AG-19, AG-20, AG-21 and AG-24 | READY_FOR_REVIEW | [Houses before and after](production/evidence/towns-before-after.jpg), [streets by day, at dusk, at night and in rain](production/evidence/town-streets-hours.jpg) | The open squares are large and bare. Ward roads are wide strips of packed earth. Ovenbird's lit signs are softer than before and still the strongest colours in the world |
| Ice and stepped springs | AG-25 | READY_FOR_REVIEW | [Beside F3 and Q3](production/evidence/ice-springs-beside-f3-q3.jpg) | The ice has no mirror images and its wells are rounder than the plate's. The springs' pools are pale where the plate's water is deep blue, and the terraces have softer lips |
| Whole world, outline and frame time | AG-22, AG-23 | READY_FOR_REVIEW | [Frame times, cool and hot](production/evidence/performance.txt) | The line is thin and ends at 42 m. Hot, the game draws at lower detail. The game window was covered by other windows during every measurement |
| Halls and leaders | AG-18, the halls' part of AG-19 | READY_FOR_REVIEW | [Beside K1, K3, K4, L2, M1, M2 and O1](production/evidence/halls-beside-plates.jpg) | The Crucible has one plume of steam where the plate is full of it, and its floor is paved instead of crossed by bridges. The Sea hall is mostly floor. The ice floor does not mirror the kings. The low walls that give cover are still plain blocks. The First Breath kneels in the fight but stands in these pictures, and its hands are smaller and blockier. Hall 1 is shown from inside where K2 shows it from outside |

## Where the reviews are wrong

The reviewer had pictures and no code. These points change the work, not the verdict.

- **Plastic shine on cloth.** Residents have no specular light and cloth is fully matt. In the snow town the pale patches are snow lying on hoods and shoulders. Roughness is not the cause.
- **Broken models.** The models' own pictures are clean. Fix the game's shader first.
- **Glow, leaf light, gaze and separate timing are missing.** They exist. They are too weak to notice, which is the real fault.
- **Grass through walls and paving.** True in those pictures and fixed in `f71df7d8`. Crops now stop 2.2 m short. Wild grass has a smaller margin and needs a new look.
- **Depth of field and volumetric fog.** A test on the owner's Mac on 1 January 2027 drew neither. Godot answered that the Compatibility renderer lacks them. AgX, ACES, glow and height fog worked. Screen-space occlusion drew only a faint trace at default settings. Soft backgrounds and light shafts need our own shaders. Contact shade is better stored in the models.

## What this says about the record

Several rows were marked VERIFIED because the thing existed and a picture showed it. The pictures did not show that it was good. Each was held against the table above on 1 January 2027.

- **Reopened, 20 rows:** SET-003, ARC-009, ARC-043, VAR-022, VAR-041, REN-014, REN-020, LGT-008, LGT-012, LGT-016, ATM-001, ATM-003, ATM-006, ATM-009, BOS-001, TST-VIS-005, TST-VIS-013, TST-VIS-014, TST-VIS-016 and TST-VIS-022.
- **Kept, 12 rows:** ARC-003, ARC-004, ARC-039 and TST-ARC-004 concern the large towns, where streets were measured and walked. VAR-016 asks for varied dye, which is there, though AG-15 covers how it looks. LGT-013, LGT-014, LGT-015, LGT-017, LGT-018 and TST-VIS-015 show light that follows the hour, weather, land and lamp. DNG-012 rests on four dungeons played to the end.
