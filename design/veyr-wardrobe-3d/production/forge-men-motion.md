# Hornfolk men in motion · first collection

[Builder](../src/finish_forge_men.py) · [Export review](../src/review_forge_men.py)

These four moving copies use the original pattern functions. The static Blender studies, GLBs and render sheets remain separate. The builder samples the principal contours at lower density, adds knee rings, welds coincident seams and removes zero-area faces. It replaces most horn ridges with coloured growth bands and reduces fine embroidery, fleece tufts and stitching. Two vertex-coloured materials separate soft surfaces and hard fittings. The baked clips share hand sockets, forearm and upper arm twists and in-place foot placement. The controller supplies travel.

Each final sheet shows idle, walk, run, turn and the work pose from the front, side and back. Additional views show the jacket from above on 522 and the hands in three-quarter view on 542. Measurements use the exported meshes and armature re-imported at 30 frames per second. Distances are in metres and the horn bearing is in degrees.

## 512 · The Snow Clearer

[Sheet](poses/512.png) · [Measurements](poses/512.json) · [Rig](../rigged/512.glb)

The collar rests wider and lower than the standing rim of the study. It lifts behind the horns before the head turns first one way, then the other. The beard hangs from the head and the two rear cape joints trail the chest. The first profile render exposed linen through the cape. The revised pattern gives the sleeve less volume and the front panel greater ease. The clearance test now includes both sleeves against the rain cape throughout locomotion as well as the collar, shoulders and rain points against the rigid horns.

The rear collar rim rose from 1.631 m to a peak of 1.683 m. The line between the two horn centres reached −78.8° and +77.6°. Both rain points stayed at least 137 mm below the lower knee pivot throughout idle and the action. A continuous base under the swept locks covers the crown as the head turns. Frame 22 shows the first turn.

## 522 · The Stallion Handler

[Sheet](poses/522.png) · [Measurements](poses/522.json) · [Rig](../rigged/522.glb)

The two arm chains reach together and the cropped green jacket opens at the front. The hem and its gold trim sit higher than in the study to accommodate the forward lean. The paired back flowers stay with the jacket. The hand sockets represent a reach for reins. No mount, reins or tension model is included.

The first run render showed an extension of the seat between the knees. Only the two leg panels now receive extra knee rings. The review also checks the seat height relative to the knee pivots.

On frame 32 both grip sockets reached at least 561 mm forward from the origin. The narrowest vertical gap between the jacket with trim and the belt was 28.9 mm over the 65 work frames. The last panel adds 26° of elevation to the standard rear view.

## 532 · At the Forge

[Sheet](poses/532.png) · [Measurements](poses/532.json) · [Rig](../rigged/532.glb)

A right-hand hammer with a steel head follows the raised arm through a wind-up and downstroke. The wrist guards rotate with the forearms. The hide apron and sash ends follow the thigh swing on separate chains. The plait lags the head across three joints. The first review showed an open hand on the haft. The working glove now wraps around it with four bent fingers and an opposing thumb. These fingers form a fixed grip. The strike moves through open air without an anvil or an impact simulation.

Frame 26 shows the hammer overhead. The hammer head centre reached 2.182 m, then returned to 944 mm on frame 48. The nearest guard surface remained 146 mm from each elbow pivot. The distance from the combined knot and fringe centre to the hip pivot varied by 21 mm.

## 542 · The City Interpreter

[Sheet](poses/542.png) · [Measurements](poses/542.json) · [Rig](../rigged/542.glb)

The right shoulder carries the blue mantle behind the signing arm. The left shoulder rolls forward as the hands pass. The two wrist paths differ in height and depth. The initial tests found contact between fingers and the opposite forearm, so the left shoulder now leads the cross. The underside of each forearm tapers inside the rolled linen. The phrase tests crossing and silhouette with fixed finger shapes. It has no assigned linguistic meaning.

On frame 32 the wrists crossed by 73 mm in front projection with a depth difference of 199 mm. In the last panel the same frame appears at 38° from the front. During the phrase the frontmost sampled mantle vertex within 75 mm of right elbow height stayed at least 20 mm behind that elbow.

## Checks on the exported files

| Plate | Triangles | Joints | Named pair checks |
| --- | ---: | ---: | ---: |
| 512 | 17,776 | 43 | 2,951 |
| 522 | 17,596 | 38 | 2,270 |
| 532 | 17,492 | 42 | 3,405 |
| 542 | 17,130 | 43 | 2,951 |

I inspected all 30 final panels from the re-imported rigs. The sleeve, seat, cuff and gripping hand read cleanly in the revised poses. The two embroidered flowers remain visible in the elevated rear panel. Blender evaluated all 227 integer frames per rig. Across these frames, 11,577 checks of the named triangle pairs found no crossings. The exported UV checks found all coordinates in range and no zero-area UV triangles. The Python validator measured five clips on each file and passed all four. An isolated Godot 4.8 headless smoke test loaded and played the 20 clips with zero failures.

## Reproduction and limits

Run from the 3D wardrobe directory with Blender on the path.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_forge_men.py -- 512 522 532 542
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_forge_men.py -- 512 522 532 542 --every-frame
python3 src/validate_rig.py rigged/512.glb rigged/522.glb rigged/532.glb rigged/542.glb
```

For the Godot smoke test, put just the four GLBs in a temporary directory. Pass its absolute path after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`. Named clearance pairs exclude sewn overlaps and intended attachments. Tests sample individual clips at integer frames. They do not cover every surface, blends, arbitrary equipment, live wind, cloth simulation or contact audio.
