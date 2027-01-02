# S101 verification record

## Capture and audit

`weather_stress_S101_runner.gd` captured unguarded, gust, reverse, and still
traces from the exact registered GLB. Each trace contains 809 paired
authored/live poses at 60 Hz over five authored clips and a 360-frame crossfade.

Each trace was audited in Blender 4.3.2:

```bash
blender --background --python response/live/audit_weather_S101_runner.py -- \
  CAPTURE/S101.json OUTPUT/audit-S101.json
```

The action measurement used:

```bash
blender --background --python response/live/measure_line_change_S101_action.py -- \
  CAPTURE/S101.json OUTPUT/action-S101-line-change.json
```

The Godot 4.8 lifecycle output is preserved in `lifecycle.txt`.

## Acceptance

- Source GLB hash matched both the task hash and close-tier material roster.
- 47/47 named meshes were captured.
- Six moving named sections include every mesh weighted to the four owned
  bones; no affected yellow-tab mesh was omitted.
- 261 named pairs and 211,149 pair-poses were checked per final scenario.
- Unguarded, gust, reverse, and still traces have zero introduced sampled
  triangle intersections and zero unsafe authored bases.
- Godot lifecycle: 23,544 checks, zero failures.
- Fifty fitted point-pair guards; no local triangle patch required.
- Split-sole and prosthetic mechanics remain authored and unowned.
- The matched authored/live montage uses identical action frame 20 and camera
  framing in each pair and was visually reviewed.

No guard coverage was weakened and no rejected triangle trace was needed.
