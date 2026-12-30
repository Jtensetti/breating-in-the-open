# V321 · The Glassblower's Break

[Register](index.md) · [Atlas](../../veyr-wardrobe/plates/V321.md) · [Standing fit](last-masks.md) · [Rigged GLB](../rigged/V321.glb) · [Validator](rigs/V321.json) · [Blender intersections](poses/V321.json) · [Godot playback](poses/V321-godot.json)

![Five movements, including front, side and rear views of the fold inspection](poses/V321.png)

The furnace is hot. During a break the glassblower loosens the shirt, leaves the hood at the back and carries the folded leather apron at his waist. The four individually edged leaves retain their foliage embroidery. The motion copy narrows the inner gathers on the legs, offsets the lower front panels and widens their clearance during strides. The tie remains above the leaves. On the first attempt front leather clipped through the trousers in several poses. The revised fit follows each leg under a fixed sash and separates the apron leaf at the hem.

The action bends forward, lowers the mask and brings the hands close to the apron fold. The elbows use a two-link reach, keeping their position outside the sleeves. The fingertips approach the fold without grasping or dynamically wrinkling it. The model preserves the lowered hood requested by the plate in every clip.

The near export has 22,477 triangles compared with 179,560 in the standing study, 47 joints and one opaque material. It uses fewer points around fine trim and a simpler mask backing. The cloth hinges are assigned individually and physically respond to a periodic driver using four damped angular springs integrated at 120 Hz, after which the settled cycle is sampled at 30 Hz. The GLB ships baked channels; no external wind or solver is active during playback.

| Clip | Sampled frames | Lowest apron point (mm) | Largest average leaf travel relative to hips (mm) |
| --- | ---: | ---: | ---: |
| Idle | 73 | 561.199 | 29.664 |
| Walk | 31 | 526.039 | 84.479 |
| Run | 21 | 519.689 | 77.078 |
| Turn | 37 | 553.173 | 49.283 |
| Fold inspection | 65 | 528.002 | 29.693 |

The reimport checks in Blender inspect 30 pairs of named parts at each of all 227 integer frames. All are clear. Godot 4.8 replays the imported joints and skins the actual cloth, hands, sash and feet on the CPU. The four apron leaves all move relative to the hips, and the sash's measured displacement is zero in every clip. The four leaf centroids travel 22.270, 29.693, 26.721 and 29.452 mm relative to the hips during the fold inspection. Every clip reaches ground at the clogs. These are near-mesh measurements at exported frames; no guarantee between frames or under live external forces, no controller travel, deep crouch or distance meshes. The high-detail original is unchanged.

## Reproduce

From the wardrobe studio directory:

```sh
blender -b --python-exit-code 1 -P src/finish_v321.py -- V321
blender -b --python-exit-code 1 -P src/review_v321.py -- --every-frame --fast
godot --headless --script "$PWD/src/test_v321.gd" -- "$PWD/rigged/V321.glb"
python3 production/register_rig.py V321
godot --script "$PWD/src/preview_glassblower.gd" -- "$PWD/rigged/V321.glb"
```

The independent viewer starts with the fold inspection. Use 1–5 for clips, arrows to orbit and zoom and Space to pause. Append `--check` for the headless five-clip preview check.

[Anatomy](reports/V321/anatomy.json) · [Geometry](reports/V321/geometry.json) · [Rig](reports/V321/rig.json) · [Animation](reports/V321/animation.json) · [Cloth](reports/V321/cloth.json) · [Engine](reports/V321/engine.json)

