# Four wings in motion

[Standing fits](wingfolk.md) · [Bake](../src/finish_glade.py) · [Measure](../src/review_glade.py)

Each figure starts with her own saved study. The export reduces the opaque sections, rebuilds each curved membrane on 19 cross-sections and adds a separate pivot and two flexible joints per wing. The four membranes share one packed alpha texture with the Basket Dancer’s amber vein pattern. Each model uses three materials.

| Pose sheet | Triangles | Joints | Tested pairs | Work check |
| --- | ---: | ---: | ---: | --- |
| [311](poses/311.png) | 17,131 | 55 | 24 | [The line reach](poses/311.json) extended the wrist 519 mm forward from the origin. The membranes stayed at least 226 mm from the hip coils at sampled vertices. |
| [321](poses/321.png) | 17,897 | 55 | 25 | [First stroke](poses/321.json) kept the four wing centres within 0.001 mm of their individual pivots. The lowest rear point rose 126 mm relative to its starting height. |
| [331](poses/331.png) | 17,819 | 55 | 29 | [The paired lift](poses/331.json) spread the wings to 1,677 mm. Both wrists rose above 1,420 mm. The uneven marigold hems kept a 39–42 mm difference in height and the gathered sleeves cleared the membranes by at least 58 mm. |
| [341](poses/341.png) | 17,860 | 56 | 24 | [Opening the near pair](poses/341.json) starts on the wearer's left, with the opposite pair about 12 frames behind. At frame 12 the two sides reached 504 and 265 mm from the centre. Sampled clearance was at least 23 mm at the shoulder flap and 169 mm at the rear folds. |

I adjusted the depth of the shorter wings after the two membranes met in the walk. The scout’s raised thigh initially came through the side of the coat. I widened the skirt, reduced lateral knee travel and added a breeches test. The marigold dress needed clearance for curls at the sockets. The green wrap needed flexible gold thread on the hem and a wider sash at the back.

The final Python and Godot 4.8 headless checks passed. None of the 102 pairs crossed in the 227 integer frames per GLB. The smallest sampled wing-to-wing gaps during the actions were 3.54, 28.28, 9.97 and 6.46 mm respectively. These are vertex-to-surface samples. Each sheet shows idle, walk, run, turn and three views of the work pose, spaced to keep the extended tips inside the image. I inspected the corrected sheets for tears, limb continuity, clothing penetration and wing attachment.

The saddle measurement uses the lowest starting height of the rear points as a reference. Their minimum relative height was −1.68 mm during settling. There is no physical saddle in the test. The flight and fabric movements are baked. The transparent surfaces were inspected in Blender. Godot GPU sorting, live contact and transitions between clips remain untested.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_glade.py -- 311 321 331 341
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_glade.py -- --every-frame 311 321 331 341
```
