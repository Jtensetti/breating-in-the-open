# Children of the Dry Nave

[Assembly](../src/finish_nave_children.py) · [Evaluation](../src/review_nave_children.py)

These four motion copies preserve the plate-specific mask profiles, the expressions of the eyes and the original hood pattern. The shell follows the head, and the throat and hood opening use a blend across the chest, neck and head. The sampled fabric and the two alternative shapes use identical points and edge loops. The raised cloth is the default. To expose the speckled crown, set `Lowered` to 1. The separate `Clearance` target provides an intermediate shape for handling the rim. Review covers the end positions described below.

| Plate | Joints | Triangles | Pairs checked | Evidence |
| --- | ---: | ---: | ---: | --- |
| [413](../rigged/413.glb) | 40 | 17,069 | 14 | [Poses](poses/413.png) · [Report](poses/413.json) |
| [423](../rigged/423.glb) | 41 | 17,240 | 16 | [Poses](poses/423.png) · [Lowered](poses/423-lowered.png) · [Report](poses/423.json) |
| [433](../rigged/433.glb) | 40 | 17,192 | 14 | [Poses](poses/433.png) · [Report](poses/433.json) |
| [443](../rigged/443.glb) | 41 | 17,254 | 17 | [Poses](poses/443.png) · [Lowered](poses/443-lowered.png) · [Report](poses/443.json) |

## 413 · On the Way to School

Both satchels are present. The chest pouch follows the trunk, and the rear bag has a small swing from its upper attachment. The profile only shows one bag, so I took the rear drawing as evidence of the second. In `action_413_sledge` the child sits down with mittens stretched forward, then leans back against the direction of travel. Across 65 action frames the rear bag and lock stayed at least 123 mm from the test backrest, including a 14.35° backward lean. The trousers approached within 2.4 mm of the seat. The coat, trousers and bags never intersected the fixture.

## 423 · The First Riding Lesson

The raised and lowered states reconcile the front and back drawings. In `action_423_button` the left elbow moves ahead and out as the hand approaches the uppermost horn button. The thumb and finger group have separate closing controls. The thumb and fingers closed to within 2.2 mm and 1.7 mm respectively. The glove cleared the hood through all 65 frames in both positions, with at least 9.38 mm between mask and rim. The top button stays fastened.

## 433 · Baking Day in Old Kettle

The front drawing places a cream fold over the crown. I retained the triangular embroidered return on the back of the shoulders. The separate lowered shape represents the rear drawing. In `action_433_climb` the left clog steps up first and the right meets it on a test step. Both soles end at 172.36 mm, level with the stool. I recessed the support plane by 0.68 mm to exclude sole contact from the penetration test. The apron lifted as a fairly stiff pleated panel above the knee with a minimum 12.62 mm sampled gap from the breeches. Neither apron nor shoes penetrated the test fixture.

## 443 · On the Canal Bridge

Both hood positions leave the branch on the outer face of the short cape. The cape follows the right shoulder and sleeve. In `action_443_rail` the child turns to look down towards a boat and reaches towards the deck edge. The test rail is at resting elbow height, 804.04 mm. The lowest branch point stayed 4.76 to 60.30 mm above that height during the action, with the hood up or down. A higher rail could hide part of the motif.

The first close view showed spots of gold through the cape and green through the sash. I tucked the collar inside the cape and widened the sash. The baking child also has a wider sash at the roots of the apron folds. I sampled the outside of each sash at three heights per frame. The belt stayed in front of the coat in all 49,032 radial samples around 443. The sash covered the rear apron in 12,939 samples over the rear quarter of 433. The lifted front folds of 433 and 413 can obscure their belts during the high step and seated lean. Those areas received visual review.

## Checks and limits

Both the Python validator and Godot 4.8 headless smoke check passed all four exports. No triangle collapsed in object or UV space and the UVs fit in the unit square. I checked every integer frame of idle, walk, run, turn and action, 227 frames per character. No selected pair crossed on the final exports. Distances sample vertices against triangles unless stated otherwise.

I inspected idle frame 18, walk 15, run 7, turn 15 and the three action views at frames 58, 39, 23 and 34 respectively. I also reviewed the two lowered-hood strips. I saw no obvious tearing, clothing penetration or anatomy faults in those poses. The cloth uses baked motion. The sledge, step and rail are separate test objects. No live simulation, mount, user equipment or arbitrary blend of the hood targets was tested.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_nave_children.py -- 413 423 433 443
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_nave_children.py -- --every-frame 413 423 433 443
python3 src/validate_rig.py rigged/413.glb rigged/423.glb rigged/433.glb rigged/443.glb
test_dir=$(mktemp -d)
cp rigged/413.glb rigged/423.glb rigged/433.glb rigged/443.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
