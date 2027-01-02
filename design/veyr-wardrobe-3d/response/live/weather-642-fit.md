# 642 · The Bell Singer — sash end and tail weather response

[Concept and motion brief](../../../veyr-wardrobe/plates/642.md) ·
[Approved close rig](../../rigged/642.glb). The blue sash is held at the hips; add response to its ends and three tail fans without touching the throat, jaw, lapels, long panel or authored singing animation.
The distal end bone under ribbon uses a 0.65-degree linen proxy; each
tail joint uses the feather profile with one degree. Own only these four
independently weighted bones.

20 exact skin-weighted point-pair guards fitted to the actual imported
rig at the authored poses. Actual Godot 4.8 capture at 60 Hz includes all
five clips and a six-stage crossfade, 809 paired poses per sign.
Independent Blender 5.3.1 BVH audit compares 142
named mesh pairs per pose across [gust](weather-642-evidence/gust.json),
[reverse](weather-642-evidence/reverse.json) and
[still](weather-642-evidence/still.json): 344,634
sampled pair/pose comparisons, zero newly intersecting named pairs and zero
unsafe baselines. Existing named attachment contacts and changed triangle
counts within those pairs remain, not a penetration-depth or continuous
clearance proof.

Gust peak deflection: 3.44 mm sash,
9.93, 10.50, 9.88 mm
tail fans. Still maximum 0.00032 mm.
[Lifecycle and negative controls](weather-642-evidence/lifecycle.log):
29,781 checks, zero failures, 14 collapsed
weighted-point controls rejected; 26 of
2160 angular stress cases rejected. Dry summed
offset 2.444° reduces to 2.021°
when wet; frozen relative drift 0.000°;
thaw change 1.211°.
Pose reset, unrelated bones, hitch rejection and stale-source hash checked.

[Matched visual](weather-642-evidence/matched.jpg) at actual active-action
sample 41 (Blender proxy of measured Godot CPU-skinned geometry, not a GPU
weather shader). The tall crest and white cheek blocks are simplified, robe folds are planar, and the throat/neck needs plumage. This trial does not test the throat expansion or panel clearance itself; see the independent vine trial if available.

Reproduce using [Godot controller](weather_fit_642.gd),
[probes](weather_probes_642.json), [capture](weather_stress_642.gd),
[fitter](fit_weather_probes_642.py), [BVH audit](audit_weather_642.py),
[lifecycle](test_weather_fit_642.gd) and [visual proxy](visual_weather_642.py).
Same isolated command sequence as [612](weather-612-fit.md), replacing the ID.
No change to the approved rig, full live approval, rendered hardware benchmark,
weather material shader or client integration.
