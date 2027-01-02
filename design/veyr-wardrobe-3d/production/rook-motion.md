# Rookery Stair · The first four children in motion

[Neutral fittings](rook-children.md) · [Motion copies and actions](../src/finish_rook.py) · [Contact tests and sheets](../src/review_rook.py)

The motion copies rerun the children's own cutters. They retain the original garments, individual bill shapes and crest colours. The body dimensions use the four original drawing scales. Feather vanes, stitching and scutes use simpler strips. Each wing bends through shoulder, elbow and wrist with five flight groups at the wrist. The tail has three independent groups. A separate tarsus precedes each short foot, three forward toes and hallux. The contact checks use the exported GLBs.

| Plate | Neutral triangles | Motion triangles | Vertices | Joints | Materials | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [613 · On the Way Up the Stairs](../rigged/613.glb) | 48,102 | 14,086 | 15,095 | 53 | 2 | 47 | [Poses](poses/613.png) · [Contacts](poses/613.json) |
| [623 · The First Riding Lesson](../rigged/623.glb) | 55,988 | 16,302 | 17,954 | 52 | 1 | 68 | [Poses](poses/623.png) · [Contacts](poses/623.json) |
| [633 · The Harvest Dance](../rigged/633.glb) | 56,298 | 17,278 | 19,334 | 54 | 1 | 60 | [Poses](poses/633.png) · [Contacts](poses/633.json) |
| [643 · On the Way to Swimming Lessons](../rigged/643.glb) | 44,512 | 12,386 | 12,113 | 52 | 2 | 52 | [Poses](poses/643.png) · [Contacts](poses/643.json) |

## Plate-specific checks

- **[613](../../veyr-wardrobe/plates/613.md)**. The left knee leads in `action_613_step_patch`. Two pressure joints flex the patch between the thigh and shin as the child sinks into the rise. The stair measures 230.15 mm high and appears in the profile review only. In an early attempt the patch caught the lower mantle and the left toes struck the riser. I folded the mantle higher, brought the knee back before swinging the foot and timed the ankle lift to the curl. At frame 19 the closest patch vertex came within 0.12 mm of the riser. At frame 38 the curled middle toe came within 0.03 mm of the top. Both feet stood on the stair at frame 64. Maximum sampled vertex penetration against the two planes was under 0.01 mm.
- **[623](../../veyr-wardrobe/plates/623.md)**. Three cloth knots compress down the front of the coat in `action_623_practice_lean`. I fitted the shoulder piping to the vest after the profile showed a loose loop on the first attempt. The knots moved inward 10.16, 11.70 and 14.90 mm at their deepest points, measured in the corresponding chest or spine coordinates. The practice pommel uses three fixed spherical contact pads for the knots. The test samples nearest triangles against the three centres. The minimum signed gaps were 0.03, 0.35 and approximately 0 mm. The barred tail rose by up to 100.59 mm relative to its rest position in hip coordinates. Its socket stayed engaged, with 51–56 overlapping triangle pairs at the intended attachment. Both sides of the rear notch and both linen falls cleared the feathers.
- **[633](../../veyr-wardrobe/plates/633.md)**. The green sash, striped upper pleats and lower tier stay distinct during `action_633_stride_pivot`. The two feet reached 270.40 mm of fore-aft separation before the 127° pivot. Minimum sampled clearance was 10.01 mm between tiers, 22.29 mm from the tail to the lower skirt and 16.37 mm from the tail to the upper skirt. The pale feather tips remain visible below the rear opening.
- **[643](../../veyr-wardrobe/plates/643.md)**. In `action_643_plant_web` the left web lifts 59.86 mm, opens, then lands. At frame 25 its projected contact area was 5,730 mm² with the hips still centred. At frame 49 the hips had shifted 41.59 mm to the left with the same area in contact. The test sums projected triangles with all three corners less than 0.25 mm above the floor. The nearest sampled vertex on the web stayed 295.40 mm from the front hem. Early views exposed a wing crossing under the blue shoulder piece. I raised the corner and gave it more lift in locomotion. The wing now folds under the flap.

## Review and limits

I checked all 227 keyed frames per child at 30 Hz after importing into Blender 5.3.1. All 227 named pairs across the four children had zero crossing frames after revision. No vertex dropped below the −0.1 mm floor tolerance. Every primitive had vertex colour and UV coordinates, and every UV triangle had nonzero area. I ran 25 validator tests and checked isolated copies with Python and Godot 4.8 headless. Both accepted all four files, and the checked copies matched the originals byte for byte.

I inspected the seven views for each child, including the front, profile and back of the selected action pose. The knee met the stair before the foot and the tail stayed visible through both riding layers. The two dance tiers were easy to distinguish in profile. The blue shoulder piece remained above the folded wing. I saw no obvious tearing, broken joints or clipping in the final sampled frames.

The checks cover the named pairs and selected fixtures. They do not measure foot slip, every decorative overlap or continuous time. The riser uses sampled vertices and the practice saddle uses local contact pads. Neither fixture is part of the wardrobe export. Cloth response, toe flexion and feather movement are baked. The close models use vertex colour and geometry for details. Texture baking, lower detail meshes, runtime wind, chemistry and audio remain separate work.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_rook.py -- 613 623 633 643
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_rook.py -- 613 623 633 643
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 613 623 633 643
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
