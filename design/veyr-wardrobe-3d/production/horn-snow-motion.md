# Snow and evening dress in motion

[Four static cuts](horn-snow.md) · [Rig builder](../src/finish_horn_snow.py) · [Independent re-import and fixture review](../src/review_horn_snow.py)

The five clips share an adult Hornfolk skeleton. The three loops stay in place. Four short steps carry the quarter turn. Hair, sleeve transitions, skirt panels and hardware use the individual meshes and joint landmarks of each drawing. The fittings stay rigid within each connected metal part.

## V120 · Soot and Snow

[Rig](../rigged/V120.glb) · [Poses](poses/V120.png) · [Checks](poses/V120.json)

The crosswind starts at the right shoulder and lifts the points in sequence. The inner cape uses its own front and rear supports. The review casts six horizontal rays through each flank between 0.77 and 1.22 m above the floor on every action frame. It records the frame of the largest rotation of each point and follows each lower edge.

The three points at the right peaked on frames 23, 27 and 32. The left followed on 33, 37 and 41. The lowest edges of the six points rose through ranges of 169–207 mm. The inner cloth intercepted all twelve rays in each of the 65 frames.

## V220 · The Ice Race

[Rig](../rigged/V220.glb) · [Poses](poses/V220.png) · [Checks](poses/V220.json)

The race action uses a long stride, forward lean and higher recovery of the trailing foot. Two short jacket tails lift clear of the red seam. The last panel repeats the profile against a temporary snow background. For each leg the review counts connected pieces after joining positions rounded to one micrometre, measures knee flexion and counts contacts with the boot at the binding.

Both knees flexed through a range of 23.6°–107.6°. Each cord stayed in one piece and retained 18 triangle contacts with its boot. An early profile render exposed a jacket branch moving with the boot. The corrected weights bind that upper island to the torso. All 93 vertices in the embroidered branch stayed within 9.6 mm of the jacket.

## V320 · The Hostess at the Last Toast

[Rig](../rigged/V320.glb) · [Poses](poses/V320.png) · [Checks](poses/V320.json)

The left foot passes over a low bench. The narrow join above the slit lifts with the thigh while independent supports move the two hems apart. The right foot stays planted. The last panel adds the 197 mm high test bench. Distances to the far edge are positive once the toe or ankle has passed it.

At frame 32 the sole was 82 mm above the bench and the ankle was 76 mm beyond the far edge. An initial rotation of the slit pulled the upper hem through the adjacent cloth. The final rig gathers this part towards the waist with a separate translation.

## V420 · The Theatre Owner on Opening Night

[Rig](../rigged/V420.glb) · [Poses](poses/V420.png) · [Checks](poses/V420.json)

The owner fans the train to both sides, sits and stands before folding the two sections back. The temporary row of three seats is shown only in the last panel. The review checks the animated surfaces against the chair backs, seats and supports. The boot measurement uses the innermost edge of the train below 0.48 m relative to the outside of each boot. It is absent when the whole train is above that height. The seat gap includes edges crossing the leading edge of the centre cushion.

The frame with the seated owner shows both trains spread above the side cushions. The smallest measured gap at the centre seat was 0.81 mm. The lowest train vertex above either side cushion stayed 16.8 mm clear. Where the train reached boot height, the smallest lateral margins were 87.6 mm at the right boot and 89.3 mm at the left.

## Export checks

All four GLBs passed the Python validator and Godot 4.8 headless smoke test for all five clips each. Each horn vertex is weighted to the head joint. Every hardware vertex had one weight. The copper train, slit, cape points and short racing tails all use weighted supports.

| Plate | Triangles | Joints | Most influences per vertex | Pair checks | Pose panels |
| --- | ---: | ---: | ---: | ---: | ---: |
| V120 | 16,950 | 47 | 3 | 4,313 | 7 |
| V220 | 16,170 | 41 | 2 | 3,632 | 8 |
| V320 | 16,394 | 44 | 4 | 4,703 | 8 |
| V420 | 17,668 | 42 | 2 | 4,606 | 8 |

The 31 final panels showed no obvious tearing, detached embroidery or anatomy faults at the review scale. The exported UVs remained in the unit square with no exactly collapsed UV triangles. The named checks recorded no crossings in 17,254 pair tests across 908 integer frames. Testing every vertex against the floor on these same frames gave a minimum of −0.001 mm.

The additional self-intersection probe found no crossings in the inner cape on all five clips or in the final left split skirt during its 65-frame bench action. Use the optional `--panels` command below for a sweep of both panels across all clips.

## Reproduction and limits

Run in the 3D wardrobe directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/finish_horn_snow.py -- V120 V220 V320 V420
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_snow.py -- V120 V220 V320 V420 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_snow.py -- V120 V320 --panels
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_ground.py -- V120 V220 V320 V420
python3 src/validate_rig.py rigged/V120.glb rigged/V220.glb rigged/V320.glb rigged/V420.glb
```

For isolated playback, place the four exports alone in a temporary directory. Pass that directory after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`.

The fixtures are measurement and rendering aids. They stay outside the exports. The GLBs carry baked responses. Live wind, contact sounds, automatic seat fitting and runtime detachment of the theatre train would require game logic. The named checks cover integer frames. They do not test every mesh pair, transitions between clips or subframes.
