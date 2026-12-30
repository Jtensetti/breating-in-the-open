# V304 · The Candle Maker

[Rig](../rigged/V304.glb) · [Pose sheet](poses/V304.png) · [Measurements](poses/V304.json) · [Builder](../src/finish_v304.py) · [Review](../src/review_v304.py)

## Choosing the cut

The front shows the embroidered hood raised. The rear shows the bare head. This version keeps the hood up, with a folded nape and a full head and ears behind the mask. The lower opening clears the neck. Two short chains carry the hood sides. The ivory mask and the eyes stay rigid on the head, clear of the hood, cowl and doubled ruff.

The builder evaluates the study pattern in a private namespace. It retains the broad mustard trousers, plum jacket, floral apron, wax marks and crescent hand decorations. The moving copy has support rings at the elbows, wrists and knees. It uses fewer star flecks, stitches and pleat samples than the static study. The small metal inlays share one material. The remaining surfaces share another with colour stored per corner.

The gold scallops and each patterned ankle band have separate meshes. The apron and scallops end at the same curved sewing line. There is no duplicate apron behind the loose strip. Each ankle band follows its own joint on the shin. The work action demonstrates the apron replacement only.

## Motion and fit

The Candle Maker takes short steps and leads the turn with her head. An early two-step turn crossed the shoes. Four smaller steps clear them. The waist pins the apron while its lower section follows the leading knee. The ruff rides on the neck and chest. Separate side supports lift the pleats as the elbows come forward and settle during the hold. This removed sleeve crossings during the transition into and out of the bend.

In `action_V304_replace` the hands approach the corners of the apron. The first attempt let the fingers pass through the trim. The revised wrist targets keep both thumbs close to the outer binding while two pivots free the entire scalloped strip, swing it forward and reseat it. All secondary motion is baked.

## Checks on the exported GLB

The near model has 17,900 triangles, 23 meshes, 46 joints and two materials. UV coordinates lay inside the unit square and no exported UV triangle had zero area. The Python validator measured five clips. The isolated Godot 4.8 headless smoke test played all five without errors.

The Blender review re-imported the GLB and checked all 227 integer frames at 30 frames per second. The 19 named pairs gave 4,313 tests with zero triangle crossings. The leg tests include both trouser legs from waist to ankle bands, including the knees. All vertices stayed at or above the floor within 0.01 mm. The independent every-second-frame floor scan also found only the shoes at floor level.

| Measurement | Result |
| --- | ---: |
| Smallest sampled mask gap to raised hood | 13.6 mm |
| Smallest sampled mask gap to cowl | 25.3 mm |
| Smallest sampled mask gap to ruff | 48.7 mm |
| Separation at the 33 matched sewing points on work frame 32 | 129.8–138.9 mm |
| Largest distance to trim during the hold, left hand | 1.14 mm or less |
| Largest distance to trim during the hold, right hand | 1.48 mm or less |

The mask and hand measurements use nearest triangles from sampled vertices. Hand distances use the nearest vertex of each hand and forearm to the binding on each frame from 18 to 47. The sewing points coincide within 0.01 mm throughout the four movement clips and on work frames 0, 16, 48 and 64.

I inspected the seven exported views. The waist stays attached in the run, the ruff clears both raised sleeves and the folded nape stays in place. The front, side and rear work views show frame 32. I found no obvious tearing, clipping or anatomy faults in those panels.

## Reproduction

Run in the 3D wardrobe directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v304.py -- V304
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v304.py -- V304 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_ground.py -- V304
python3 src/validate_rig.py rigged/V304.glb
```

For the isolated Godot test put the rigged GLB alone in a temporary directory and pass that directory after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`.

The clip shows release and reattachment of the same strip. It does not simulate stitches, wax accumulation, dynamic cloth, wind or replacement inventory. The checks cover named pairs on integer frames. They exclude attachment seams, arbitrary equipment, subframes and animation blends.
