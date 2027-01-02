# Shadowfolk interim actions

[Baking code](../src/finish_shadow_interim.py) · [Evaluation](../src/review_shadow_interim.py) · [Base references](shadow-interim.md)

Each export includes a breathing idle, walk and run loops, a 90° turn and a 65-frame action sampled at 30 Hz. Joints for the feet, hands, seat, mask and garment follow-through use the same time base.

| Plate | Joints | Triangles | Materials | Selected pairs | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| [S304](../rigged/S304.glb) | 48 | 14,382 | 2 | 22 | [Poses](poses/S304.png) · [Report](poses/S304.json) |
| [S404](../rigged/S404.glb) | 46 | 17,296 | 2 | 27 | [Poses](poses/S404.png) · [Report](poses/S404.json) |

## S304 · The Night Watch in the Bell Vault

In `action_S304_listen` the guard steps forward 178 mm and angles her head to listen. The front view decides the side of the rosette. Its centre held at 109 mm to the wearer’s left with less than 0.01 mm of drift in pelvis space. The chain swings as the guard stops at frame 24. A rigid coin follows the end of the chain on its own joint. The first excursion measured 31 mm at the stop in chest space. Subsequent peaks fell to 14, 6 and 3 mm. The pendant settled by frame 53. Sampled pendant vertices stayed at least 17 mm off the bodice.

## S404 · Judge of the Customs Court

In `action_S404_approach_bench` the judge advances 235 mm. Both feet plant by frame 29. The lower pearl settled by frame 44 and the right rear coat edge by frame 58, a difference of 0.47 seconds. A pearl above the back split swept 40 mm sideways in pelvis space. Sampled clearance between pearl vertices and the two coat tails stayed above 39 mm during the approach. The shortest sampled distance from the right panel to the left exceeded 28 mm.

The checks compare the forward displacement of the sash and tail in pelvis space and the lateral displacement of the pendant in chest space. A point has settled when it stays within 1 mm of the final sample through the rest of the action.

## Checks and limits

I adjusted the jacket opening over the judge’s moving knee and corrected the binding of the guard’s bodice piping on the animated copy. Both final GLBs passed the Python rig validator and Godot 4.8 headless smoke test. All UVs lay in the unit square. No exported triangle collapsed in object or UV space. Each export passed all selected triangle contact checks at 227 integer frames across its five clips.

I inspected idle frame 18, walk 15, run 7, turn 15 and the front, side and rear views of the action at frame 29 for S304 and 25 for S404. I saw no obvious tearing, clothing penetration or anatomy faults in those poses. The reports cover the named pairs and samples. They do not predict arbitrary blends or live collisions. No runtime cloth solver or sound playback is included.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_shadow_interim.py -- S304 S404
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_shadow_interim.py -- --every-frame S304 S404
python3 src/validate_rig.py rigged/S304.glb rigged/S404.glb
test_dir=$(mktemp -d)
cp rigged/S304.glb rigged/S404.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
