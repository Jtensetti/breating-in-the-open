# 732 · The Potter

The [Hearthbound potter](../../../veyr-wardrobe/plates/732.md) wears a short charcoal jacket, a mustard sash and two separately cut striped apron panels over gathered trousers. The source plate asks for each front panel to follow its own thigh while the white-tipped brush passes through the divided rear opening. The [source checks](weather-732-fox-evidence/source-proof.json) bind this isolated trial to branch commit `4aec9c26771d90c2f8c9e6e21b3416961acb262c` and the approved close export SHA-256 `ac3994cd1cfdfc597ea63b4ea6b0912186566379374b17bc5570b11e563827a8`.

The [controller](weather_fit_732_fox.gd) applies eight additive chains across 18 joints. Limits are 2.8° across the seven-joint brush, 1° per two-joint ear, 1.15° per panel and hem, 0.9° per rear vent and 1.8° on the silk sash. Ten mesh sections move: brush, both ears, sash ends, both front panels, both back panels and both jacket vents. The other 18 sections retain their imported transforms.

## Wheel action and independent cuts

[Action measurements](weather-732-fox-evidence/action-measurements.json) cover all 129 samples of `action_732_wheel` at 60 Hz. The left front panel carries 84.763% of its skin weight on `panel.L` and `hem.L`; the right carries 84.726% on `panel.R` and `hem.R`. Each has exactly 0% weight on the opposite panel chain. Relative to the hips, the panel-centroid trajectory correlates with the matching thigh at 0.967 left and 0.962 right, versus 0.447 and 0.535 for the opposite thigh. The live panel centroids remain 256.24–563.71 mm apart.

For clearance, the distal brush subset contains vertices with more than 50% combined weight on `brush_04` through `brush_06`. Across the complete live action its minimum sampled clearance is 89.825 mm from the left back panel, 90.231 mm from the right back panel, 135.262 mm and 140.968 mm from the two jacket vents, and 174.128 mm from the gathered trousers. No distal sample comes within 1 mm of those parts.

[Matched views](weather-732-fox-evidence/matched.jpg) show the authored pose on the left and the guarded gust response on the right at [action sample 21](weather-732-fox-evidence/pose.json). The bottom row isolates the rear opening. Blender uses approximate source colors and no weather shader.

The GLB contains no pottery-wheel mesh. This trial therefore verifies independent panel skinning, action tracking and brush clearance against the character geometry, but cannot verify contact with a wheel surface or an astride seating constraint against a physical wheel.

## Guard derivation and full-clip audit

The initial 158 skin-weighted point guards were deliberately tested before local triangle guards were added. They missed nine gust contacts between the [sash ends and trousers](weather-732-fox-evidence/points-gust.json). In reverse flow they missed two sash/front-panel contacts, 35 sash/trouser contacts and one back-panel/trouser contact in the [reverse failure record](weather-732-fox-evidence/points-reverse.json). Those records remain evidence; they are not accepted results.

The final fit adds four local triangle guards built from the exact failed triangle pairs plus their one-ring neighbours:

| Trace | Moving part | Obstacle | Moving triangles | Obstacle triangles |
|---|---|---|---:|---:|
| Gust | Knotted silk ends | Joined seat and folded trousers | 62 | 30 |
| Reverse | Knotted silk ends | Left split apron | 27 | 36 |
| Reverse | Knotted silk ends | Joined seat and folded trousers | 78 | 56 |
| Reverse | Left back apron | Joined seat and folded trousers | 8 | 8 |

The five imported clips and a six-second crossfade were sampled at 60 Hz. Both weather traces use signed horizontal wind, carrier velocity and vertical flow through dry, wet, freeze and thaw phases. Reverse flow inverts the direction and increases wind speed by 25%. Blender independently reskins every captured pose and evaluates triangle BVHs.

| Trace | Poses | Pair/pose comparisons | New pair contacts | Peak moving section | Chain backoffs |
|---|---:|---:|---:|---:|---:|
| [Gust](weather-732-fox-evidence/gust.json) | 809 | 182,025 | 0 | 17.915 mm | 239 |
| [Reverse](weather-732-fox-evidence/reverse.json) | 809 | 182,025 | 0 | 18.984 mm | 213 |
| [Still](weather-732-fox-evidence/still.json) | 809 | 182,025 | 0 | <0.001 mm | 0 |

All ten moving sections exceed 0.1 mm in both weather traces. The still trace remains below 0.001 mm. The final audits record no unsafe base decision and no contact pair that is absent from the matched authored pose. Existing authored seams and attached-part intersections remain present; this is not a zero-contact asset.

[Lifecycle testing](weather-732-fox-evidence/lifecycle.json) passes 15,378 checks. Wetness lowers summed joint offsets from 8.544° to 5.721°. Freeze drift reaches 0.056° and thaw permits a 2.985° change. Deliberate point-probe collapse is rejected in all 67 trials; 164 of 1,944 exaggerated angular offsets trigger the guard. The local triangle code executes 195,256,320 candidate comparisons in the lifecycle sweep without a false rejection.

## Scope

This is an isolated CPU-skinned Godot 4.8 and Blender 5.3.1 trial. It does not change the approved rig, global register, production status or game client. It samples discrete 60 Hz poses rather than continuous collision, does not simulate cloth or fur strands, does not test a physical pottery wheel, GPU rendering, distance meshes, device performance, multiplayer crowd interaction or client lifecycle integration. It is evidence for a later production review, not final live acceptance.

## Reproduction

Run from the 3D wardrobe directory with Godot 4.8, Blender 5.3.1, Python with NumPy and SciPy, and ImageMagick:

```bash
set -euo pipefail
L="$PWD/response/live"
E="$L/weather-732-fox-evidence"
D="$(mktemp -d)"

godot --headless --path "$PWD" --script "$L/weather_stress_732_fox.gd" -- "$PWD/rigged" "$D/control" unguarded 732
python3 "$L/fit_weather_probes_732_fox.py" "$D/control/732.json" "$D/probes.json"
python3 "$L/patch_weather_probes_732_fox.py" "$D/control/732.json" "$E/points-gust.json" "$D/probes.json"
python3 "$L/patch_weather_probes_732_fox.py" "$D/control/732.json" "$E/points-reverse.json" "$D/probes.json"
cmp "$L/weather_probes_732_fox.json" "$D/probes.json"

godot --headless --path "$PWD" --script "$L/test_weather_fit_732_fox.gd" -- "$PWD/rigged/732.glb"
for trace in gust reverse still
do
  godot --headless --path "$PWD" --script "$L/weather_stress_732_fox.gd" -- "$PWD/rigged" "$D/$trace" "$trace" 732
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_732_fox.py" -- "$D/$trace/732.json" "$D/$trace.json"
done
python3 "$L/measure_potter_732_action.py" -- "$D/gust/732.json" "$D/action-measurements.json"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/visual_weather_732_fox.py" -- "$D/gust/732.json" "$D/visual"
montage "$D"/visual/{quarter,side,rear-quarter,vent}-{Authored,Live}.jpg -tile 2x4 -geometry +8+8 -background '#20242b' "$D/matched.jpg"
```
