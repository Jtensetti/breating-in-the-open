# Plate 813 Bearfolk child: isolated live-response trial

This trial is limited to plate **813** and does not change the approved rig,
production status, global registries, materials, portraits, distance assets or
game client. The source rig SHA-256 is
`6b53515525ddc0f723c578d7cb30c4a7bf1da16ea065ad5379700c9bc556a338`.
It is a child character in age-appropriate, fully covering winter clothing.

## Atlas and geometry fit

The exact atlas sheet shows a young brown Bearfolk character in a quilted
yellow one-piece suit, blue knitted scarf, red braces, three wooden toggles,
brown knee and seat reinforcements, blue boots with red loops, and a small
round tail opening. The GLB preserves those cues as 35 separately named mesh
parts. The weather layer owns only the existing `tail`, `ear.L`, `ear.R`,
`scarf.L` and `scarf.R` bones. The keyed `SeatPadding`, quilted shell, toggle
placket, three toggles and braces remain authored; there is no copied Foxfolk
brush, vent, panel or sash semantics.

The pose-matched [authored/live visual](weather-813-bear-evidence/matched.jpg)
uses action frame 68, the measured minimum-depth seat pose. The geometry is
CPU-skinned from the captured Godot transforms. Blender approximates the
source material values and does not reproduce the runtime weather shader.

## Collision and lifecycle evidence

Godot 4.8 sampled all five imported clips plus a 360-sample six-state
crossfade at 60 Hz: **809 paired poses per trace**. The independent,
memory-bounded Blender BVH audit checks all 160 named moving/moving and
moving/static pairs, or **129,440 named pair/pose comparisons per trace**.
Static obstacles are skinned and released one at a time; the audit does not
reduce pair coverage. Gust, reverse and still each have zero unsafe authored
baselines and zero introduced named-pair contacts. The point-only comparison
also passes, so no local triangle patches are present or claimed.

| Trace | Tail peak | Ear peaks | Scarf-end peaks | Backoffs | Unsafe / introduced |
|---|---:|---:|---:|---:|---:|
| Gust | 0.735 mm | 0.477 / 0.479 mm | 3.701 / 3.718 mm | 2 | 0 / 0 |
| Reverse | 0.738 mm | 0.480 / 0.480 mm | 3.707 / 3.728 mm | 2 | 0 / 0 |
| Still | <0.001 mm | <0.001 / <0.001 mm | <0.001 / <0.001 mm | 0 | 0 / 0 |

The lifecycle test executes 19,698 checks with zero failures. Wet response is
attenuated from 3.191 degrees dry to 1.813 degrees wet, frozen reversal drift
is 0.0 degrees, and thaw produces 1.563 degrees of reversed change. It rejects
64 of 540 deliberately exaggerated joint cases and all 39 weighted
vertex-coincidence negative controls. The stale-source hash, duplicate
begin/end and one-second hitch controls are also rejected.

## Plate action measurements

The authored `action_813_sled` clip has 129 captured samples. The seat
reinforcement changes depth by 53.747 mm from its first sample; at frame 68
the `SeatPadding` principal scale reaches 0.730. This is authored seat
compression, not an additive weather deformation. The live tail retains at
least 10.060 mm vertex clearance to the seat reinforcement and 7.640 mm to
the rear brace across the clip.

The three wooden toggle meshes measure approximately 146--148 mm along their
longest sampled axis and 51--65 mm along their shortest average axes. The
left paw approaches the lowest toggle to 0.541 mm at frame 50, while the
middle toggle reaches 7.729 mm at frame 82. The right paw remains remote in
this action. These are discrete vertex-clearance grip proxies. The GLB has no
mitten mesh and no sledge mesh, so literal mitten grasp, sledge pressure and
sledge collision are **not verified**. The seat scale is authored animation,
not pressure simulation.

## Rebuild

Run from the wardrobe 3D directory with Godot 4.8, Blender, Python with NumPy
and SciPy, and ImageMagick. Use a fresh capture directory.

```bash
L=response/live
R=/path/to/rigged
D=/tmp/veyr-813

for mode in gust reverse still point-only; do
  godot --headless --path "$L" --script weather_stress_813_bear.gd -- \
    "$R" "$D/$mode" "$mode" 813
  OPENBLAS_NUM_THREADS=1 blender -b --factory-startup --disable-autoexec \
    --python-exit-code 1 -P "$L/audit_weather_813_bear.py" -- \
    "$D/$mode/813.json" "$D/$mode-audit.json"
done

godot --headless --path "$L" --script test_weather_fit_813_bear.gd -- \
  "$R/813.glb"
OPENBLAS_NUM_THREADS=1 blender -b --factory-startup --disable-autoexec \
  --python-exit-code 1 -P "$L/measure_sled_813_action.py" -- \
  "$D/gust/813.json" "$D/action-measurements.json"
OPENBLAS_NUM_THREADS=1 blender -b --factory-startup --disable-autoexec \
  --python-exit-code 1 -P "$L/visual_weather_813_bear.py" -- \
  "$D/gust/813.json" "$D/visual"
```

## Limits

This is an isolated CPU-skinning and sampled BVH trial, not production
acceptance. It tests discrete 60 Hz poses, not continuous collision; it does
not simulate cloth or fur strands, a physical sledge, mitten contact, GPU
rendering, distance meshes, device performance, multiplayer crowds or client
lifecycle integration. Existing contacts are tolerated only when already
present in the corresponding authored pose; no audit threshold was weakened.
