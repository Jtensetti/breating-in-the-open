# 641 · The Channel Pilot — sash end and tail weather response

[Concept and motion brief](../../../veyr-wardrobe/plates/641.md) ·
[Approved close rig](../../rigged/641.glb). The blue wrap and asymmetric signal mantle preserve the left wing’s pointing action. The green sash ends move below their fixed knot.
The distal end bone under sash uses a 0.65-degree linen proxy; each
tail joint uses the feather profile with one degree. Own only these four
independently weighted bones.

37 exact skin-weighted point-pair guards fitted to the actual imported
rig at the authored poses. Actual Godot 4.8 capture at 60 Hz includes all
five clips and a six-stage crossfade, 809 paired poses per sign.
Independent Blender 5.3.1 BVH audit compares 142
named mesh pairs per pose across [gust](weather-641-evidence/gust.json),
[reverse](weather-641-evidence/reverse.json) and
[still](weather-641-evidence/still.json): 344,634
sampled pair/pose comparisons, zero newly intersecting named pairs and zero
unsafe baselines. Existing named attachment contacts and changed triangle
counts within those pairs remain, not a penetration-depth or continuous
clearance proof.

Gust peak deflection: 1.40 mm sash,
8.00, 8.48, 7.94 mm
tail fans. Still maximum 0.00027 mm.
[Lifecycle and negative controls](weather-641-evidence/lifecycle.log):
26,901 checks, zero failures, 23 collapsed
weighted-point controls rejected; 236 of
2160 angular stress cases rejected. Dry summed
offset 2.445° reduces to 2.014°
when wet; frozen relative drift 0.000°;
thaw change 1.211°.
Pose reset, unrelated bones, hitch rejection and stale-source hash checked.

[Matched visual](weather-641-evidence/matched.jpg) at actual active-action
sample 41 (Blender proxy of measured Godot CPU-skinned geometry, not a GPU
weather shader). The pale brow, angular wing vanes, opaque triangle-like mantle and straight garment seams remain less natural than drawn. The mantle edge, crest, full wing spread/crest silhouette, and tail-opening depth during the stoop still require independent review.

Reproduce using [Godot controller](weather_fit_641.gd),
[probes](weather_probes_641.json), [capture](weather_stress_641.gd),
[fitter](fit_weather_probes_641.py), [BVH audit](audit_weather_641.py),
[lifecycle](test_weather_fit_641.gd) and [visual proxy](visual_weather_641.py).
Same isolated command sequence as [612](weather-612-fit.md), replacing the ID.
No change to the approved rig, full live approval, rendered hardware benchmark,
weather material shader or client integration.

[Specific atlas action](weather-641-evidence/atlas-action.json): 129 paired action samples, 12 selected crown/left-wing and split-wrap/tail combinations; all zero sampled BVH intersections. The left hand moves 508.50 mm relative to the chest. Sampled vertex separations are recorded, not exact continuous triangle distances. Source pose and live identical on unowned wing/crest; still needs image-plane silhouette and opening-depth assessment.
