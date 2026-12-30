# Willowmere · four Elven women in motion

[Static cuts](elf-women.md) · [Rig builder](../src/finish_elf_women.py) · [Export review](../src/review_elf_women.py)

Each builder opens the saved study and adjusts a working copy. These four figures share the continuous torso, armholes and inseam of the static studies. Two joints move each long ear. The hips, soles and hand grips have named attachment points. The loops are in place and the turn rotates through 90°. The ears, hair, cloth, tool and fruit use baked keys. These exports do not include live wind, cloth simulation, metal impact sounds, buoyancy or changes to wet fabric.

| Model | Triangles | Joints | Exported vertices | Action | Review |
| --- | ---: | ---: | ---: | --- | --- |
| [V101 · The Rooftop Cartographer](../rigged/V101.glb) | 16,850 | 40 | 18,607 | `action_V101_measure` | [Sheet](poses/V101.png) · [Contacts](poses/V101.json) |
| [V201 · The Race in Oruun](../rigged/V201.glb) | 17,250 | 36 | 18,895 | `action_V201_start` | [Sheet](poses/V201.png) · [Contacts](poses/V201.json) |
| [V301 · The First Cherries of Summer](../rigged/V301.glb) | 17,124 | 45 | 19,282 | `action_V301_pluck` | [Sheet](poses/V301.png) · [Contacts](poses/V301.json) |
| [V401 · Presiding Judge of the Water Court](../rigged/V401.glb) | 16,782 | 38 | 17,127 | `action_V401_disembark` | [Sheet](poses/V401.png) · [Contacts](poses/V401.json) |

## Drawing checks on the exported clips

- **V101** · Two pivots hinge the ivory map as it moves from the waist to the raised knee. The other flap swings clear. The left arm reaches the edge and all five mechanical fingers have individual pivots. Earlier grabs passed through the map. I opened the approach and curled the thumb above and the fingers below the edge. At frame 32 the nearest sampled gaps were 1.51 mm for the index finger, 2.62 mm for the thumb and 5.80 mm from the map to the trousers. The measuring tool stayed at least 46.23 mm from the map during the action. This tests the shape and reach of the grip. Holding force is outside the clip.
- **V201** · The rear jacket point slides down as the rider lowers into the start. At closest approach it was 1.26 mm from the top centre of the scalloped yoke. Their lateral offset stayed under 0.13 mm. The small pockets sit just forward of the side seams. The profile shows them while the rear view keeps the yoke clear. Two pairs of ribbon joints follow the turn of the hat. No horse or saddle was used.
- **V301** · The plait follows the head near the knot and the left shoulder near its tip. Its lowest point stayed 48–63 mm to the left in chest space and 158–206 mm forward of the chest pivot during the action. Six cherries have separate meshes and pivots. Cherry 06 moves from its stem to the right hand. From frame 39 the nearest sampled distance to the hand stayed below 0.90 mm. The cherry ended about 400 mm from the wreath. The other five remain attached.
- **V401** · The deck motion is represented by a short roll and rise in the starting stance. The judge steps up with her left foot and brings the right alongside it. The sleeve and lining lag behind her elbow. The fan counters the chest rotation, retaining its original rake with a vertical axis component of 0.963 throughout the action. Both soles finish 170.01 mm above the deck. Over all five clips the lowest points of the train and trailing sleeve stayed at least 6.97 mm and 56.91 mm above the studio floor.

The V401 sheet includes a review stair 480 mm wide, 392 mm deep and 170 mm high. Its near edge is 245 mm ahead of the origin. On all 65 disembark frames the shoes, train and trailing sleeve cleared a collision box ending 0.25 mm beneath that top. The minimum shoe vertex height over the riser was within 0.003 mm of the target level. The train vertices over the step stayed at least 29.37 mm above it. This proxy tests a single step and is absent from the model.

## Pose review

I inspected the seven views on each sheet. Left to right they show idle, walk, run, turn and three views of the action at frame 32. The first run exposed a loose lapel on V101 and an interrupted shoulder strap on V301. Both pieces had shared sections with leg details. I assigned those vertices to the chest, lifted the strap over the shoulder and redirected the reaching elbow. I also flared the two embroidered back points to keep their edges above the pleats. The silver piping along the judge’s slit originally pulled away as a rigid strip. It now bends with the sewn edge.

The final sheets show no obvious tearing, clipping or anatomical faults at the review scale. The underarm and ankle wraps are angular in close views. The full apron and the judge’s hem hold broad folds as the legs swing. The spacing measurements above use sampled vertices against triangles or the named landmarks. They are separate from the triangle intersection tests.

## Verification

The Blender 5.3.1 review imports each delivered GLB at 30 Hz. I checked the named pairs on every integer frame including endpoints, with 227 samples per figure. All 62 selected pairs returned zero intersecting frames, with 20, 10, 20 and 12 pairs respectively. The JSON files preserve the standard garment report and measure the actual shoes for floor height. The script prints additional action measurements as `FIT` lines.

All 25 validator unit tests passed. Each isolated GLB passed the Python rig validator and Godot 4.8 headless smoke check with moving idle, walk, run, turn and its own action. I compared the tested copies with the deliverables. All primitives have UVs and vertex colours. Each character uses two materials. These tests cover the named contacts and sampled poses. They do not measure foot sliding with a game controller or collisions between sample times.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf_women.py -- V101 V201 V301 V401
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_elf_women.py -- --every-frame --fast V101 V201 V301 V401
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in V101 V201 V301 V401
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
