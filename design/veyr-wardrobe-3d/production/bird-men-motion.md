# Birdfolk men · Variations in motion

[Neutral patterns](bird-men.md) · [Animation](../src/finish_bird_men.py) · [Contact and pose review](../src/review_bird_men.py)

These rigs were made on copies of the three neutral figures. The five flight groups under each wrist, the three tail groups, the crest and both tarsi change rotation in all five clips on each plate. The walk and run also flex every toe. The wings begin to fold before the hips pivot.

| Plate | Triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | --- |
| [V114](../rigged/V114.glb) | 15,382 | 16,630 | 52 | 52 | [Poses](poses/V114.png) · [Contacts](poses/V114.json) |
| [V314](../rigged/V314.glb) | 17,506 | 20,819 | 54 | 58 | [Poses](poses/V314.png) · [Contacts](poses/V314.json) |
| [V414](../rigged/V414.glb) | 17,020 | 18,459 | 55 | 71 | [Poses](poses/V414.png) · [Contacts](poses/V414.json) |

## Drawing tests

- **[V114](../../veyr-wardrobe/plates/V114.md)**. The lookout lowers his wings and spreads his tail in `action_V114_lower_wings`. The tail spans 378–711 mm and the lowest wing tip travels from about 1,092 to 698 mm above the floor. The closest sampled point on a flight or tail feather stayed 16.29 mm from the coat corners. I moved the vent out over the tail and fixed a buckle that had followed the ankle in the running pose. Across all clips the battery moved less than 0.001 mm in chest coordinates and the buckle stayed fixed to the hips within the same tolerance.
- **[V314](../../veyr-wardrobe/plates/V314.md)**. In `action_V314_hitch_lining` the wings lift before the checked panels turn out and fold back towards the sash. I shifted both folds after finding that the lining passed through itself. I tested each lining for intersections between triangles with no common rest position. None remained. Vertices below the 203-unit mark in the neutral pattern started about 798 mm below the belt. The mean height of each group reached within 2 mm of waist height. The upturned edges remain out to the sides. The closest sampled flight-feather vertex stayed 210.65 mm from the lining.
- **[V414](../../veyr-wardrobe/plates/V414.md)**. I moved the front fringe clear of the coat in the running pose and lifted the rear fringe above the tail. Four independently weighted awards hang above the gold fringe. In `action_V414_rail_lean` the longest pendant touches a horizontal round test rail at frame 36. The rail runs across the body, centred 584.66 mm ahead of the origin and 961.26 mm above the floor, with radius 58.73 mm and length 1.27 m. I set the rail tangent to the extended pendant. I checked the tangent plane for all triangles within the rail's height band. No penetration exceeded 0.001 mm at the sampled frames. The closest vertex of the other three awards stayed 236.51 mm from the cylinder. The four mounts moved less than 0.001 mm relative to the chest. Only the review shows the rail.

## Checks and limits

The reviewer imported the delivered GLBs into Blender 5.3.1 and evaluated all 227 integer frames per figure at 30 Hz, including clip endpoints. The 181 named part pairs returned zero crossing frames. No part passed below floor level by more than 0.1 mm. All six main shells were connected after grouping duplicate exported positions, with two triangles per edge. Each GLB uses two opaque materials, per-vertex colours and UVs with no collapsed triangles.

Each sheet shows idle, walk, run, turn and three views of the action. The action frames are 32, 32 and 36 respectively. I inspected the final 21 views. The folds are stylised, especially the hooked sides of the sweep’s lining and the admiral’s flared side fringe. I saw no obvious tearing, clipping or anatomical faults at the review scale. The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks passed. I compared the tested copies with the deliverables.

The contact tests cover named pairs at exported frame times. They do not cover every combination of trims or feathers, positions between frames, foot slippage or game terrain. The wings, tail, crest, cloth and awards use baked motion. No live wind, collision response, sound, chemistry or client behaviour is included.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bird_men.py -- V114 V314 V414
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bird_men.py -- V114 V314 V414 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in V114 V314 V414
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
