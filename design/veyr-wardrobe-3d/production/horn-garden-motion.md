# Cinderweald guardians in motion

[Base cuts](horn-garden.md) · [Rig builder](../src/finish_horn_garden.py) · [Export review](../src/review_horn_garden.py)

The four adult guardians share the Hornfolk core. Each of the fourteen leaves pivots at its own petiole. The brow roots, branches and forks follow the head. The chest, shoulders, elbows and wrists use fitted weight transitions. The metal fittings keep their shape. The movement loops stay in place and the turn uses four small steps.

## V117 · The Mycelium Seeker

[Rig](../rigged/V117.glb) · [Pose sheet](poses/V117.png) · [Measurements](poses/V117.json)

The silver bracer follows the right forearm. The action sweeps the sensor up the bark and lifts the grip above the head. The review uses a flat bark fixture and a 137 mm probe projecting forward from the right grip. The clearance measurement uses the front plane of the fixture. The final panel shows these review pieces. Neither is included in the exported GLB.

The highest grip position was 1.858 m, or 308 mm above the head joint. In the 65 frames of the reach, the probe came within 29.6 mm of the bark. The minimum clearances were 234.5 mm for the bracer and 607.7 mm for the antlers, forks and leaves.

## V217 · The Green Guest

[Rig](../rigged/V217.glb) · [Pose sheet](poses/V217.png) · [Measurements](poses/V217.json)

The hat, its rounded inner lip and the red knot follow the skull. The two ribbon ends hang from separate chains behind the long locks. The review measures the bearing of the line between the two antlers as the guardian turns to listen. It checks each brow attachment and tests the branches and leaves against the open crown, brim and piping.

The head bearing reached 46°. The two antlers retained 46 and 44 triangle contacts respectively at the left and right brow. The open crown, brim and piping stayed clear of the antlers and their leaves.

## V317 · She Who Opens the Cones

[Rig](../rigged/V317.glb) · [Pose sheet](poses/V317.png) · [Measurements](poses/V317.json)

The guardian moves her left arm out of the way, tips the left wool fold over the seedbed and settles the fold against her skirt. The opposite pocket hangs from the hips throughout. The front and rear skirt supports keep the buckled placket centred in this action. The review measures the outermost point of the released fold relative to the inside edge of a 285 mm high seedbed. The last panel includes this temporary fixture.

The first render showed the wool opening as a stiff flap. A second joint now bends the outer lip down after the release starts. At frame 32 the base turned 68° and the edge bent a further 54°. The lip reached 191 mm inside the bed and 255 mm above it. The opposite pocket kept its 119.1 mm width. The lateral centre of the placket stayed within 0.01 mm of the hip centre and the buckle group within 1.54 mm.

## V417 · Winter Guest from the Cinderweald

[Rig](../rigged/V417.glb) · [Pose sheet](poses/V417.png) · [Measurements](poses/V417.json)

The living leaves react to a short crosswind with staggered angles. Eleven damped hem supports carry the 33 metal settings. The review compares the local joint angles in this clip. The spine measurement is the lateral distance between the centre of the gold tree and the spine joint. It measures alignment in the frontal plane.

The largest leaf deflection in the breeze was 28.23°. The hem joints peaked at 5.47° and reached only 2.84° on the frame with the strongest leaf deflection. The tree stayed within 0.27 mm of the spine centreline, and the enamel stayed at least 155 mm above the floor.

## Export checks

All four GLBs passed the Python rig validator and Godot 4.8 headless playback for the five clips each. Each export had two materials, UVs within the unit square and no exactly collapsed UV triangles. The GLB weight checks found fourteen independent leaf pivots on each rig and single-joint binding on the antler shafts and forks.

| Plate | Triangles | Joints | Most influences per vertex | Pair checks | Pose panels |
| --- | ---: | ---: | ---: | ---: | ---: |
| V117 | 16,390 | 56 | 2 | 4,022 | 8 |
| V217 | 16,172 | 59 | 2 | 4,767 | 7 |
| V317 | 17,960 | 61 | 3 | 4,119 | 8 |
| V417 | 17,716 | 66 | 3 | 3,405 | 7 |

Blender re-imported the GLBs and sampled 227 integer frames per character. The 16,313 selected mesh pair tests recorded no crossings. The floor checks covered every vertex at each frame. The lowest value was a shoe at −0.001 mm on V217. The separate ground checker agreed. I inspected the 30 final panels for joint shape, visible seams and cloth clipping and found no obvious faults at the rendered scale.

## Reproduction and limits

Run in the 3D wardrobe directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/finish_horn_garden.py -- V117 V217 V317 V417
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_garden.py -- V117 V217 V317 V417 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_ground.py -- V117 V217 V317 V417
python3 src/validate_rig.py rigged/V117.glb rigged/V217.glb rigged/V317.glb rigged/V417.glb
```

For isolated playback, place the four exports alone in a temporary directory. Pass that directory after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`.

The reviews cover named contacts on integer frames. They do not check every pair, every subframe or transitions between clips. The hair, cloth, leaves and weights have baked motion. There is no live airflow, seed simulation, functional sensor or contact audio. The temporary fixtures serve only to measure clearance.
