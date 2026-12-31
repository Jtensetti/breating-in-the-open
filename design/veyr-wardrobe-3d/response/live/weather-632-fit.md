# 632 · The Bell Founder — sash end and tail response

[Concept and motion brief](../../../veyr-wardrobe/plates/632.md) ·
[Approved close rig](../../rigged/632.glb). During the mould-bending action
the dark leather apron and its side laces need to remain stable. The
striped sash is anchored at the hips: drive only its independently
skinned distal ends bone under the ribbon parent (linen proxy, 0.65
degrees). The three tail fan bones are each fitted to one degree with
the feather profile. Do not drive the apron or proximal sash a second
time; the authored bend and wing folding remain intact.

18 fitted, skin-weighted point-pair guards from exact geometry.
Actual Godot 4.8 produces 809 paired poses at 60 Hz per scenario
including the assigned bend, all four other clips and crossfades.
Independent Blender 5.3.1 BVH audit compares 166 named mesh pairs at
each pose across [gust](weather-632-evidence/gust.json),
[reverse](weather-632-evidence/reverse.json) and
[still](weather-632-evidence/still.json): 402,882 pair/pose comparisons,
zero newly intersecting named pairs and zero unsafe baselines. No
normal guard backoffs required. Existing contacts among tail fan
attachments and bound waist remain; changed triangle-pair counts inside
existing intersections are not a clean-contact proof.
Gust peak deflection: 2.87 mm in the sash mesh and 7.52 / 8.13 / 7.51 mm
in tail feathers. Still motion is below 0.001 mm.

[Lifecycle/negative-control test](weather-632-evidence/lifecycle.log):
25,461 checks, zero failures, 14 collapsed probe rejects, no forced
ordinary point rejections in the tested stress grid. The exact authored
local pose resets; dry summed deflection 2.442 degrees reduces to 2.015
when wet. Frozen relative drift is zero, thaw maximum change 1.211
degrees. [Matched visual](weather-632-evidence/matched.jpg) from the
actual CPU-skinned geometry shows the same mid-bend action sample 41.
The white throat feather blocks, simplified eye and cheek detail and
flat apron edge remain visibly unlike the atlas; the current response
does not reconstruct them. No physical mould, molten metal, apron
cloth solver, wing response or rendered weather shader is included.

Reproduce with [Godot controller](weather_fit_632.gd),
[probes](weather_probes_632.json), [capture](weather_stress_632.gd),
[fitter](fit_weather_probes_632.py), [BVH audit](audit_weather_632.py),
[lifecycle](test_weather_fit_632.gd) and [visual proxy](visual_weather_632.py).
Use the same command sequence as [612](weather-612-fit.md), substituting
632; the 18-point fit requires no extra patches for the tested conditions.
The approved close rig remains unchanged; no full live or hardware approval.
