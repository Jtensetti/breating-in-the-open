# Women of the Dry Nave

[Motion copies](../src/finish_nave_women.py) · [Evaluation](../src/review_nave_women.py)

Each animated copy resamples its original sewing pattern. The source studies remain intact. Ring rows retain the joints, while fine stitching, fleece, tiny fasteners and hidden faces use fewer samples. In particular 411 uses colour blocks on the quilt, and 421 uses one two-sided layer at the skirt split. Each character has two materials, one UV sheet, foot and grip points and five clips sampled at 30 Hz.

| Plate | Joints | Triangles | Pairs checked | Evidence |
| --- | ---: | ---: | ---: | --- |
| [411](../rigged/411.glb) | 42 | 17,652 | 16 | [Poses](poses/411.png) · [Report](poses/411.json) |
| [421](../rigged/421.glb) | 44 | 14,657 | 15 | [Poses](poses/421.png) · [Report](poses/421.json) |
| [431](../rigged/431.glb) | 47 | 17,984 | 15 | [Poses](poses/431.png) · [Report](poses/431.json) |
| [441](../rigged/441.glb) | 47 | 15,914 | 18 | [Poses](poses/441.png) · [Report](poses/441.json) |

## 411 · The Pass Guard

The rear view decides the hood. A pointed arch shelters an exposed nape. In `action_411_bench` the pelvis descends by 285 mm. Independent front, side and rear pivots open the coat over the knees and spread the quilt across the seat. The first front hinge drove the lining into the thighs. I moved it towards the hips and added a central fold to flatten the back. The bench in the review is a fixed box 970 mm wide, 780 mm deep and 434 mm tall. Its front edge starts 125 mm behind the origin. No triangles from the coat, trouser legs or pack crossed it during the action. The nearest sampled rear coat vertex came within 1.18 mm of the seat. The pack stayed at least 232 mm above it.

## 421 · The Relay Courier

In `action_421_mount` the courier raises the right sole to 352 mm and swings the foot out 474 mm before bringing it back. The panels part independently. Each swallow follows the flat upper portion of a vent. Its projected footprint stayed above 83% of the rest value and the root mean square distance to a fitted plane stayed below 2.67 mm. The footprint is the product of two principal spreads measured in the rear view.

I inspected the [rear sequence](poses/421-rear.png) at frames 0, 16, 24, 32, 40, 48 and 64. A 23 mm perspective lens sits six metres behind the centre figure. Both birds remain recognisable through the swing. The strip previews the rider’s movement with no horse or saddle attached.

## 431 · The Harvest Dancer

The front and side views decide the hood. It stays raised throughout `action_431_lunge`. Two independent controls move the top wrap past the underlayer. The first test caught the knot on the top wrap at frame 26. I eased the hanging fabric away from the top wrap and connected it to the upper sash. The ankle span increased from 137 to 427 mm. During the lunge the measured clearance of overskirt vertices to the inner wrap stayed above 12 mm, and the distance between two marked folds varied between 56 and 79 mm.

## 441 · Listening for the Bells

The hood rests below the skull throughout `action_441_listen`. The mask tilts towards the left shoulder by 19°. Sampled mask vertices stayed at least 68 mm from the hood and 18 mm from the throat wraps. The long robe conceals the upper legs in the original pattern. Its open hem retains the visible ankles and separate slippers.

## Checks and limits

Both the Python validator and Godot 4.8 headless smoke check passed all four exports. No triangle collapsed in object or UV space and the UVs fit in the unit square. The reports list 64 selected contact pairs across the four characters. I checked every integer frame of the idle, walk, run, turn and action, 227 frames per character. No selected pair crossed on the final exports. Distances sample vertices against triangles unless stated otherwise. Physical responses, arbitrary animation blends and game props remain outside these tests.

I inspected idle frame 18, walk 15, run 7, turn 15 and the three action views at frame 56 for 411 and 32 for the others. I saw no obvious tearing, clothing penetration or anatomy faults in those poses. The garments and the pack use baked follow-through.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_nave_women.py -- 411 421 431 441
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_nave_women.py -- --every-frame 411 421 431 441
python3 src/validate_rig.py rigged/411.glb rigged/421.glb rigged/431.glb rigged/441.glb
test_dir=$(mktemp -d)
cp rigged/411.glb rigged/421.glb rigged/431.glb rigged/441.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
