# Birdfolk women · Variations in motion

[Neutral patterns](bird-women.md) · [Animation](../src/finish_bird_women.py) · [Contact and pose review](../src/review_bird_women.py)

Each animation copy keeps the wings as the arms. Five groups of primaries rotate under each wrist. The tarsus links the high ankle to a foot with three front toes and a rear talon. All ten wing groups, the three tail groups and both tarsi changed rotation in all five clips on each plate. The walk and run also moved every toe. Each turn folds the wings before the hips pivot.

| Plate | Triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | --- |
| [V106](../rigged/V106.glb) | 15,846 | 17,774 | 45 | 43 | [Poses](poses/V106.png) · [Contacts](poses/V106.json) |
| [V206](../rigged/V206.glb) | 15,742 | 15,936 | 52 | 50 | [Poses](poses/V206.png) · [Contacts](poses/V206.json) |
| [V306](../rigged/V306.glb) | 17,384 | 20,509 | 52 | 42 | [Poses](poses/V306.png) · [Contacts](poses/V306.json) |
| [V406](../rigged/V406.glb) | 17,654 | 19,202 | 52 | 49 | [Poses](poses/V406.png) · [Contacts](poses/V406.json) |

## Drawing tests

- **[V106](../../veyr-wardrobe/plates/V106.md)**. The brass camera follows the left eye. The upper pouch follows the belt and each large case follows its thigh. In `action_V106_thermal_scan` the lens sweeps from −46.50° to +46.88°. I compared the axes through two circular sections of the barrel and two sections of the bill before its hook. The angular difference stayed below 0.001° throughout all five clips.
- **[V206](../../veyr-wardrobe/plates/V206.md)**. The rider turns through 180° in a bent-knee stance. The first pose review showed the breeches emerging through the skirt. I added a joint to each front panel and included both sides against the legs in the contact tests. At the ends of `action_V206_rider_turn`, rays from 634 of 651 exported yellow-panel vertices cleared the joined torso toward the front camera. Once she faced away, the torso blocked every ray. The top of the crown sways under the crescent. A separate [40 m review](poses/V206-herd.png) shows frames 0, 24, 32, 40 and 64, cropped from a 3840 × 2160 perspective view with 60° vertical field of view. The crescent narrows to a point in profile and the yellow disappears in the rear view. I tested the silhouette without a mount or surrounding herd.
- **[V306](../../veyr-wardrobe/plates/V306.md)**. I changed the ankle fold after the knee caught the bell skirt. In `action_V306_gate_steps`, the left foot takes the first tread, the right takes the second and the left joins it. The hips carry the ascent. Each test tread is 334.31 mm deep and 182.75 mm high. I compared the height of every vertex with the floor or tread under it. The lowest claw finishes at 365.51 mm. Both rear talons lift clear. The largest change in distances from a reference point on the rim to the other sampled rim points was below 0.001 mm. The three tassels swing independently. The stairs appear only in the review.
- **[V406](../../veyr-wardrobe/plates/V406.md)**. I widened the skirt below the corset, opened the copper silk along the outside edge and gave the front pleat its own joint. The raised ankle folds during swing inside the train. In `action_V406_final_note`, the outermost point of the left wing travels from 581 to 1,086 mm left of centre. Sampled points beside the right pin stayed fixed within 0.001 mm in pin coordinates. Every third vertex of the drape was measured against the three tail groups. The smallest sampled distance in the action was 317.36 mm.

## Checks and limits

The reviewer imported the delivered GLBs into Blender 5.3.1 and evaluated all 227 integer frames per figure at 30 Hz, including clip endpoints. The named surface pairs returned zero crossing frames. No part passed below floor level by more than 0.1 mm. All eight main shells were connected after grouping duplicate exported positions, with two triangles per edge. Each GLB uses two opaque materials, per-vertex colours and UVs with no collapsed triangles. The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks passed. I compared the tested copies with the deliverables.

The sheets show idle, walk, run, turn and three views of each action. I used action frames 16, 64, 40 and 32 respectively. I reviewed the final 28 poses and five distance views. I saw no obvious tearing, clipping or anatomical faults at the review scale. The standard bearer’s split panels flare stiffly during the run, and the singer’s rust cloth is narrower than the drawing. Every-frame tests cover the named pairs at exported frame times. Intersections between frames, all possible combinations of decorative layers, foot slippage and collisions with game terrain remain outside the tests. The crest, feathers and cloth use baked motion. No live wind, thermal imaging, chemistry, sound or client behaviour is included.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bird_women.py -- V106 V206 V306 V406
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bird_women.py -- V106 V206 V306 V406 --every-frame --fast --herd
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in V106 V206 V306 V406
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
