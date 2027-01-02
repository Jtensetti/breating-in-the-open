# S106 · Braking over Haldren

[Static study](bird-alarm.md) · [Animation](../src/finish_bird_alarm.py) · [Frame checks](../src/review_bird_alarm.py) · [Rigged GLB](../rigged/S106.glb) · [Poses](poses/S106.png) · [Contacts](poses/S106.json) · [Rear light check](poses/S106-alarm.png)

`action_S106_braking_stroke` opens the wings, tilts the torso back, fans the tail and brings both talons forward before touchdown. I fixed both rigid cases to the hips, with separate pivots at equal heights. The shoulder guards move with their luminous strips. All ten wing groups, three tail groups, the crest and both tarsi changed rotation in all five clips. The toe joints move in both gaits and the braking stroke.

I reimported the GLB in Blender 5.3.1 and sampled every keyed frame. During braking the span reached 2,186 mm. The frontmost toe vertex reached 470 mm ahead of the origin. The smallest sampled distance from a tail vertex to either case was 175.24 mm. Across all clips the case pivots stayed level within 0.001 mm, and the cases moved by less than 0.001 mm in hip coordinates.

The [rear views](poses/S106-alarm.png) show the stroke at frames 0, 15, 30, 45 and 64 with reduced ambient and studio light. I also cast rays from exported lamp vertices toward the rear, 28° and 60° above horizontal, against the non-emissive surfaces. At least 60 vertices from each shoulder strip assembly and 143 from the body assembly had a clear ray at each elevation on every action frame. Export seams may duplicate vertices. This tests lines of sight and the exported emissive material. Apparent brightness, bloom and detection range in the game depend on the scene.

The rig has 46 joints, 16,044 triangles and 16,912 exported vertices. Each primitive carries vertex colours and UVs with no collapsed triangles. After grouping duplicate positions, each joined body shell was connected with two triangles per edge. The 25 validator tests, isolated Python validation and Godot 4.8 headless motion check passed. The checked GLB matched the deliverable byte for byte.

All 50 named pairs had zero crossing frames over 227 samples at 30 Hz. No vertex fell below the floor by more than 0.1 mm. The sheets cover the four movement clips, three views of the braking stroke at frame 30 and five views from above and behind. I inspected all twelve views. The cyan Y and both shoulder lights stayed legible, with no obvious tearing, clipping or anatomical faults at the review scale. These checks cover named pairs and exported frame times. They do not cover every feather layer, interpolation between samples or terrain. Motion is baked. No live wind, case sounds or gameplay logic are included.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bird_alarm.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bird_alarm.py -- --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
cp rigged/S106.glb "$folder"
python3 src/validate_rig.py "$folder/S106.glb"
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
