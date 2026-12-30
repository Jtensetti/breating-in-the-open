# The lower harbour children in motion

[Original cuts](harbour-children.md) · [Rig builder](../src/finish_quay.py) · [Export review](../src/review_quay.py)

The four rigs preserve the children's proportions, including the large head, short step and coiled tail. The tail has eight linked segments and a grip target. The order of rings along the spiral sets the skin weights so adjacent turns can move independently. Hip yaw drives the turn. All cloth and secondary motion is baked.

| Plate and export | Triangles | Poses and measurements | Result in the exported action |
| --- | ---: | --- | --- |
| [213 · First Snow](../rigged/213.glb) | 16,724 | [Sheet](poses/213.png) · [Report](poses/213.json) | The hips descend about 65 mm. Each knee patch stays within 2.54 mm of the knee centre laterally. The back point rises relative to the hip. The nearest sampled tail point stays 36 mm or more from the cape. |
| [223 · At the Well](../rigged/223.glb) | 17,037 | [Sheet](poses/223.png) · [Report](poses/223.json) | The hands reach towards opposite ends of the sloping placket. Closest sampled gaps at the high and low buttons are 2.71 and 2.62 mm. In the following crouch the linen edge clears the tail socket. |
| [233 · Market Day](../rigged/233.glb) | 17,193 | [Sheet](poses/233.png) · [Report](poses/233.json) | The original middle toggle crossed its backing. An open leather eye now guides the reshaped wooden peg. It travels 33 mm out and back with zero intersecting frames. The raised hand follows within 2.34 mm at closest approach. The bow ends stay on opposite sides of the curl. |
| [243 · Off to the Ferry](../rigged/243.glb) | 17,190 | [Sheet](poses/243.png) · [Report](poses/243.json) | The raised knee pushed the coat through the satchel in the first export. The corrected bag clears both the coat and trousers. The boots advance about 175 mm, lift about 67 mm each and finish even at floor level. The bag and tail have different pivots and timing. |

I reviewed the seven poses on each sheet after fitting the sleeves, knee patches, strap and bag. All 63 selected pairs cleared every integer frame of the five clips, 227 frames per figure including endpoints. The measurements use the imported GLBs. Point samples may miss a closer edge. Fingertip proximity does not establish a constrained grip. These checks cover a studio floor with no moving ferry, sled, live cloth or external wind.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_quay.py -- 213 223 233 243
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_quay.py -- --every-frame 213 223 233 243
```
