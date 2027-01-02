# 642 · Bell Singer — combined silk vine, sash and tail response

[Concept](../../../veyr-wardrobe/plates/642.md) ·
[Approved rig](../../rigged/642.glb). The long reversible blue vine must
read as a vertical line outside the folded wing while the throat expands
and the head turns. Extend the [four-joint sash/tail fit](weather-642-fit.md)
with two three-bone chains, front fall and rear fall, rooted at chest.
Fit each to 0.6° with the existing silk profile. The authored throat,
jaw, wings, gold clasps and lapels remain independent.

32 skin-weighted point-pair guards from actual imported source geometry.
The first reverse-wind test found five newly intersecting vine/right coat
hem pair poses; [failed point-only evidence](weather-642-vine-evidence/point-only-reverse.json).
Add a fitted local 10-by-6 skin-weighted triangle patch covering the
observed intersection and adjacent triangles. The repeat reverse trace
rejects two patch evaluations; all five new pair contacts disappear.
The other authored contacts remain; triangle pair changes inside existing
attachment contacts are not proof of no clipping.

The actual Godot 4.8 capture and independent Blender 5.3.1 BVH audit
include the five clips plus six-stage crossfades, 809 paired poses per
scenario and 175 named mesh pair tests per pose: 424,725 comparisons in
[gust](weather-642-vine-evidence/gust.json),
[reverse](weather-642-vine-evidence/reverse.json),
[still](weather-642-vine-evidence/still.json).
Zero newly intersecting named pairs and zero unsafe baselines. Gust peak
vine movement 9.00 mm; sash 3.44 mm; tail 9.93/10.50/9.88 mm. Still all
below 0.001 mm. [Actual matched central action](weather-642-vine-evidence/matched.jpg)
is a Blender visualization of Godot-skinned mesh at sample 40, not a
weather shader or GPU test.

[Lifecycle](weather-642-vine-evidence/lifecycle.log): 26,907 checks,
zero failures; 14/14 collapsed point-controls rejected; 29/5,400
large angular stresses rejected. Dry sum 3.514° drops to 2.842° wet.
Maximum relative frozen difference 0.069° (below 0.08° tolerance);
thaw maximum change 1.211°. All ten independently owned bones
show wet attenuation; other poses reset and stale hash rejected.

[Atlas action](weather-642-vine-evidence/atlas-action.json) specifically
measures the authored throat/neck, jaw and wing-vine pair contacts from
the same active singing capture; source and live compared at each time.
This does not measure rendered silhouette, acoustic vibration, or a
complete pressure/contact solver. The source still has angular crest,
flat embroidery, short robe folds and simplified throat detail.

Reproduce with [Godot fit](weather_fit_642_vine.gd),
[point and triangle guards](weather_probes_642_vine.json),
[stress capture](weather_stress_642_vine.gd),
[point fitter](fit_weather_probes_642_vine.py),
[patch fitter](patch_weather_probes_642_vine.py),
[BVH audit](audit_weather_642_vine.py),
[lifecycle](test_weather_fit_642_vine.gd), [proxy visual](visual_weather_642_vine.py)
and [specific atlas motion audit](audit_channel_singing_actions.py).
Use the same isolated sequence as 612, first point-only capture, then
the exact same reverse failure report to fit local triangles and rerun
all three scenarios. The combined controller is an alternative, not a
second layer to stack over the narrower sash/tail controller. Approved
rig, portrait, distance cuts, material registry, and game client unchanged.
No full weather, hardware, continuous contact or art approval.

The active action covers 129 paired samples and 15 targeted pairs. Breath joints have coincident pivots (zero separation; that measurement alone cannot establish expansion). Parent-local rotation peaks {'breath.L': 15.947172164916992, 'breath.R': 15.947172164916992} degrees; weighted throat-surface centroid separation 51.723–66.712 mm (change 14.990 mm). Jaw/head relative maximum rotation 10.00°. The mandible and bill retain their authored attachment overlaps on all 129 poses; throat/lapels and all 12 vine/wing pairs have no sampled intersections. These are bone-motion and triangle-contact measurements, not throat-volume or acoustic proof.
