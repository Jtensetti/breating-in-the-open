# The Wind Reader

[V214](../../veyr-wardrobe/plates/V214.md) · [Rig](../rigged/V214.glb) · [Pose views](poses/V214.png) · [Wind and air gap](poses/V214-wind.json) · [Contact tests](poses/V214.json)

The plate disagrees about the direction and number of pennants. I kept five flies in the colours of the front view. All five follow the same world direction. The blue staff sits farther back to keep its neighbours from catching it on the turn. The two brims are separate bowed surfaces above an open ring of uprights. The original drawing and static studies remain intact.

The animated copy has 16,362 triangles and two materials. The folded wings carry the arm joints and five feather groups each. A three-part tail opens through the back of the tunic. I widened this vent after the outer fans caught both edges. Each leg has a raised ankle, a tarsus and four gripping toes including the rear hallux. The beak follows the original bill profile. The front feathering stays inside the standing collar. Each pennant has four links. The first converts the wind direction into head space, and the remaining three bend with staggered phases. The baked wind shift turns the head while the cloth responds to one common heading. The quarter turn folds the wings before the hips start to move.

## Review

I inspected the seven views after re-import. The tests sample all 227 integer frames at 30 Hz across five clips. The 68 selected pairs include all ten pennant pairs, all twenty combinations of a pennant with a different staff, the brims, the bill, both vent edges against the tail groups, the collar and the wings against the legs and belt. No selected triangles crossed. The shortest sampled distance from upper brim vertices to the lower brim was 45.97 mm. The upright struts are intentional supports across the gap.

The first flag links matched the heading to within 0.1°. The straight line from the base to the last hinge deviated by at most 4.474°. The flag tips can move farther. The sampled iris height at idle was 1.746–1.760 m, excluding the hat and pennants. The wing poses show folding and balance, with no flight cycle. This is a baked wind cue. Live weather, aerodynamic lift and controller motion are outside the test.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v214.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v214.py -- --every-frame --fast
python3 production/register_rig.py V214
```
