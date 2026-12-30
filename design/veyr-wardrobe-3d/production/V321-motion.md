# V321 · The Glassblower's Break

[Register](index.md) · [Atlas](../../veyr-wardrobe/plates/V321.md) · [Standing fit](last-masks.md) · [Rigged GLB](../rigged/V321.glb) · [Validator](rigs/V321.json) · [Blender intersections](poses/V321.json) · [Godot playback](poses/V321-godot.json)

![Five movements, including front, side and rear views of the fold inspection](poses/V321.png)

The furnace is hot. During a break the glassblower loosens the shirt, leaves the hood at the back and carries the folded leather apron at his waist. The four individually edged leaves retain their foliage embroidery. The motion copy narrows the inner gathers on the legs, offsets the lower front panels and widens their clearance during strides. The tie remains above the leaves. On the first attempt front leather clipped through the trousers in several poses. The revised fit follows each leg under a fixed sash and separates the apron leaf at the hem.

The action bends forward, lowers the mask and brings the hands close to the apron fold. The elbows use a two-link reach, keeping their position outside the sleeves. The fingertips approach the fold without grasping or dynamically wrinkling it. The model preserves the lowered hood requested by the plate in every clip.

The near model has 17,434 triangles, down from 22,477 in the earlier motion copy. The standing study remains at 179,560 triangles. The GLB is 1,927,156 bytes and has 24,004 exported vertices. The rig has 47 joints and one opaque material. Most of the reduction comes from the mask backing, the ivory shell, the hood and the inner trouser gathers. I kept the prior reduction ratios on the four leather leaves, the hands, the small eye highlights and the forearms.

The four leather hinges use independent damped angular springs. A periodic acceleration drives the simulation at 120 Hz. The exporter samples the settled response at 30 Hz and bakes the channels. Playback has no external wind or live solver.

| Clip | Sampled frames | Lowest apron point (mm) | Largest leaf centroid travel relative to hips (mm) |
| --- | ---: | ---: | ---: |
| Idle | 73 | 561.199 | 29.664 |
| Walk | 31 | 526.039 | 84.479 |
| Run | 21 | 519.689 | 77.078 |
| Turn | 37 | 553.173 | 49.283 |
| Fold inspection | 65 | 528.002 | 29.693 |

Blender reimported the GLB and tested 30 named pairs on each of the 227 integer frames. None of the 6,810 tests reported a crossing. Godot 4.8 sampled the imported skeleton and skinned the apron, hands, sash and clogs on the CPU. During the fold inspection the left front, left rear, right front and right rear centroids travelled 22.270, 29.693, 26.721, 29.452 mm respectively, relative to the hips. The smallest hand-box distance to the sash centre was 244.261 mm. The reference point is the centre of the belt. This measurement cannot establish surface contact. The sash stayed fixed within the reported precision. The clogs reached the ground in each clip.

I inspected the seven views on the new pose sheet. The leather borders and foliage remained readable and the lowered hood left the mask clear. Compared with the earlier sheet, the rolled cuffs look slightly more angular and the fine trouser piping is less distinct in profile. The hand reach approaches the fold without grasping it. I saw no obvious tearing or clipping in those sampled poses. These measurements cover the near model at keyed frames and the named part pairs. Blended motion, live forces, deep crouching, controller movement and distance meshes remain outside this check.

## Reproduce

Run the commands from the wardrobe studio directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v321.py -- V321
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v321.py -- --every-frame --fast
godot --headless --script "$PWD/src/test_v321.gd" -- "$PWD/rigged/V321.glb" | \
    python3 -c 'import json,sys; print(json.dumps(json.loads(next(line[6:] for line in sys.stdin if line.startswith("GLASS "))),sort_keys=True,indent=2))' > production/poses/V321-godot.json
python3 production/register_rig.py V321
godot --script "$PWD/src/preview_glassblower.gd" -- "$PWD/rigged/V321.glb"
```

The independent viewer starts with the fold inspection. Use 1–5 for clips, arrows to orbit and zoom and Space to pause. Append `--check` for the headless five-clip preview check.

[Anatomy](reports/V321/anatomy.json) · [Geometry](reports/V321/geometry.json) · [Rig](reports/V321/rig.json) · [Animation](reports/V321/animation.json) · [Cloth](reports/V321/cloth.json) · [Engine](reports/V321/engine.json)
