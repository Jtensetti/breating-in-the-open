# Knytling women of the first collection

[Builder](../src/finish_harbour.py) · [Contact tests](../src/review_harbour.py) · [Action measurements](poses/harbour-actions.json) · [Measurement source](../src/check_harbour_actions.py)

Each moving copy follows its original pattern. Ten links follow the centre of each curl and carry a TailGrip target. The bend is distributed along the changing tangent, with a tighter terminal hook left on the saddler. Boots are grounded after reduction. The travelling clips use a two-link leg solve, and the turn puts the yaw on the hips. UVs occupy one sheet with separate dyed surfaces and hardware. Small raised scales and stitch details are simplified at close range. No distance meshes or live cloth are included.

| Plate | Triangles | Joints | Export review | Named pairs |
| --- | ---: | ---: | --- | ---: |
| [211](../rigged/211.glb) | 15,113 | 48 | [Sheet](poses/211.png) · [Measurements](poses/211.json) | 10 |
| [221](../rigged/221.glb) | 16,555 | 48 | [Sheet](poses/221.png) · [Measurements](poses/221.json) | 10 |
| [231](../rigged/231.glb) | 15,859 | 49 | [Sheet](poses/231.png) · [Measurements](poses/231.json) | 13 |
| [241](../rigged/241.glb) | 17,165 | 49 | [Sheet](poses/241.png) · [Measurements](poses/241.json) | 13 |

## Fitting decisions

**211** keeps the canvas satchel centred above the tail, as in the rear view. I lifted the bag 26 mm to free the upward coil. The root-to-tip span grows from 146.8 to 323.7 mm. The nearest sampled tail vertex stays 27.8 mm from the satchel and comes within 7.45 mm of a longitudinal rail with a 15 mm radius. The rail checks the reach behind the hands.

**221** keeps the split visible in the rear elevation. The first ten-link fit dragged the coil through the embroidered points. Shorter links near the vent let the lower spiral swing out while the coat points rise independently. Their maximum endpoint height difference is 14.6 mm. A trial button centred at (113, 372, 408) mm intersected the tail. The fitted 8 mm radius button at (115, 392, 414) mm has 1.41 mm minimum clearance. At frame 32 the five distal landmarks span 239° around it in the plane of the coil. This is a fitted proxy, without a mount or a load test.

**231** follows the back view where the profile seems to attach the tail to a button. The root is 115 mm to the right of the centre line behind the gather. I continued the shin loops into hidden thighs and recut the apron along the eleven colour boundaries to prevent diagonal smearing. The wider turn clears both shoes. At 93° maximum knee flexion the lifted hem keeps at least 71 mm of floor clearance across the squat.

**241** follows the rear view for the cape side and the opening around the spiral. A wider vent frees the curl. A shorter shoulder swing, additional forearm rotation and a head tilt clear the signalling sleeve. The fingertips rise 52.6 mm above the crest. The wrist remains below it. The selected forward jaw vertices stay at least 44.3 mm from the standing collar. The sewn-in throat is excluded.

## Verification

The Blender re-import ran the 46 listed pair tests across all 227 integer frames per figure, with no remaining intersections in 10,442 pair samples. The action measurements cover 65 frames each. The two props are review geometry only. I inspected the seven views on each sheet after the corrections. The Python validator and Godot headless smoke test passed all four exports and their twenty clips. These tests exclude unsampled subframes and arbitrary blends.

Run in this directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_harbour.py -- 211 221 231 241
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_harbour.py -- --every-frame 211 221 231 241
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_harbour_actions.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_ground.py -- 211 221 231 241
```
