# Workers at the pass

[Standing cuts](horn-shift.md) · [Rig and actions](../src/finish_horn_shift.py) · [Motion measurements](../src/review_horn_shift.py)

Each sheet shows idle, walk, run, turn and three views of the work pose at frame 32. The reports measure the GLBs reimported into Blender at 30 frames per second.

| Sheet and report | Motion observed |
| --- | --- |
| [V105](poses/V105.png) · [report](poses/V105.json) | `action_V105_points` lowers the hips 225 mm. The knees bend to 87.6°. Both heels stay down while the coils shorten from 76.8 to 55.1 mm. The metal hand comes within 0.9 mm of the tan case. |
| [V205](poses/V205.png) · [report](poses/V205.json) | `action_V205_cast` brings the rope up from the right and turns it through 360° on frames 16–48. The rope stays at least 76 mm above the highest horn during that turn. Its smallest sampled clearance from the striped fan behind the left horn is 216 mm over the complete action. |
| [V305](poses/V305.png) · [report](poses/V305.json) | `action_V305_sort` lifts and replaces the offcut in the right pocket, then each of three strips in its own open checked fold. The lowest point of each piece clears its opening before descending. Coat and apron have separate pivots. |

The rope follows a baked path. The coils compress through weights between heel anchors. The cutter guides the pieces with her hands but lacks a continuous grip. The smallest sampled hand gaps were 6.3 mm for the offcut and 1.6, 12.5 and 25.6 mm from the top strip to the bottom. These are nearest triangle distances from vertices on the pieces. No live physics, sound or weather response is embedded.

## Reproduce

From the 3D wardrobe directory with the standing studies present, run

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/finish_horn_shift.py -- V105 V205 V305
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_shift.py -- V105 V205 V305 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_shift.py -- V105 V305 --panels
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_ground.py -- V105 V205 V305
```

All three rigs passed `validate_rig.py` and an isolated Godot 4.8 headless `rig_smoke.gd` check across the 15 clips. Each retained its base triangle count, two materials, UV coordinates in the unit square and no exactly collapsed UV triangles. I inspected all 21 rendered views and saw no obvious tearing, clipping or joint failure. The lowest imported vertex was −0.001 mm at a heel. All 19,976 selected pair tests passed across 681 integer frames. The left coil and middle checked fold each passed a separate self-intersection check across all 227 frames. The checks exclude unlisted contacts, subframes, transitions and in-game collisions.
