# 921 verification record

## Commands

The Godot capture used `weather_stress_921_guardian.gd` with `unguarded`,
`gust`, `reverse`, and `still`. Each produced 809 paired poses at 60 Hz.

Each capture was audited in Blender 4.3.2:

```bash
blender --background --python response/live/audit_weather_921_guardian.py -- \
  CAPTURE/921.json OUTPUT/audit-921.json
```

The action measurement used:

```bash
blender --background --python response/live/measure_lookback_921_action.py -- \
  CAPTURE/921.json OUTPUT/action-921-lookback.json
```

The controller lifecycle test used Godot 4.8 and is preserved verbatim in
`lifecycle.txt`.

## Acceptance

- Source GLB hash matched the material roster and expected task hash.
- 35/35 named meshes were captured.
- All five authored clips plus the crossfade sequence were sampled at 60 Hz.
- 130 named-mesh pairs and 105,170 pair-poses were checked per final scenario.
- Gust, reverse, still, and unguarded traces have zero introduced sampled
  triangle intersections and zero unsafe authored bases.
- Godot lifecycle: 22,094 checks, zero failures.
- Final controller uses 51 fitted point-pair guards and no local triangle patch.
- Authored/live montage was visually reviewed; both columns share the same
  frame-50 authored pose and camera framing.

## Rejected ownership trace

The preserved `rejected-leaf-ownership.json` belongs to the initial
six-section calibration. It checked 189 pairs over 809 poses (152,901
pair-poses) and found 86 introduced left leaf/antler pair-poses and 43 right
leaf/antler pair-poses. This evidence led to a narrower, semantically correct
ownership boundary rather than a weaker guard or a broad triangle patch.
