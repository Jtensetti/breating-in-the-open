# Bearfolk winter and ceremonial dress in motion

[Rig source](../src/finish_bear_dress.py) · [Re-import checks](../src/review_bear_dress.py) · [Static fit](bear-dress-checks.json)

The rigs use the measurements from the four patterns. The skinned copies keep the original triangle counts. The long skirts have room for the knees and the advancing boot. The feet follow two-link targets, the arm twists are distributed along the sleeves and individual metal pieces are attached to a single bone. All secondary motion is baked.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [S108](../rigged/S108.glb) | 17,824 | 40 | 3 | `action_S108_snow` | 12 | [Sheet](poses/S108.png) · [Checks](poses/S108.json) |
| [V208](../rigged/V208.glb) | 17,826 | 43 | 2 | `action_V208_ride` | 11 | [Sheet](poses/V208.png) · [Checks](poses/V208.json) |
| [V308](../rigged/V308.glb) | 15,932 | 45 | 2 | `action_V308_train` | 11 | [Sheet](poses/V308.png) · [Checks](poses/V308.json) |
| [V408](../rigged/V408.glb) | 17,886 | 44 | 2 | `action_V408_bids` | 12 | [Sheet](poses/V408.png) · [Checks](poses/V408.json) |

## S108 · Turning into the wind

The hostess braces, raises her right forearm and turns 82°. The largest fore-aft distance between her ankles drops from 221 mm in the first step cycle to 150 mm in the second. These are in-place steps. The test does not simulate a snow field.

The export keeps separate emissive materials for the cyan Y and the amber light runs. The cyan strip originally sank into the back of the jacket. Raising it clear of the fabric and binding the three tubes to the chest keeps the three end-ring centres within 3.2 mm of one another at the Y. The light radius there is 16.6 mm. The nearest sampled distance from cyan to the jacket was 9.3 mm. The amber trim cleared the quilt by 5.1 mm or more. Six rear dashes retain the deliberate break around the tail. Two forearm lights follow the forearms and four lower lights follow the hem.

## V208 · Opening the riding skirts

Each skirt half and its woven edge rotate together. The lining follows the vent, the loose end of the cap has a separate bone and the fringed shawl floats forward during the lift. The gap between the front bottom corners opens from 16 mm to 562 mm. The largest relative change of a measured braid edge was 0.0026%. In the first standing frame the nearest sampled distance from the textured boot cuffs to the skirt was 153 mm. Their vertical ranges nearly meet, while the coat flares away from the boot.

The first turn showed a dark stocking through a boot. I tapered the lower rings inside the boot and matched their ankle weights. The riding pose spreads both legs, lowers the pelvis and lifts the feet by 42 mm. A horse, saddle and stirrups were absent from the test.

## V308 · Gathering the train

The single flower cluster follows the right ear, matching the front view. Its centre stayed 37–53 mm above that ear's pivot. I separated the ribbon roots at the knot and kept the descending lengths on independent bones. During the two-paw reach the nearest vertex of each ribbon stayed at least 53 mm behind its shoulder joint along the front-to-back axis. The grip points reach about 550 mm in front of both shoulders. The gesture is empty-handed. An external train would require its own attachment and collision test.

## V408 · Three auction bids

The belt stays steady and the right arm raises the open sleeve. Two joints carry the lining and the weight with a delayed swing. The first moving proof revealed one braid in the counterweight mesh. The corrected pattern keeps both braids in the crown. I widened the opening around the thumb so the bright lining clears the paw. A side view of the three bids revealed a stripe of pleated fabric showing through the left brocade panel. I gave the overlap 4% more width and added a test for that pair.

| Peak frame | Right grip height | Distance travelled by the tip during the bid |
| ---: | ---: | ---: |
| 10 | 1.318 m | 0.968 m |
| 32 | 1.647 m | 1.631 m |
| 53 | 1.937 m | 2.284 m |

The tip returns to its starting position at the end of each bid within measurement precision. The nearest sampled distances from the right paw were 23.5 mm to the open sleeve and 260 mm to the weight. No live pendulum, collision sound or runtime equipment logic is included.

## Review and reproduction

Both the Python validator and Godot 4.8 headless smoke check passed on these four exports. I confirmed five clips, the material counts above and UV coordinates within the unit square. No triangle in the exported meshes had zero area in model space or UV space.

Each sheet starts with idle frame 18, walk 15, run 7 and turn 15. The last three figures show action frame 32 from three directions. I inspected the final sheets and saw no obvious tearing, clipping or anatomy fault in these views. I checked the exported meshes at all 227 integer frames per character including clip endpoints. The 46 selected mesh pairs had no triangle crossings in those samples. The JSON files include all selected pairs and action measurements. Gaps are nearest-surface samples taken from vertices. These tests cover the baked clips on level ground. They cannot establish clearance in arbitrary animation blends or under a live wind, cloth or collision solver.

Run from the 3D wardrobe directory with Blender, Python and Godot available.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bear_dress.py -- S108 V208 V308 V408
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bear_dress.py -- --every-frame S108 V208 V308 V408
python3 src/validate_rig.py rigged/S108.glb rigged/V208.glb rigged/V308.glb rigged/V408.glb
test_dir=$(mktemp -d)
cp rigged/S108.glb rigged/V208.glb rigged/V308.glb rigged/V408.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
