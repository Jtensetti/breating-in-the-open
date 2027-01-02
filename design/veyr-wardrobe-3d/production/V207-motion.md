# The Dust Rider · V207

[Assignment](V207-handoff.md) · [Raised seat](poses/V207.png) · [Low seat](poses/V207-seated.png) · [Clearance report](poses/V207-clearance.json) · [Animated GLB](../rigged/V207.glb)

Claude supplied two Python source files for a transient copy of the preserved study. Codex ran both, adjusted reduction and corrected the jacket fit. The first reduction exceeded the budget. The revised sampling retains the tapered brush, both blue flowers, the cord and the individual boot lacings at 17,508 triangles, two materials, 42 joints and 19 skinned meshes. The exporter checks the original Blender file's digest before and after the operation.

The rear drawing governs left and right. The brush starts centred over the breeches. Seven linked segments sweep sideways during the trot. Both feet use fixed stirrup targets while the hips rise. The measured seat height varies from 612.3 to 693.4 mm in the local test frame. A riding controller must supply the rider transform. The scene contains no horse, stirrups, reins or saddle surface.

The first animated export passed the extra brush checks but the jacket cut the saddle belt on all five clips. Moving the lower edge outwards and extending the transition further up the waist cleared the belt. The final sampled pairs in [the export report](poses/V207.json) had no intersections across 227 integer frames. At the trot the nearest sampled jacket point stayed 23.43 mm from the brush and the upper flower landmarks stayed at least 255.97 mm above its highest point. The brush root is intentionally attached inside the breeches. Only the free portion was checked against the trousers.

Codex inspected the exported poses at the top and bottom of the rise. The jacket parts over the tail and the blue flowers remain visible. There was no obvious tearing, clipping or anatomical defect in those views. Idle, walk, run, turn and trot passed both the Python validator and the Godot 4.8 headless smoke test. These are isolated playback tests. Baked secondary motion does not include live wind or cloth simulation.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v207.py -- V207
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v207.py -- --every-frame --fast V207
python3 src/validate_rig.py rigged/V207.glb
```
