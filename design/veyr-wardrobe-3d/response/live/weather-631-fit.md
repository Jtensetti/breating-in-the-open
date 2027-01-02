# 631 · The Pear Picker — hip ties and tail response

[Concept and motion brief](../../../veyr-wardrobe/plates/631.md) ·
[Approved close rig](../../rigged/631.glb). The gathered pear pocket is
buttoned into the apron so the wings can spread without taking the entire
garment upwards. Its two short hip ties and the three independently skinned
tail fans are fitted to preserve that authored opening. Both ties use a
linen proxy with a 0.65-degree budget; tail fans use feather response and
a one-degree budget. These are isolated additive channels, not a second
driver for the wings or the pocket itself.

65 exact-hash, skin-weighted point guards are derived from the unguarded
authored trace. Initial gust introduced six tie/pocket poses, two tie/apron
arch poses and three tail/waist poses. Reverse introduced one tie/pocket
and eight tail/waist poses. The observed skin-weighted contact triangles
and neighbouring triangles were added to four local patches. Keep the
[failed gust](weather-631-evidence/gust-initial.json),
[failed reverse](weather-631-evidence/reverse-initial.json) and
[point-only probes](weather-631-evidence/point-only-probes.json) as controls.

Final actual Godot 4.8 traces: 809 paired poses per scenario at 60 Hz
(including the pear pocket opening, the other four authored clips and
crossfades). Independent Blender 5.3.1 BVH audit compares 195 named mesh
pairs per pose, 473,265 combined pair/pose comparisons across
[gust](weather-631-evidence/gust.json),
[reverse](weather-631-evidence/reverse.json) and
[still](weather-631-evidence/still.json). No newly intersecting named
pairs and no unsafe baseline; 67 gust and 50 reverse guard backoffs.
Existing contacts in eight named pairs remain; changed triangle-pair
counts inside existing intersections are not a clean-contact proof.
Gust peak deflection: 3.03 / 3.57 mm at ties and 8.08 / 8.83 / 8.06 mm
at the tail fans. Still motion is below 0.001 mm.

[Lifecycle/negative-control test](weather-631-evidence/lifecycle.log):
25,942 checks, zero failures, 962 forced point rejects, 42 collapsed
probe rejects, exact base pose reset and frozen relative drift 0 degrees.
Dry summed chain deflection 2.945 degrees; wet 2.341 degrees.
Thaw changes the relative state again (1.210 degrees maximum).
Four fitted local patches also exercise actual triangle guards.
[Matched visual](weather-631-evidence/matched.jpg) reconstructs the
actual CPU-skinned geometry at the same active pear-pocket action sample
40 (not the initial stance). The pocket opens and the bounding motion is
subtle; original beak/eye geometry, crest, clipping within the folded
cloth, full apron cloth simulation and wind response on the wings still
need work. No GPU weather shader is tested.

Reproduce with [Godot controller](weather_fit_631.gd),
[probes](weather_probes_631.json), [capture](weather_stress_631.gd),
[point fitter](fit_weather_probes_631.py), [patch fitter](patch_weather_probes_631.py),
[BVH audit](audit_weather_631.py), [lifecycle](test_weather_fit_631.gd),
and [visual proxy](visual_weather_631.py). Use the same command sequence
as [612](weather-612-fit.md), substituting 631; fit the initial point
probes then replay gust and reverse, fit patches from both failing
reports, merge identical named pairs by triangle index, and repeat all
three final modes. The published probes are the merged final set.
The approved close rig remains unchanged; no full live or hardware approval.
