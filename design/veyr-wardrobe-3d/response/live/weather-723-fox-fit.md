# 723 · The Meadow Walker

The [Stormkin fox child](../../../veyr-wardrobe/plates/723.md) wears a soft olive hat with a red band, an overlapping wool coat, gathered blue trousers and separate deep boot turnups. The [source checks](weather-723-fox-evidence/source-proof.json) bind this isolated experiment to branch `4aec9c2`, the exact atlas plate and the approved close export. The approved rig remains byte-identical at SHA-256 `40fbdefb5f348b00333304b789cf80fc7d9fedfcb3efe59400547e42bd256b5f`.

The [controller](weather_fit_723_fox.gd) owns eight additive chains across 16 existing joints: seven brush joints, both two-joint ears, independently weighted left and right coat panels and vents, and the hat ribbon. It does not own the twenty boot-fold joints. Those folds and the gathered trousers retain the authored `action_723_highstep` animation. Clover and daisy embroidery and wooden buttons follow their existing mixed coat weights rather than receiving invented joints.

## Calibrated response

The five source clips and a six-second crossfade were sampled at 60 Hz. Both windy traces cover signed wind, carrier velocity, updraft, dry and wet response, freeze and thaw. The reverse trace flips the flow and increases wind speed by 25%. Each trace checks 105 moving-surface pairs over 809 poses with Blender BVH triangle overlap.

| Trace | Poses | Pair-poses | New contacts | Peak brush | Peak ears | Peak coat | Peak hat band |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-723-fox-evidence/gust.json) | 809 | 84,945 | 0 | 8.074 mm | 0.138 mm | 0.436 mm | 0.346 mm |
| [Reverse](weather-723-fox-evidence/reverse.json) | 809 | 84,945 | 0 | 8.346 mm | 0.138 mm | 0.435 mm | 0.345 mm |
| [Still](weather-723-fox-evidence/still.json) | 809 | 84,945 | 0 | <0.001 mm | <0.001 mm | <0.001 mm | <0.001 mm |

The embroidery reaches 0.284 mm and the buttons 0.175 mm because their original weights include independently moving coat bones. All other surfaces remain bit-identical between authored and candidate poses. Thirteen tested surface pairs contain authored contacts during the source clips; the candidate introduces none. No chain backoff or local triangle patch was needed after calibration.

The initial 1.5° ear, 1° panel, 0.8° vent and 2° ribbon fit was rejected, not hidden: it introduced seven ear/ribbon contacts and one coat/trouser contact in [the first gust audit](weather-723-fox-evidence/rejected-initial-gust.json). A first reduction passed gust but introduced two ear/ribbon contacts and one coat/trouser contact under reversed flow in [the first reverse audit](weather-723-fox-evidence/rejected-first-reverse.json). Final conservative limits are 0.1° per ear, 0.18° per panel, 0.12° per vent and 0.1° for the ribbon; the brush remains 2.5° per joint. This makes garment and ear response intentionally subtle.

## Child high step

[High-step measurements](weather-723-fox-evidence/action-clearances.json) cover all 129 samples of `action_723_highstep`. The projected overlap between boot turnup and gathered trouser never falls below 32.053 mm on the left or 31.995 mm on the right, and reaches 81.710 mm and 81.651 mm respectively. Weather does not change those values because neither cuffs nor trousers are owned by the live layer.

The nearest sampled brush-to-boot gaps are 142.257 mm left and 159.406 mm right. Brush-to-coat reaches 0.786 mm in the candidate; hat-band-to-hat remains 1.399 mm. These are nearest-vertex distances, not signed or continuous collision distances. The independent all-pose triangle audit is the crossing test.

[Matched views](weather-723-fox-evidence/matched.jpg) show the authored pose on the left and gust response on the right at [high-step frame 42](weather-723-fox-evidence/pose.json). The quarter, rear-quarter, side and hat views retain the atlas silhouette: large soft hat, red band, overlapping olive coat, rear flower motifs, gathered trousers, raised shafts and deep cuffs. Blender uses approximate source colors and no weather shader. The close model is cleaner and less weathered than the painted atlas, the embroidered marks are simplified, and the final safe ear and ribbon displacement is difficult to see at this scale.

## Lifecycle and limits

[Godot lifecycle testing](weather-723-fox-evidence/lifecycle.json) passed 24,978 checks with no failures. It rejected stale source hashes, duplicate begin/end calls, 23 of 23 deliberately collapsed weighted probes, and 44 of 1,728 exaggerated guard candidates. Wetness reduced summed joint offsets from 2.511° to 1.487°. Freeze relative drift remained below 0.040° and thaw produced a 0.449° change.

This is an isolated response trial, not production live acceptance. It does not establish continuous collision, simulated cloth, strand-level fur, wet/frost shading, distance meshes, device-render performance or client integration. Point and BVH checks sample at 60 Hz; a collision between frames remains possible. The final ear/garment response is deliberately small because the approved mesh has narrow authored clearances. No global register, approved rig, material binding or game-client file is changed.

## Reproduction

Run in `design/veyr-wardrobe-3d` with Godot 4.8, Blender 5.3.1, Python with NumPy and SciPy, and ImageMagick.

```bash
set -euo pipefail
L="$PWD/response/live"
D="$(mktemp -d)"
godot --headless --script "$L/test_weather_fit_723_fox.gd" -- "$PWD/rigged/723.glb"
for trace in gust reverse still
do
  godot --headless --script "$L/weather_stress_723_fox.gd" -- "$PWD/rigged" "$D/$trace" "$trace" 723
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_723_fox.py" -- "$D/$trace/723.json" "$D/$trace.json"
done
python3 "$L/measure_highstep_723.py" "$D/gust/723.json" "$D/action-clearances.json"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/visual_weather_723_fox.py" -- "$D/gust/723.json" "$D/visual"
montage "$D"/visual/{quarter,rear-quarter,side,hat}-{Authored,Live}.jpg -tile 2x4 -geometry +4+4 "$D/matched.jpg"
```
