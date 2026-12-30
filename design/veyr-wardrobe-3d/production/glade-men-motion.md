# Cloud Orchard · Four men in motion

[Skins and actions](../src/finish_glade_men.py) · [Membrane sampling](../src/finish_glade_young.py) · [Export review](../src/review_glade_men.py)

These four rigs use the original men's patterns in memory. All four wings have distinct roots behind the shoulders. The motion copies preserve their original camber near the hinges and curve the vane tips farther back so the long wings can pass in front of the short pair. I resampled each surface to four cells across and 18 along its length. An embedded 256 × 1024 image supplies amber tracery and varying opacity. Each vane has root, middle and tip bones. The smaller pair follows the leading pair by approximately two frames in the idle flick, gait and launch. Each side has two joints to bend the feelers.

| Plate | Neutral triangles | Motion triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [312 · The Glacier Pilot](../rigged/312.glb) | 154,052 | 16,651 | 29,685 | 41 | 47 | [Poses](poses/312.png) · [Contacts](poses/312.json) |
| [322 · At the Noonday Well](../rigged/322.glb) | 141,144 | 17,239 | 27,320 | 55 | 43 | [Poses](poses/322.png) · [Contacts](poses/322.json) |
| [332 · At the Fruit Press](../rigged/332.glb) | 158,952 | 17,455 | 29,481 | 57 | 47 | [Poses](poses/332.png) · [Contacts](poses/332.json) |
| [342 · The Lyrhaven Courier](../rigged/342.glb) | 154,970 | 17,558 | 29,877 | 42 | 42 | [Poses](poses/342.png) · [Contacts](poses/342.json) |

## Plate-specific checks

- **[312](../../veyr-wardrobe/plates/312.md)**. The pale pouch stays at the chest, with the gold ladder buckle centred on the rear harness. In `action_312_pouch_access` the hinged cover lifts before the right hand reaches beneath it. The wings extend and complete a stroke while the buckle stays within 0.01 mm of its original location in chest coordinates. At frame 36 the reaching fingertip was already past the outer edge of the lifted cover. The closest sampled point on the hand came within 3.70 mm of the bag. The roots briefly met during initial opening, so I flattened the camber at the leading edge and repeated the test.
- **[322](../../veyr-wardrobe/plates/322.md)**. The broad hat and gold waist oval remain fixed to the head and belt respectively. I lowered the top flower on each facing to leave a strip of uninterrupted cloth beneath the wing sockets. In `action_322_well_reach` the wings fold as both arms rise. The uppermost sampled flower vertex stayed at least 37.04 mm below the lower wing pivot. The sampled membrane clearance to the side fasteners was at least 168.06 mm.
- **[332](../../veyr-wardrobe/plates/332.md)**. The right leg follows one complete pedal revolution in `action_332_press_pedal`. The point of the hide rises with the knee. The waist knot stays on the left hip while the hanging cloth below it swings separately. I lifted the knot and the strip of press cloth after both passed through the hide at the top of the stroke. The fixed knot stayed within 0.01 mm of its hip location. The ankle rose from 108 to 406 mm above the floor, with the point of the apron lifting 341 mm relative to the hips. The pedal is represented by the ankle path only.
- **[342](../../veyr-wardrobe/plates/342.md)**. I kept the embroidered piece on the wearer's left and the ochre sash ends on his right. In `action_342_dock_launch` the leading pair opens on the first beat and the feet lift from standing. The span between the fore tip joints grew from 301 to 1,171 mm. The leaf cape rose 83.38 mm locally and stayed at least 27.34 mm from sampled wing vertices. The lowest vertex of the two shoes reached 225 mm above the floor.

## Checks and limits

After reimporting the four GLBs in Blender 5.3.1 I evaluated 227 keyed frames per plate at 30 Hz. No vertex dropped below the −0.1 mm floor tolerance. All 179 listed pairs had zero crossing frames, including the six pairs of membranes on every figure. All four exports have three materials, UV coordinates on every primitive and nonzero UV area on each triangle. All opaque primitives include vertex colours.

The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks all passed. The checked copies matched the files in the wardrobe. All four wing chains and both antenna chains contain moving joints. The roots stay fixed relative to the chest during the ordinary turn and pedal action. A separate headless Godot check found four two-sided alpha cards per figure in depth pre-pass mode. Alpha samples ranged from 0.196 to 0.961. That checks the imported materials only. Dark-background sorting in a rendered Godot scene remains unverified.

I inspected seven poses per figure. The first four show the idle, walk, run and turn. The last three show the action from the front, side and back. The open waistcoat clears the worker's raised arms, and the courier's leading wing passes above the embroidered cape during the launch. The earlier saddle insert on 312 showed through the ochre trousers during the run and pouch reach. I narrowed it inside the two contrast inner-thigh panels. The dark triangles at the outer thigh disappeared in the revised views. A narrow edge of the contrasting seat remains visible at the back. The press worker's two cloth ties now move over the apron without cutting through it at the peak of the stroke. I saw no obvious tearing, clipping or anatomical faults in those views.

The boots carry weighted toe joints rigidly with the feet in these five clips. The 322, 332 and 342 sheets precede the addition of the toe joints. I compared the paired exports and found identical triangle indices, positions, normals, UVs, colours and previous keyed values. The maximum difference between the combined toe and foot weights and the previous foot weights was below 0.00000009. At each sampled key the toe's local transform times its inverse bind matrix matched the foot's inverse bind matrix within 0.0000003 per component. Each of those six toes influences between 192 and 315 vertices. I reran the frame, validator and Godot checks with the toes.

The numerical checks use the listed pairs and selected vertex-to-triangle distances. They do not cover every overlap, subframe, terrain contact or foot slide. The close models use simplified ornament and geometry. Lower detail meshes, full texture bakes, live wind, chemistry and audio remain separate work.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_glade_men.py -- 312 322 332 342
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_glade_men.py -- 312 322 332 342
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 312 322 332 342
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
