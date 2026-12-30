# The Lift Mechanic · V110

[Assignment](V110-handoff.md) · [Study](../../veyr-wardrobe/plates/V110.md) · [Animated GLB](../rigged/V110.glb) · [Landing](poses/V110.png) · [Reach](poses/V110-reach.png) · [Measurements](poses/V110.json)

Claude returned no patch for this assignment after reaching its usage limit. Codex built the moving copy directly from the original tailoring functions. It has 16,739 triangles, two materials, 39 bones and a nine-link tail and a target at the tip. It keeps the goggles, segmented left arm and red bag by the right hand. The profile drawing guides the outboard placement of the springs. The bag sits forward of the waist for access after landing. The static study is unchanged.

## Land, rebound and reach

Each leg has two rigid anchors at the straps. A piston aims between them. The coil shortens along that axis while both stops keep their shape. The moving copy uses five turns with a narrower wire for clearance under load. In the action the boots start about 66 mm off the floor. At frame 24 the spans reach 155.58 mm on the left and 155.50 mm on the right, down from about 169 mm. The minimum axial pitch minus the uncompressed wire diameter is 13.33 mm. The linkage report also compares the cap centres sampled from the piston mesh to their target joints. The largest end error in the action is 0.0002 mm.

An early reach took the right hand through the satchel. The hand now comes around the buckle. Over frames 46–55 the nearest sampled fingertip stays 2.30–2.59 mm away. The shoulder, hand and sleeve remain connected in the front, side and rear views. The straps stay at the knees and the tail remains behind the body. The pose sheets show maximum compression and the subsequent reach.

The re-import check covers all 227 integer frames of the five clips and 14 selected pairs. No crossings remained among these pairs. Pitch clearance is an axial calculation on a uniform helix. The action is a baked landing, with no live spring force, lift car, finger grasp or payload. The rig passed the Python validator and Godot 4.8 headless smoke test.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v110.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v110.py -- --every-frame
```
