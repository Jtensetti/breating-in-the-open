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

A row is `DONE` when a picture from the running game, taken with the normal player camera, stands beside its target and the named fault is gone. It stays `OPEN` if only the code or a test says so.

| ID | Status | What the pictures show | What the code says | Done when |
|---|---|---|---|---|
| AG-01 | OPEN | [All four home villages](production/critique/home-villages.jpg) are one round stone plate with houses set like the hours on a clock | Confirmed. `platsobjekt` in `karna/src/varld.rs` puts nine houses on a 27 m circle and towers on a 41 m circle, then flattens 44 m of ground. Leth has twelve houses on a 40 m circle | Streets come first and follow the land. Each village has its own plan: a road, a shore, a hillside, a crossing |
| AG-02 | OPEN | Squares the size of playing fields. The whole village shows at once | Follows from AG-01 | A street is one to two times as wide as its houses are high. A bend or a corner hides what comes next |
| AG-03 | OPEN | Houses stand straight on the lawn | Home villages have no plots | Walls, fences, gates, garden beds, woodpiles and sheds fill the space between houses, grouped against walls |
| AG-04 | OPEN | The same hearth and bunting in all four, in new colours | Each village has one landmark of its own, lost on the same plan | The trade shapes the place: ovens and aqueduct, boats and water, cliff and watch, bells and market |
| AG-05 | OPEN | Straight cones and prisms, chimneys like pipes | Home houses are eight-sided drums with a cone roof | Roof ridges sag, eaves flare and show thick tiles, chimneys taper, openings have arch stones |
| AG-06 | OPEN | Town houses are flat boxes with painted timber, set on bare ground | Walls are straight panels. Streets and plans are varied, the fronts are not | Timber, sills, plinths and eaves stand out and cast shade. No long flat wall at street level |
| AG-07 | OPEN | [Wide doors](production/critique/people-snow-town.jpg) open on large bare rooms | Ordinary doors are 2.35 m high, 1.3 times a person, and about 2 m wide. Shops are 2.67 m high and 2.5 m wide. Many rooms are furnished, the largest are bare | Doors suit the people who use them. What shows through an open door is furnished and lit, or the door is shut |
| AG-08 | OPEN | Flat midtones, and bright things that are only yellow | Tone mapping is linear. Glow is on and weak by day | Highlights roll off, fire and molten metal glow and light what is near them |
| AG-09 | OPEN | Shade on snow is dirty grey, and [shaded rooms](production/critique/weather-rooms.jpg) have one value everywhere | Sky and ground fill exist in `ljus.gdshaderinc`, too weak to read. Rooms have a flat fill | Shade is clearly blue or violet by day, lit sides are warm, and a room goes darker away from its lamp or window |
| AG-10 | OPEN | Distant hills and houses are as sharp as near ones | Distance fog exists and is too thin. Height fog is not used and does work here | Three planes of distance, each paler and closer to the sky colour |
| AG-11 | OPEN | People, houses and rocks seem to float | No contact shade under feet. Screen-space occlusion is off | Every foot, wall and rock darkens the ground it meets |
| AG-12 | OPEN | [Tree crowns](production/critique/fields-jungle.jpg) show every triangle. Shade on paths is a hard shape | The fan trees let light through. Other crowns are shaded per face | Crowns read as soft masses with leafy edges. Broken leaf shade falls on paths |
| AG-13 | OPEN | Grass clashes with the soil. [Roads](production/critique/road-drying.jpg) end in a knife edge | Grass takes some colour from the ground and already has upright normals. Roads have no edge | Grass leaves the ground without a seam. Road edges break up into gravel, stones and tufts |
| AG-14 | OPEN | [Water](production/critique/rivers.jpg) looks like blue-grey plastic and cuts hard into the bank | Colour, foam and opacity come from depth stored per corner. Opacity never falls below half. Nothing bends the view of the bed | Stones show on the bed near the shore, then turquoise, then deep. A thin white line meets stones, banks and bodies |
| AG-15 | OPEN | Coats and fur look like crumpled foil in murky colours | The [models are clean and warm](production/critique/models-before-game.jpg). In the game an orange coat turned olive. Look first at the dye turn, the brushwork and the rim in `resident.gdshader` | A resident in the game has the colours and soft folds of the model's own picture |
| AG-16 | OPEN | Three near-identical frogs stand together, and guards hold their arms out | Gaze, separate timing, dye and build differ already. Nothing stops one model from standing beside itself | No two neighbours share a model, and resting arms hang, hold, lean or work |
| AG-17 | OPEN | Faces are stretched, and the street behind is as sharp as the face | The pictures come from a test that uses the ordinary 62° camera. Talking to someone has no view of its own | A conversation moves to a 35–40° view and the background softens. It can be turned off |
| AG-18 | OPEN | [Halls](production/critique/halls-1.jpg) are brick-red boxes, and [Marn](production/critique/halls-leaders-1.jpg) is an angular purple body with yellow bars | Halls are built from square cells. Four raid leaders share one body | Each leader is known by outline alone. Halls have arches, depth and light from their own fires |
| AG-19 | OPEN | The furnace is a flat yellow square. No steam gives scale | Smoke and steam exist at some sources | Steam, flour, dust and sand come from a source, move with the wind and catch the light |
| AG-20 | OPEN | Some flags are stiff red boards | Scarves and sails move. Find the cloth that does not | All cloth outdoors answers the same wind |
| AG-21 | OPEN | Stone, wood, metal and cloth look alike | Most surfaces share one dull finish | Brass, glass, iron, suede and stone differ at a glance, without their colour |
| AG-22 | OPEN | Forms run together against the background | No outline exists | Try a thin, warm-dark line that fades with distance. Keep it only if the picture and the frame time are better for it |
| AG-23 | OPEN | Not in the reviews | 10–29 ms per frame when cool and 66–96 ms when the owner's fanless MacBook is probably hot | The limit in the goal holds on that computer after fifteen minutes |

## Where the reviews are wrong

The reviewer had pictures and no code. These points change the work, not the verdict.

- **Plastic shine on cloth.** Residents have no specular light and cloth is fully matt. In the snow town the pale patches are snow lying on hoods and shoulders. Roughness is not the cause.
- **Broken models.** The models' own pictures are clean. Fix the game's shader first.
- **Glow, leaf light, gaze and separate timing are missing.** They exist. They are too weak to notice, which is the real fault.
- **Grass through walls and paving.** True in those pictures and fixed in `f71df7d8`. Crops now stop 2.2 m short. Wild grass has a smaller margin and needs a new look.
- **Depth of field and volumetric fog.** A test on the owner's Mac on 1 January 2027 drew neither. Godot answered that the Compatibility renderer lacks them. AgX, ACES, glow and height fog worked. Screen-space occlusion drew only a faint trace at default settings. Soft backgrounds and light shafts need our own shaders. Contact shade is better stored in the models.

## What this says about the record

Several rows were marked VERIFIED because the thing existed and a picture showed it. The pictures did not show that it was good. Review these against the table above and reopen those that fail: ARC-003, ARC-004, ARC-009, ARC-039, ARC-043, SET-003, VAR-016, VAR-022, VAR-041, REN-014, REN-020, LGT-008, LGT-012 to LGT-018, ATM-001, ATM-003, ATM-006, ATM-009, BOS-001, DNG-012, TST-ARC-004, TST-VIS-005, TST-VIS-013 to TST-VIS-016 and TST-VIS-022.
