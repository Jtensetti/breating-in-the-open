# Elven performers in motion

[Rig source](../src/finish_elf_men.py) · [Evaluation](../src/review_elf_men.py) · [Drawing choices](elf-men.md)

All four figures have two joints in each ear, two twist controls along each upper arm and forearm, hand grips, sole markers and a seat marker. The walk and run stay in place. The hips carry the turn. The work actions include balance adjustments in local space. The hair, plume, coins, straps, apron, ties and mantle use baked motion.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V109](../rigged/V109.glb) | 14,218 | 48 | 2 | `action_V109_cable_step` | 12 | [Sheet](poses/V109.png) · [Checks](poses/V109.json) |
| [V209](../rigged/V209.glb) | 17,504 | 65 | 2 | `action_V209_leave_table` | 12 | [Sheet](poses/V209.png) · [Checks](poses/V209.json) |
| [V309](../rigged/V309.glb) | 16,612 | 47 | 2 | `action_V309_recovery` | 14 | [Sheet](poses/V309.png) · [Checks](poses/V309.json) |
| [V409](../rigged/V409.glb) | 16,470 | 44 | 2 | `action_V409_procession` | 13 | [Sheet](poses/V409.png) · [Checks](poses/V409.json) |

## V109 · The Cable Dancer

The [close view](poses/V109-cable.png) shows the trailing foot gripping the wire while the other retracts its hooks. The metal teeth rotate together on a hinge at each toe. I fitted the straps over the toes and moved both thigh cinches below the hip bend. The upper branches of the tattoo stayed fixed relative to the chest to the nearest micrometre while the harness shifted up to 9.85 mm.

The test cable has a 16.41 mm radius. Its axis runs parallel to Blender X through Y −172.82 mm and Z −16.41 mm. One sole stayed planted, with the hooks reaching 12.06 mm below the cable axis and a sampled 0.34 mm radial gap. The circumscribed 96-sided cylinder did not intersect the hooks in any action frame.

## V209 · The Card Player in the Tent

The hips descend from 0.93 m to 0.59 m. The shoulders turn 46° before the player stands. The curls stayed at least 40 mm above the eye embroidery. All 22 coins swing on separate pivots. A sampled coin tilted 15° relative to the head, and the minimum sampled gap between the coins and ears was 99 mm. The seated pose is authored without a chair.

## V309 · The Tightrope Walker on the Brewery Roof

The [view from below](poses/V309-rope.png) shows the recovering foot swinging out before passing the planted shoe. The original turn and recovery brought the two shoes through each other. I widened the turn, then delayed the forward pass until the feet had separated. The longitudinal stripes are part of the tights. The mid-calf vertices held their positions relative to the shins to the nearest micrometre.

The rope runs parallel to Blender Y at X zero, with a radius of 14.43 mm and its crown at zero. The planted sole rolls ±11° and stays within 0.002 mm of the tangent plane. The edges of the shoes can dip below the crown of the rope. This clip expects a narrow support.

## V409 · Master of the Canal Pageant

I lengthened the stance phase so the supporting shoe stays down through the high step. The left shoe rises 287 mm. The upper gathered folds kept their shape relative to the thigh to the nearest micrometre. The mantle uses a three-joint chain starting at the shoulder. The hem angle relative to the right thigh varied between 20° and 108°. The minimum sampled clearance from the legs was 162 mm.

## Verification

The four GLBs passed the Python rig validator and Godot 4.8 headless smoke test. All four have nonzero triangle area in object and UV space and UVs within the unit square.

The pose reports cover 227 integer frames per character. I found no triangle crossings in the 51 selected pairs. Each work check includes all 65 action frames. Gap values sample vertices against the opposing surface. These checks do not establish continuous clearance at subframes, during arbitrary animation blends or under game physics. The rope and cable are review fixtures only. The actions apply no grip forces.

I inspected idle frame 18, walk 15, run 7, turn 15 and the action from three directions. The action sheets use frame 20 for V109, frame 32 for V209 and V309, and frame 49 for V409. The extra views show the cable at frame 20 and the rope at frame 26. I saw no obvious tearing, clothing penetration or anatomy faults in the corrected poses.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf_men.py -- V109 V209 V309 V409
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_elf_men.py -- --every-frame V109 V209 V309 V409
python3 src/validate_rig.py rigged/V109.glb rigged/V209.glb rigged/V309.glb rigged/V409.glb
test_dir=$(mktemp -d)
cp rigged/V109.glb rigged/V209.glb rigged/V309.glb rigged/V409.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
