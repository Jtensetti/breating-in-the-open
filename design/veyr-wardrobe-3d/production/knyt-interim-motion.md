# The pack, the fan and the company ship in motion

[Standing fits](knyt-interim.md) · [Bake the clips](../src/finish_knyt_interim.py) · [Measure the exports](../src/review_knyt_interim.py)

Each GLB has a ten-link prehensile tail, arm twists, foot and grip points and five clips. Each sheet shows idle, walk, run, turn and three views of the plate action. The measurements describe the exported clips at 30 Hz. Distances from sampled vertices to the opposite mesh are approximate.

| Figure | Joints | Triangles | Pairs per frame | Evidence |
| --- | ---: | ---: | ---: | --- |
| [S102](../rigged/S102.glb) | 47 | 14,296 | 9 | [Poses](poses/S102.png) · [Measurements](poses/S102.json) |
| [S202](../rigged/S202.glb) | 59 | 16,228 | 13 | [Poses](poses/S202.png) · [Measurements](poses/S202.json) |
| [S402](../rigged/S402.glb) | 50 | 17,834 | 21 | [Poses](poses/S402.png) · [Measurements](poses/S402.json) |

## Action tests

**S102** rolls the whole curl below the battery. The sum of successive local rotations at the root was 360.96° including the small rise of the tail. The casing stayed at least 33 mm above the highest tail vertex and the nearest sampled distance to it was 55 mm. The light on the pack and harness uses an emissive surface.

**S202** reaches behind the saddle. The farthest tail point moved from about 350 to 553 mm behind the origin. During the reach the two ribbons kept at least 53 mm of vertical clearance and 102 mm of sampled separation. Six distinct hinges swing the drops through angles of roughly 1° to 16° with different phases.

**S402** marches under the plume. The tip hinge varied from 2.85° to 10.17°. The plume stayed at least 159 mm above the ship. The tail kept a sampled 205 mm to the rear pearls and 30 mm to the vent. The final rear view shows the sails and the tail opening together.

## Review and limits

The first rigid hem braid dipped 38 mm through the floor in the run. I made the braid follow the cloth. The first moving sash also exposed the red coat through its centre. I eased both returns and bound them to the garment, then added eight pairs against the coat and brocade. The corrected exports showed no crossings in the selected pairs across 227 integer frames per figure. I checked the seven views per sheet, including the rear procession view, after the changes.

The generic sole column in the pose report looks for the word boot, sole or clog and picks up the shaft on S202. The separate whole-mesh floor check samples every second frame and the last frame. That check measured the lowest shoe at ground level in every clip on all three figures. No live wind, friction, saddle or cloth solver was used. All three passed Python validation and Godot 4.8 headless playback.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_knyt_interim.py -- S102 S202 S402
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_knyt_interim.py -- --every-frame S102 S202 S402
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_ground.py -- S102 S202 S402
```
