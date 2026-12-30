# Elven women in motion

[Rig source](../src/finish_elf_river.py) · [Evaluation](../src/review_elf_river.py) · [Base choices](elf-river.md)

Each export includes a breathing idle, walk and run loops, a 90° turn and a separate action. The ears use two joints each. V218 and V418 each use six plait joints and a separate brush. The hand and shoulder pivots follow each model's arm proportions. The ankles follow the stance in each drawing. The cloth, earrings and hair use baked motion.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V118](../rigged/V118.glb) | 15,564 | 46 | 3 | `action_V118_zip_turn` | 16 | [Sheet](poses/V118.png) · [Checks](poses/V118.json) |
| [V218](../rigged/V218.glb) | 16,878 | 54 | 2 | `action_V218_gallop` | 15 | [Sheet](poses/V218.png) · [Checks](poses/V218.json) |
| [V318](../rigged/V318.glb) | 17,332 | 58 | 2 | `action_V318_unwind` | 15 | [Sheet](poses/V318.png) · [Checks](poses/V318.json) |
| [V418](../rigged/V418.glb) | 17,348 | 54 | 2 | `action_V418_market_turn` | 21 | [Sheet](poses/V418.png) · [Checks](poses/V418.json) |

## V118 · Afterparty in Haldren

The 116° turn keeps the zipped front at its pattern length while the hip point swings on two joints. The main zip starts with arc-length spacing. A second pass on the animated copy evens out the distance between tooth centres at the tightest bends. The review identifies all 43 metal islands and measures all 42 intervals throughout the turn. The measured pitch ranged from 18.900 to 18.904 mm. The small clearance between the side point and the boot shaft remained above 31 mm at the sampled vertices.

The first animated wrap passed through the thighs. I added separate front and back controls to lift the two edges. The plated shoulder, upper casing, elbow hinge and forearm casing each keep their own shape. The patent finish is retained on the red wrap.

## V218 · The Moonlight Ride

Three damped angular springs per side drive the two shoulder panels in the riding action. Their acceleration responds to the increasing wind load and the direction of the turn. I sampled the spring motion at 120 Hz and baked the rotations at 30 Hz. The [rear three-quarter view](poses/V218-lining.png) shows the contrasting lining during a turn. Both panels stayed over 304 mm from the seat fabric at the sampled vertices.

The side projection measurements sum triangle areas for the pale lining. These are geometric projections before occlusion. The lowest point of the rider's boots clears the floor by 28.84 mm in the stirrup pose. The horse, saddle and reins are outside this model.

## V318 · A Summer Guest at the Hot Spring

The hip tie starts on the wearer's left. Eighteen columns carry the striped sheet, its edging and the cream panel around the hips and onto a common tangent for the [unwound view](poses/V318-unwind.png). The measured gap between reference points on the cut grows from 135 mm to 1.38 m. The olive shorts remain in place. The clip demonstrates the opening of the cloth under tension. It does not simulate a hand pulling the wrap or dropping it on the ground.

After accounting for splits at UV and shading seams, the rose wrap remains one connected sheet. I found no nonadjacent self-crossings in its triangles across the five clips. The toe and heel blocks on each sandal stayed level to the nearest micrometre throughout.

## V418 · The Widow in the Market Square

I lifted the lower hem after a separate run check found one fold dipping 11 mm through the floor. The revised hem stayed at least 10.4 mm above the floor. The market turn combines a shoulder turn with a glance under the upturned disc. The sampled clearance to the ears stayed over 108 mm. The green clasp on the plait stayed over 509 mm from the separate skirt pins. The braid, clasp and brush remained over 103 mm from the gathered back and side folds at the sampled vertices.

## Verification

The four GLBs passed the Python rig validator and Godot 4.8 headless smoke test. All four have nonzero triangle area in object and UV space and UVs within the unit square.

The pose reports cover 227 integer frames per character. I found no triangle crossings in the 67 selected pairs. The measurements cover all 65 frames of each special action. Distances sample vertices against the opposing surface. These checks do not establish continuous clearance at subframes, during arbitrary animation blends or under game physics.

I inspected idle frame 18, walk 15, run 7 and turn 15. I also reviewed the action from three directions. The action sheets use frames 24, 16, 28 and 22 respectively. The extra views show the riding panels at frame 46 and the released skirt at frame 64. I saw no obvious tearing, clothing penetration or anatomy faults in the corrected poses.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf_river.py -- V118 V218 V318 V418
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_elf_river.py -- --every-frame V118 V218 V318 V418
python3 src/validate_rig.py rigged/V118.glb rigged/V218.glb rigged/V318.glb rigged/V418.glb
test_dir=$(mktemp -d)
cp rigged/V118.glb rigged/V218.glb rigged/V318.glb rigged/V418.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
