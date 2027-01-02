# Men of the Dry Nave

[Motion assembly](../src/finish_nave_men.py) · [Evaluation](../src/review_nave_men.py)

These motion copies use the pattern and proportions of each original study. The export recipe takes fewer samples along the fine stitching and cords. It keeps the mask shell and its eye details together and shapes the trousers and the separate skirts to allow the knees to bend. Each GLB contains two materials, a UV sheet, foot and grip points and five clips sampled at 30 Hz.

| Plate | Joints | Triangles | Pairs checked | Evidence |
| --- | ---: | ---: | ---: | --- |
| [412](../rigged/412.glb) | 37 | 12,318 | 15 | [Poses](poses/412.png) · [Report](poses/412.json) |
| [422](../rigged/422.glb) | 46 | 17,682 | 18 | [Poses](poses/422.png) · [Report](poses/422.json) |
| [432](../rigged/432.glb) | 45 | 17,430 | 15 | [Poses](poses/432.png) · [Report](poses/432.json) |
| [442](../rigged/442.glb) | 39 | 15,976 | 16 | [Poses](poses/442.png) · [Report](poses/442.json) |

## 412 · The Rope Maker

In `action_412_pull` the hands travel towards the belt as the mask pitches down. The ends of the collar tuck under the folds of the cowl. The flap on the left thigh has a separate pivot for the high step. The first idle showed the waistcoat through the cowl. I raised the outer rolls while keeping the front low. The forward reach of the two grip points shortened from 596 to 307 mm. Mask pitch varied between 20° and 25°. Sampled mask vertices stayed at least 17 mm from the cowl, which remained more than 251 mm above the waist marker.

## 422 · The Winter Herdsman

The first step of `action_422_saddle` blends into a seated riding posture. The long purple panels lift and part over the thighs. The spire follows the head, and the fleece on either side moves with the shoulders. A ray pointing out of each upper thigh hit the corresponding panel at 54% of the distance from hip to knee in all seven held frames, 58 to 64. In the action the measured mask-to-fleece distance stayed above 54 mm and the lowest point on the lined skirts stayed over 20 mm above the floor. A raised outer roll covers the shoulder seams.

## 432 · The Coppersmith

In `action_432_carry` the arms gather a flat copper sheet against the smooth front of the apron. The fitted hem and side laces move clear of the legs while the arm holds steady. The review copy of the sheet measures 609 × 570 × 3.3 mm. At its closest it sat 0.92 mm from the apron. The left fastening kept at least 260 mm away and the right at least 263 mm. From frame 39 the nearest measured points on each hand stayed within 11.5 mm of the edges. No tested triangles crossed the sheet.

## 442 · The Ferryman

The front and profile settle the hood position. The ochre hood stays up for all clips. In `action_442_catch` the left hand reaches up for the line, then sweeps across the chest. The torso turns beneath the cape. The left grip rose from 936 to 1,387 mm. Its lateral offset changed from 502 mm left of the pelvis to 185 mm right. The shoulder line rotated from +12° to −40°. The centre of the mantle stayed at least 228 mm to the right of the hips in the rotating shoulder frame.

## Checks and limits

Both the Python validator and Godot 4.8 headless smoke check passed all four exports. No triangle collapsed in object or UV space and the UVs fit in the unit square. I checked every integer frame of idle, walk, run, turn and action, 227 frames per character. No selected pair crossed on the final exports. Distances sample vertices against triangles unless stated otherwise.

I inspected idle frame 18, walk 15, run 7, turn 15 and the three action views at frames 47, 62, 48 and 28 respectively. I saw no obvious tearing, clothing penetration or anatomy faults in those poses. The cloth uses baked motion. The copper sheet is a separate test object. There is no horse, rope or live physics interaction in the exports.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_nave_men.py -- 412 422 432 442
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_nave_men.py -- --every-frame 412 422 432 442
python3 src/validate_rig.py rigged/412.glb rigged/422.glb rigged/432.glb rigged/442.glb
test_dir=$(mktemp -d)
cp rigged/412.glb rigged/422.glb rigged/432.glb rigged/442.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
