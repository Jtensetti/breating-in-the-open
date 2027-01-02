# Elven summer actions

[Baking code](../src/finish_elf_summer.py) · [Evaluation](../src/review_elf_summer.py) · [Base references](elf-summer.md)

Each character carries a separate rig with two joints in each ear, arm twist controls, foot and grip points. The clips use a 30 Hz sample rate. Each GLB contains the breathing idle, walk and run loops, a 90° turn and a separate action.

| Model | Action | Joints | Triangles | Material count | Pairs checked | Evidence |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [S101](../rigged/S101.glb) | `action_S101_line_change` | 48 | 16,576 | 3 | 18 | [Poses](poses/S101.png) · [Report](poses/S101.json) |
| [S301](../rigged/S301.glb) | `action_S301_bell_swing` | 51 | 17,306 | 2 | 21 | [Poses](poses/S301.png) · [Report](poses/S301.json) |
| [S401](../rigged/S401.glb) | `action_S401_pearl_turn` | 54 | 17,800 | 2 | 25 | [Poses](poses/S401.png) · [Report](poses/S401.json) |

## S101 · The Current Runner

Each shoe carries separate inner and outer contact pads with a gap in the rubber. The centres of those contact planes are available to the game through the `Inner.L`, `Outer.L`, `Inner.R` and `Outer.R` joints. The character shifts from the right line to the left and keeps both feet down during the transfer. The contact sequence was right at frames 0–24, both at 25–39, then left at 40–64. The measured pad midpoints on the two lines were 438 mm apart. The pelvis shifted 385 mm.

The hinge on the left arm follows the upper casing as a rigid unit. The open cuff bends around the joint and follows the outward motion of the reaching arm. At sampled cuff vertices the elbow gap stayed above 14.5 mm and the clearance to the forearm casing above 8.2 mm. I tested flat reference planes under the two pads. Cable deformation, force balance, friction and controller logic remain outside this GLB.

## S301 · The Blue Dyer’s Midsummer Night

One rosette sits at the left opening. Its measured centre stayed within 0.01 mm of its original location in pelvis space. The long sash ends follow the skirt. The flowers and gold vines follow the bell sleeves through opposing swings of the arms. The hands each travelled more than 650 mm from back to front in pelvis space. The left bell stayed at least 83 mm from the rosette at the sampled vertices.

## S401 · The Pearl Merchant’s Summer Ball

A seven-link chain carries the long strand. The mantle responds at the waist and the hanging drops sweep back a little later. During the turn the lower pearl remained more than 34 mm outside the left shoe in pelvis space. Sampled strand vertices remained at least 188 mm from the shoes. The turn itself kept the pearl 53 mm or more above the floor. A separate check on the exported strand and string across the five clips found the lowest point in run frame 9 at 35.7 mm. The report traces the lowest pearl’s centre in the horizontal plane every four frames.

To separate the drape from the turn of the body I measured motion in pelvis space. The low fold settled by frame 47 and the last pearl by frame 60, a lag of about 0.43 seconds. A reference point counts as settled when its forward coordinate stays within 1 mm of the final sample through the rest of the clip.

## Checks and limits

The first turn lifted the knees through the skirts. I lowered the leg lift and changed the side clearance. The merchant’s drape needed extra depth to stay outside the skirt during walk and run. The first runner action caught the nape tie on the lit harness at frames 17–19. I moved the hanging part of the tie back on the animated copy.

The corrected exports passed the Python rig validator and Godot 4.8 headless smoke test. All UVs lay in the unit square. No exported triangle collapsed in object or UV space. The 64 selected contact pairs showed no triangle crossings. The checks covered 227 integer frames per GLB. The reports list the selected pairs and action measurements. These checks cover baked motion at the sampled times. They cannot establish clearance in arbitrary blends or under live physics. The geometry has no runtime collision response, cloth simulation or sound triggers.

I inspected idle frame 18, walk 15, run 7 and turn 15. The final three views on each sheet show the action at frame 19, 15 or 24, respectively. I saw no obvious tearing, clothing penetration or anatomy faults in these corrected poses.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf_summer.py -- S101 S301 S401
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_elf_summer.py -- --every-frame S101 S301 S401
python3 src/validate_rig.py rigged/S101.glb rigged/S301.glb rigged/S401.glb
test_dir=$(mktemp -d)
cp rigged/S101.glb rigged/S301.glb rigged/S401.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
