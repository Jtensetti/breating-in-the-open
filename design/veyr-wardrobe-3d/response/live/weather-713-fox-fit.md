# 713 · In the First Snowdrift: fitted fox cub wind response

[Original plate](../../../veyr-wardrobe/plates/713.md) and
[exact source proof](weather-713-fox-evidence/source-proof.json). The cub's
large, triangular ears and warm white-tipped brush move more softly than an
adult climber's outer garments. Retain the yellow cape, buttoned vent, patterned
mittens and tall boots. The approved rig has a seven-joint brush and two
two-joint ears, but no independent cape or mitten weather chains in the close
GLB; this trial does not claim their active cloth movement. They retain the
authored action. Use bounded 2.5° brush and 1.7° ear additions with the tested
fur response and 23 fitted skin-weighted point-pair guards, not independent
hair dynamics.

| Actual 60 Hz scenario | Poses | Named pair-poses | New named pair contact frames | Peak brush movement | Peak ear/tuft movement |
|---|---:|---:|---:|---:|---:|
| [Gust](weather-713-fox-evidence/gust.json) | 809 | 33,169 | 0 | 7.921 mm | 2.425 mm |
| [Reverse](weather-713-fox-evidence/reverse.json) | 809 | 33,169 | 0 | 8.262 mm | 2.438 mm |
| [Still](weather-713-fox-evidence/still.json) | 809 | 33,169 | 0 | 0.000247 mm | 0.000239 mm |

All five clips plus mixed crossfade. Signed wind, vertical flow, actor velocity,
wetness, freezing and thaw. Every moving named section moves above 0.1 mm at
all 809 gust and reverse samples. No unsafe sampled guard baseline. Existing
brush/overalls, brush/cape and ear/head triangle overlaps are retained and can
change pairs; these are not continuous collision-free or full cloth results.

[Lifecycle](weather-713-fox-evidence/lifecycle.json): 17,298 checks, zero failures.
Settled wet/dry local offset 2.876°/4.536°; freeze drift zero and thaw change
1.083°. The initial negative control wrongly expected rigid single-influence
probe vertices ([retained failed log](weather-713-fox-evidence/lifecycle-initial.log)).
The revised test computes the actual net weighted contribution of a displaced
ancestor, achieves coincident probe points, and rejects 19/19 deliberately
collapsed cases. 34/1,188 forced angular extremes rejected. Negative controls
are outside the allowed live budget.

## Kneeling task

[Actual Godot CPU-skinned coverage](weather-713-fox-evidence/action-clearances.json)
measures axial boot/trouser overlap with the actual moving shin/foot axis at
all kneeling samples. Minimum left 65.859 mm and right 65.726 mm, exactly the
same in the paired authored/live poses. Brush to right boot sampled nearest
vertex separation 21.617 mm; brush to vent tab 23.938 mm. The near mitten/knee
pairs retain clearances. Axial overlap and vertex distances do not establish a
watertight boot or signed surface penetration. The [matched render](weather-713-fox-evidence/matched.jpg)
and [actual kneeling pair](weather-713-fox-evidence/kneeling-pair.jpg) use Blender
with the captured Godot poses and approximate original colours. The cape and
fur still have coarse polygonal folds/tufts and differ materially from the
atlas's fine cloth and fur. No Godot GPU shading or performance assertion.

Reproduce with weather_stress_713_fox.gd, fit_weather_probes_713_fox.py,
audit_weather_713_fox.py, test_weather_fit_713_fox.gd, visual_weather_713_fox.py,
and measure_cub_713_coverage.py. Keep the approved source unchanged.
No live release record, client change or final acceptance is asserted.
