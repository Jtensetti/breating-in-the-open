# V421 · The Harbour Buyer in motion

[Register](index.md) · [Atlas](../../veyr-wardrobe/plates/V421.md) · [Base fitting](last-masks.md) · [Animated GLB](../rigged/V421.glb) · [Rig checks](rigs/V421.json) · [Blender crossings](poses/V421.json) · [Godot replay](poses/V421-godot.json)

![Idle, walking, running, turning and three views of the slow procession](poses/V421.png)

The buyer has acquired five houses. Each seal has its own grip on the belt and its own pivot. He is negotiating for a sixth. His procession takes 64 frame intervals for a stride, compared with 30 for a walk and 20 for a run. At the illustrated point the mask turns and he steps past the weighted corner of the long panel.

## What changed from the study

- The [motion build](../src/finish_v421.py) opens a copy of the saved figure. It narrows the inner folds of the trousers, moves the elbow and hand pivots forward and shortens the upper arm mesh hidden inside the sleeve. The right hand has a channel between the wrap and the silk.
- On the first run the cloth crossed the advancing knee and the right forearm caught the long panel. The lower wrap now flares below the seals. The leg weights fade into the seat earlier and the stride fits the shortened hem. The west panel hangs farther out and higher than in the drawing. A second fitting pushed the rear of the wrap clear of the trouser gathers after two ivory patches showed through in the procession. This costs some of the dragging silhouette at rest.
- The near model has 14,287 triangles, down from 62,760. It retains one opaque material and per-corner colour. Reduction thins the embroidery. Each metal tablet is rigid, the mask follows the head, and the panel blends across three bones. The 46 joints include paired hand and foot sockets. Of these joints, 26 carry vertex weights.
- Five damped pendulums with different effective lengths and three linked silk springs respond to a periodic driver. The integrator runs at 120 Hz, settles for twelve cycles and samples the last cycle at 30 Hz. Angular stops limit inward travel. The GLB carries baked keys. Do not apply a second live driver to these channels during playback.

## Measured playback

| Clip | Frames including endpoints | Lowest panel point (mm) | Minimum lateral gap (mm) | Highest lower sole (mm) |
| --- | ---: | ---: | ---: | ---: |
| Idle | 73 | 72.048 | 254.271 | 0 |
| Walk | 31 | 47.389 | 254.108 | 0 |
| Run | 21 | 39.615 | 253.375 | 6.164 |
| Turn | 37 | 65.860 | 254.804 | 0 |
| Procession | 65 | 43.527 | 256.147 | 0 |

The [Blender re-import](../src/review_v421.py) found no intersections across 33 named pairs at each of 227 integer frames. These checks cover adjoining seals, seals against brocade and wrap, the mask under the hood, hands, trouser folds and the panel against arms, legs and shoes. The turn covers 90 degrees. During the procession the validator measured 218.4 mm of relative deformation.

The [Godot 4.8 test](../src/test_v421.gd) evaluates imported weights, bind transforms and bone poses on the CPU. The gap is the separation of the projections of both shoes and the low panel below 460 mm along the actor’s sideways axis, corrected for turn. The lowest sole reached ground level in every clip. The short airborne interval in the run is intentional. The five seal rotations reached 2.850°, 2.732°, 2.572°, 2.392° and 2.177° from their respective first poses during the procession. The three silk joints reached 3.448°, 7.337° and 9.320°.

These measurements apply to the exported clips and the close model. They do not establish continuous clearance between frames, foot traction under controller travel, live wind response, deep crouching, distance meshes or GPU performance. The static study remains separate from the rig.

## Replay outside the game

Run from the wardrobe studio directory. The [standalone Godot viewer](../src/preview_buyer.gd) starts with the procession. Use 1–5 to select a clip, the arrow keys to orbit and zoom and Space to pause. Append `--check` to test switching all five clips headlessly.

```sh
godot --script "$PWD/src/preview_buyer.gd" -- "$PWD/rigged/V421.glb"
godot --headless --script "$PWD/src/test_v421.gd" -- "$PWD/rigged/V421.glb"
```

To reproduce the export and the seven-view sheet on a working copy, use Blender 5.3.1 and Godot 4.8. Regenerating the files requires renewed review of the stored hashes.

```sh
blender -b --python-exit-code 1 -P src/finish_v421.py -- V421
blender -b --python-exit-code 1 -P src/review_v421.py -- --every-frame --fast
python3 production/register_rig.py V421
```

[Anatomy](reports/V421/anatomy.json) · [Geometry](reports/V421/geometry.json) · [Rig](reports/V421/rig.json) · [Animation](reports/V421/animation.json) · [Cloth](reports/V421/cloth.json) · [Engine](reports/V421/engine.json)
