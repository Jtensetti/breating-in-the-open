# Small horns and winter clothes

[Standing studies](crag-children.md) · [Rig and cuts](../src/finish_forge_children.py) · [Export review](../src/review_forge_children.py)

The rig builder uses fresh copies of the original four patterns. It preserves the joined seat and limb rings and the individual fingers and fastening loops. The rigged cuts reduce detail on the curls, embroidery, trim and soles before UV packing. Only 533 adds a prop to the GLB. The paddock rail is a temporary fitting gauge in the pose sheet.

Each sheet shows idle, walk, run, turn and three views of frame 32 from the work clip. All clips use 30 frames per second.

| Sheet and report | Motion observed |
| --- | --- |
| [513](poses/513.png) · [report](poses/513.json) | `action_513_release` rotates five loops in succession and swings the two front panels out 78° each. Each loop intersects its peg at the start and end and clears it in the open pose. The smallest measured hood-to-horn distance is 163 mm. The webbing stays in contact with the trousers. |
| [523](poses/523.png) · [report](poses/523.json) | `action_523_paddock` leans into the rail. The second disc compresses from 39.4 to 30.2 mm and comes within 0.17 mm of the rail. All four discs have independent compression weights. The smallest sampled finger-to-bell distance was 72 mm and no rail crossings were found. |
| [533](poses/533.png) · [report](poses/533.json) | `action_533_loaf` raises the round loaf above the gusset and returns it through the opening. The apron lowers about 11 mm under the load. The two sides of the folded hem stay level to within 0.01 mm. |
| [543](poses/543.png) · [report](poses/543.json) | `action_543_wave` dips the head 25°. The clasp stays attached with at least 79 mm of sampled clearance to the face. The lowest cape point rises 89 mm relative to the hips, overshoots on the return and recovers its start height by frame 64. |

## Reproduce

From the 3D wardrobe directory, run

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/finish_forge_children.py -- 513 523 533 543
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_forge_children.py -- 513 523 533 543 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_ground.py -- 513 523 533 543
```

The measurements use reimported GLBs. Named contact tests compare triangles at integer frames. Distances sample vertices on one surface against triangles on the other. The tests omit unlisted overlaps, intentional attachments, subframes, clip transitions and gameplay collisions. The clips bake the responses to wind, load and compression. They contain no runtime simulation or contact audio. The fastening release and bread placement are staged fitting actions without continuous finger grips.

The four rigged GLBs contain 16,703, 15,022, 17,723 and 16,582 triangles in plate order. The first two use one material each, the other two use two each. All UVs were inside the unit square with no exactly collapsed UV triangles. All four passed `validate_rig.py` and an isolated Godot 4.8 headless `rig_smoke.gd` check across 20 clips. The pose review measured the floor on all 908 integer frames with a minimum of 0.000 mm at report precision and no crossings in 14,301 named pair checks. I reviewed all 28 rendered views after correcting knee patch clipping, sleeve deformation and the framing of the raised cape. I saw no obvious tearing, clipping or joint failure. The loaf comes within 4.4 mm of the fingers.
