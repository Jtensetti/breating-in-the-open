# Individual motion across three distances

[Viewer](../src/preview_motion_lod.gd) · [Actor](../src/motion_lod_actor.gd) · [Playback test](../src/check_motion_lod.gd) · [Measured switches](evidence/motion-lod.json) · [Individual Motion 03](../portrait/motion/README.md)

From a checkout with the GLBs present, run Godot 4.8 in the wardrobe directory. These scripts run outside the game.

```sh
cd design/veyr-wardrobe-3d
godot --resolution 1280x720 --script "$PWD/src/preview_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" 721
```

Try the courier's listening action. Pause as her ears turn, then switch between the three cuts. The ear joints keep their orientation while the brim, tips and scarf simplify. Use any other atlas ID in place of 721.

| Key | Control |
|---|---|
| 1 to 6 | Idle, walk, run, turn, greeting and the plate action. Press the number again to replay. |
| Q, W, E | Jump to 10, 40 or 120 m. |
| Up and down | Approach or recede. The close cut switches out at 42 m and back at 36 m. The far cut appears at 124 m and leaves at 114 m. |
| Left and right | Orbit the subject. |
| F | Toggle fixed framing and the actual camera distance. Fixed framing enlarges the distance cuts for inspection. |
| Space | Pause or resume playback. |

## How playback works

The actor checks the close GLB against the motion manifest. It verifies the plate action, maps each distance skin by named bone and hierarchy, and checks its inverse bind matrices against the live rest pose. The two imported distance scenes are freed after their mesh resources and remapped skins have been attached to the close skeleton. The viewer keeps the three sets of meshes resident. Switching changes visibility only. The close player continues to animate the skeleton, face and hands even when the close mesh is hidden. The distance cuts use skeletal motion and omit close-only morph detail.

The [original preview](preview_lod.gd) still tests each export's embedded five clips independently. The following test exercises the six active performances from Individual Motion 03.

```sh
out="$(mktemp -d)"
godot --headless --script "$PWD/src/check_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" "$out"
godot --headless --resolution 1280x720 --script "$PWD/src/preview_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" --smoke
```

Append one or more IDs to the first command for a subset. Without IDs, every entry in the motion manifest must have both cuts. The combined report includes SHA-256 digests for the motion and distance files, the distance sequence, expected tiers, measured phase and pose errors, and per-clip sampled skin travel in millimetres. Each clip covers 14 distances and eight switches, including a direct near/far round trip. Idle, walk and run each cross a cycle boundary. The test samples a representative weighted vertex for each joint on each surface, preferring a strong influence and long lever arm. This catches local actions such as ear turns that a few evenly spaced samples can miss. It measures skeletal skinning on the CPU. It does not evaluate morph shapes, garment collisions or rendered silhouette changes.

## Mixed crowd on the target device

```sh
godot --resolution 1280x720 --script "$PWD/src/preview_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" --crowd
out="$(mktemp -d)"
godot --resolution 1280x720 --script "$PWD/src/preview_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" --benchmark "$out/crowd.json"
```

Keep the window focused and at its starting resolution. Each row at 10, 40 and 120 m includes a representative of all eight peoples. The three rows use distinct plates and staggered in-place idle, walk and run phases. The perspective camera has a 39° vertical field of view. There are two directional lights, one with shadows out to 55 m, and a matte ground plane.

After 60 warm-up frames, the benchmark collects 300 frame intervals using a monotonic clock. It records median, nearest-rank p95 and maximum, engine process time, viewport CPU and GPU render times where reported, visible draw calls and primitives, shadow draws and memory monitors. Missing counters appear as null. Partial timing streams include their sample counts. The report records hardware, renderer, driver, resolution, scale, MSAA, actual VSync mode, model hashes, active surfaces and placements. The viewer requests disabled VSync. A driver or compositor can still limit presentation. Shared memory counters include engine resources and all resident cuts.

The benchmark requires a rendered window. The headless smoke check only exercises scene setup, camera and playback. The mixed crowd measures shared frame cost. Per-character GPU time and full-game performance need separate measurements.

## Full wardrobe crowd runs

Run the [batch runner](../src/batch_motion_lod.py) from the wardrobe directory. Python 3 launches [Godot 4.8](../src/batch_motion_lod.gd) with the same camera, stage and measurement routine as the single crowd. Each command needs a fresh output folder.

```sh
python3 src/batch_motion_lod.py --smoke /tmp/veyr-placements
python3 src/batch_motion_lod.py /tmp/veyr-device
```

Add `--godot /path/to/godot` to select the executable. The first command checks the cast, camera, playback and visible tier without collecting timings. The second runs 27 rendered windows in succession. Keep them focused and at 1280 × 720. Each window uses 60 warm-up frames and 300 measurement frames. Every report describes a whole crowd. The coverage index links each ID and distance to the associated reports.

Nine casts of 24 include all eight peoples. Three guest slots repeat an actor from another cast. Within each cast every character rotates through 10, 40 and 120 m. Together the 648 placements cover 639 distinct actor and distance combinations.

The [headless scene report](evidence/batch-smoke.json) covers all 27 casts. Rendered device measurements are still pending.
