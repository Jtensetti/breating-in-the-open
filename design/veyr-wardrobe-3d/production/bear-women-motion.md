# Bearfolk women at work

[Rig source](../src/finish_bear_women.py) · [Action checks](../src/review_bear_women.py) · [Original static tests](../src/check_bearfolk.py)

Each animated copy keeps the original study's proportions and section names. I removed tiny stitch islands, kept the apron stripe boundaries while reducing the rows and columns, and gave the face, paws, working sleeves and main garment shells a larger share of the triangle budget. Fine embroidery and individual hairs lose definition at close zoom. Neither the detailed Blender studies nor their static GLBs change.

| Plate | Original triangles | Animated triangles | Joints | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [811](../rigged/811.glb) | 133,090 | 17,347 | 44 | `action_811_catch` | 12 | [Sheet](poses/811.png) · [Checks](poses/811.json) |
| [821](../rigged/821.glb) | 157,746 | 17,100 | 43 | `action_821_haul` | 12 | [Sheet](poses/821.png) · [Checks](poses/821.json) |
| [831](../rigged/831.glb) | 145,268 | 17,153 | 45 | `action_831_press` | 10 | [Sheet](poses/831.png) · [Checks](poses/831.json) |
| [841](../rigged/841.glb) | 133,412 | 17,318 | 45 | `action_841_address` | 24 | [Sheet](poses/841.png) · [Checks](poses/841.json) |

## 811 · Catching the line

The rescuer takes a braced step and rocks back when the line takes weight. The front and shoulder padding flatten under two separately baked controls. In chest space the mean displacements at four chest and eight shoulder samples reach 12.9 mm inward and 14.8 mm down. The distance between the outside edges of the rigid back ring remained 189.294 mm to the nearest micrometre. The ring stayed engaged with both the webbing and the load tab across 227 samples. The `line` bone marks the attachment point.

## 821 · Drawing water

The hands rise alternately as the elbows fold and the gussets spread. The sampled span across the front pleat widens from 88.2 to 114.0 mm as each hand rises. Every stud assembly continued to overlap its sleeve and insert across 454 checks, one for each side at each integer frame. Grip heights are in world space above the floor.

| Frame | Left grip | Right grip | Left gusset span | Right gusset span |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1.565 m | 1.220 m | 114 mm | 88 mm |
| 16 | 1.392 m | 1.392 m | 101 mm | 101 mm |
| 32 | 1.220 m | 1.565 m | 88 mm | 114 mm |
| 48 | 1.392 m | 1.392 m | 101 mm | 101 mm |
| 64 | 1.565 m | 1.220 m | 114 mm | 88 mm |

## 831 · Kneading

The baker raises her hands before moving them over the board. I rotated the palms down, reshaped the pads and adjusted the approach after the first worktop test exposed a collision before the press. The lower sleeve controls move 29.9 mm toward the elbows, gathering cloth above the cuffs.

I used a horizontal test surface 960 mm wide and 210 mm deep, 1,006.6 mm above the floor, with its near edge 579.5 mm in front of the origin. During frames 29–37 the closest left and right paw vertices came within 0.26 and 0.27 mm of the surface. The vertices within 4 mm of the worktop span about 151 × 129 mm on the left and 150 × 132 mm on the right. The spans bound the sampled vertices. Actual contact area depends on the dough. The left and right sleeves and cuffs stayed at least 49 and 41 mm behind the working edge. No sampled action frame showed a fabric or paw crossing of the work plane.

## 841 · Addressing the council

The envoy's left paw reaches 243 mm across the chest centre line toward the right shoulder. The bell hangs from its own pivot with a separate moving clapper. During the address it swings from −13.2° to +10.7° in chest space. At its closest, the shell remains 24.6 mm from the front of the coat and 156 mm from the head and ruff by sampled vertex distance. The shell top stays at least 35 mm below the pin in world height.

## Scope of verification

The sheets show idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three angles. I inspected the poses after importing the exported GLBs. I adjusted the rescuer's sleeve caps under the straps, widened the keeper's belt over the cream skirt, changed the baker's hand approach and seated the envoy's underarm silk inside the armhole. I saw no obvious tearing, clipping or anatomy fault in the corrected sheets. All 58 selected mesh pairs were clear at the 227 integer frames per character including clip endpoints.

The four GLBs passed the Python validator and Godot 4.8 headless smoke test. Each has two opaque materials, per-vertex colours, UVs in the unit square and no zero-area triangles in the mesh or UV audit. The JSON files report checked contacts on the re-imported exports. The floor measurement uses the actual sole geometry, including the envoy's separate stacked heels.

These are baked motions. The line and well rope are implied, the baker's bench is a test surface and the bell has no audio. The tests cover selected contacts at integer frames. They do not predict garment clearance under arbitrary blending or external forces.

Run the checks from the 3D wardrobe directory with Blender, Python and Godot available.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bear_women.py -- 811 821 831 841
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bear_women.py -- --every-frame 811 821 831 841
python3 src/validate_rig.py rigged/811.glb rigged/821.glb rigged/831.glb rigged/841.glb
test_dir=$(mktemp -d)
cp rigged/811.glb rigged/821.glb rigged/831.glb rigged/841.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
