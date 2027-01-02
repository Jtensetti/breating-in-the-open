# V113 rail lift · Blender design preview

The close rig and both distance cuts keep their original animation. This study applies an optional correction to each freshly evaluated rail-lift pose. The two virtual grip points move together up to **99 mm forward**. A prop using the original depth trajectory would need to follow that change.

![Frame 17 above frame 24. In both the three-quarter and profile pairs the original is on the left and the preview on the right.](V113-lift.jpg)

Frame 17 is above frame 24. Each view shows the original on the left and the preview on the right. The side view shows the gloved fingers clearing the trousers.

## Motion

[The correction](V113_lift_preview.py) eases in from frames 4 to 16, holds through frame 25 and eases out by frame 38 at 30 fps. A forward shoulder rotation of up to 12° keeps the wrist target within reach. A two-link inverse kinematics solve adjusts each upper arm and forearm, preserving the elbow plane relative to the reach. The wrist compensates for the change in forearm angle. Neither bone lengths nor socket transforms relative to the hands change.

The two sockets keep their original height, lateral position and orientation within numerical tolerance. Their separation at integer frames 24–64 stays within 0.00055 mm of 542.084 mm. Their mean height rises 613.643 mm from frame 24 to frame 56. The maximum measured positional error relative to the intended forward path was 0.000292 mm.

## Re-import checks

[The check](check_V113_lift.py) loads the original GLBs separately for each run. It compares all 26 original surface pairs with the existing integer-frame evidence, then checks 22 additional pairs. It samples 227 integer frames across five clips and 102 additional quarter frames during the correction, for 47,376 pair checks per version across the three tiers. A crossing counts once per pair and sample, regardless of how many triangles cross.

| Tier | Original crossings | Preview crossings | Minimum hand vertex to leg, left / right | Minimum cuff vertex to pocket, left / right |
|---|---:|---:|---:|---:|
| [Close](report/V113-10m.json) | 181 | 0 | 16.03 / 27.08 mm | 80.06 / 87.34 mm |
| [40 m](report/V113-40m.json) | 139 | 0 | 20.57 / 38.48 mm | 83.52 / 90.79 mm |
| [120 m](report/V113-120m.json) | 82 | 0 | 53.38 / 55.57 mm | 87.48 / 92.31 mm |

The 402 original crossings comprised 362 hand–leg and 40 gauntlet plate–leg samples. The distances shown are one-way vertex-to-surface measurements during the corrected lift. Wrist origins remain within 0.001 mm of the bearing origins, and the bearing midpoint stays within 0.1 mm of the axis. The quarter-frame probes exposed an existing floor dip of up to 0.172 mm. The correction leaves the measured floor extrema unchanged.

## Reproduce

Run from the 3D wardrobe root with Blender 5.3.1. Set PREVIEW to the folder containing these scripts. The check imports the existing V113 loader and reads the three GLBs plus their original motion evidence. Output goes to the temporary directory.

```sh
PREVIEW="$PWD/production/refinement/V113-lift"
OUT="$(mktemp -d)"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$PREVIEW/check_V113_lift.py" -- "$PWD" "$OUT"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$PREVIEW/view_V113_lift.py" -- "$PWD" "$OUT/V113-lift.jpg"
```

This preview covers sampled surfaces on re-imported models. Continuous collision, a loaded rail, clip blending and playback of the correction in a game engine remain untested. The approved rig, exported animations and distance meshes are unchanged.
