# Knytling women in motion

[Rig source](../src/finish_knyt_women.py) · [Pose measurements](../src/review_knyt_women.py) · [Pattern choices](knyt-women.md)

The four rigs share an eleven-segment tail, two twist controls on each upper arm and forearm, a foot solver used during baking and a separate skeleton for each set of measurements. Each export includes moving idle, walk and run loops, a 90° turn and a plate-specific action.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V102](../rigged/V102.glb) | 16,022 | 49 | 3 | `action_V102_regulate` | 19 | [Sheet](poses/V102.png) · [Checks](poses/V102.json) |
| [V202](../rigged/V202.glb) | 16,532 | 53 | 2 | `action_V202_wedding_curl` | 11 | [Sheet](poses/V202.png) · [Checks](poses/V202.json) |
| [V302](../rigged/V302.glb) | 15,838 | 49 | 2 | `action_V302_make_lace` | 12 | [Sheet](poses/V302.png) · [Checks](poses/V302.json) |
| [V402](../rigged/V402.glb) | 17,506 | 54 | 3 | `action_V402_three_steps` | 11 | [Sheet](poses/V402.png) · [Checks](poses/V402.json) |

## V102 · The Steam Valve Cleaner

The [reach detail](poses/V102-wheel.png) shows the left hand at the large upper wheel. The arm solver places the exposed fingers at its rim and follows a 58° turn. The throat grille and smaller return wheel stay fixed to the chest. The fingers initially crossed a thigh pouch on the approach. I widened the elbow path, tapered the forearm inside the palm and fitted the wrist guard and gauge to the left arm. The sampled gap between the hand and wheel was 1.18–2.56 mm during frames 21–45. The gauge stayed fixed to its forearm. I also moved the pale hoses inward and gave the translucent shell more room around the knees. The reach is posed with a small gap. There is no live grasp, heat or fluid simulation.

## V202 · The Wedding on the Plain

The bride rolls the tail through 360°. I lifted and widened the scalloped opening so the curled tail passes underneath. The sampled gap to the rim stayed above 31 mm. The spiral ornaments held their positions relative to the head to the nearest micrometre. The two-stage pearl strands moved up to 57 mm relative to the same frame.

## V302 · The Lacemaker Beneath the Square

The [seated close-up](poses/V302-lap.png) looks down between her hands at the seven coloured bands. The hips descend about 141 mm and both grips extend at least 166 mm forward of the hips during frames 22–46. Rays looking up and forward from one central point per band cleared both hands through all 65 action frames. The ruff stayed more than 24 mm from the skull. The cloth bends at the waist and again near the lower border. A chair and bobbins are outside the study.

## V402 · Tea at the Customs House

The platform soles lift in order, left at frame 3, right at 24 and left at 45, counted at a 3 mm threshold. The wearer turns 90°. The wire-supported collar stays with her chest and the largest measured change in collar edge length was below 0.001%. I fitted the upper organza to the moving arm and kept two freer controls for the lower drape. The tassel moves independently of the tail and the sampled gap stays above 60 mm.

## Verification

The four GLBs passed the Python rig validator and Godot 4.8 headless smoke check. I checked the exported model and UV triangles for nonzero area, the unit-square UV bounds and the material counts. V102 and V402 retain one blended layer each. Their appearance can vary with renderer transparency sorting.

The reports cover the 53 listed contacts over all 227 integer frames per character. I found no triangle crossings in those pairs. Gaps sample vertices on one surface against triangles on the other. The tests cover these particular clips. Live wind response, external props, arbitrary blends and collisions in the game client remain untested.

I checked the seven views on each sheet and both details after importing the rigged binaries. Each sheet shows idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three angles. I saw no obvious tearing, clothing penetration or anatomy faults in the corrected poses.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_knyt_women.py -- V102 V202 V302 V402
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_knyt_women.py -- --every-frame V102 V202 V302 V402
python3 src/validate_rig.py rigged/V102.glb rigged/V202.glb rigged/V302.glb rigged/V402.glb
test_dir=$(mktemp -d)
cp rigged/V102.glb rigged/V202.glb rigged/V302.glb rigged/V402.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
