# 743 · The Wet Gangway

The [Merefolk fox child](../../../veyr-wardrobe/plates/743.md) takes two short
balancing steps with both arms lifted. The exact close rig is fixed by the
[source proof](weather-743-fox-evidence/source-proof.json). This isolated fit
adds bounded response to the brush, the two ears on separate chains, tunic
panels, sash wraps and the storm coat's split rear skirts. The peaked hood
remains entirely on the authored head/chest weights, so the additive layer
cannot drag its centre seam away from the space between the ears.

## Balance, ears and rear vent

The [action measurement](weather-743-fox-evidence/action-measurements.json)
covers all 129 samples of `action_743_balance`. The left short step is more
than 20 mm above the opposite foot for frames 13–51 and peaks at frame 32;
the right does so for frames 77–115 and peaks at frame 96. Both peak foot
heights are 147.038 mm. Hand span remains 484.261–775.966 mm, and the lower
hand stays at least 61.455 mm above the hips.

The left and right ear centroids respond independently, peaking at 0.334 and
0.337 mm and exceeding 0.1 mm on 117 and 118 frames respectively. The hood has
exactly zero additive vertex displacement. The rear vent centroids remain
231.828–232.598 mm apart; the brush centroid remains between them in all 258
authored/live samples with at least 96.226 mm lateral margin. These are
discrete 60 Hz origin/centroid measurements, not a continuous surface-distance
or gangway-contact proof.

The [matched views](weather-743-fox-evidence/matched.jpg) show the same action
pose and framing before and after the live layer. Review against the exact
atlas confirms the olive ear-cut hood and centre seam, blue leaf-edged
capelet, saffron wraps, pale layered tunic, gathered dark trousers, short
storm boots and broad split around the white-tipped brush. The result retains
the plate's child proportions and covered, prop-free outfit. It is not a
physical child-safety certification. The close model is more faceted than the
painted concept, with smoother cloth, simpler embroidery, shorter boot shafts
and more geometric fur tufts.

## Weather and sampled contact

The five imported clips plus a six-second mixed crossfade were sampled at
60 Hz. Gust and reverse include signed horizontal and vertical flow, actor
velocity, dry and wet phases, freezing and thaw. Blender 5.3.1 independently
reskins the actual Godot captures and audits every moving named section
against every other named section using triangle BVHs.

| Trace | Poses | Named pair-poses | New contacts | Peak brush | Peak left/right ear | Peak wraps | Backoffs |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-743-fox-evidence/gust.json) | 809 | 84,945 | 0 | 8.875 mm | 1.299 / 1.306 mm | 4.074 mm | 131 |
| [Reverse](weather-743-fox-evidence/reverse.json) | 809 | 84,945 | 0 | 9.303 mm | 1.306 / 1.307 mm | 4.034 mm | 111 |
| [Still](weather-743-fox-evidence/still.json) | 809 | 84,945 | 0 | <0.001 mm | <0.001 / <0.001 mm | <0.001 mm | 0 |

All six monitored moving sections exceed 0.1 mm in both weather traces. There
are no unsafe sampled baselines. The first point-only gust was rejected: it
introduced 71 pair-poses across tunic/wraps (29), wraps/gathered seat (35),
wraps/left trouser (2) and wraps/right trouser (5). Its
[full report](weather-743-fox-evidence/rejected-point-only-gust.json) is
retained. The accepted fit adds four narrowly fitted local guards over the
one-ring triangle neighbourhoods of those exact failures; they are not generic
collision hulls.

[Lifecycle testing](weather-743-fox-evidence/lifecycle.json) passes 15,378
checks with zero failures. All 52 collapsed weighted-probe controls are
rejected, as are 158 of 1,728 forced angular extremes and 163 local-patch
candidates. Wetness reduces settled offset from 4.912° to 3.032°, freeze drift
is 0.000°, and thaw permits 1.279° of reversed change.

The audit compares candidate contact against each exact authored pose. It does
not claim zero interpenetration: several fitted garment, ear/hood and
brush/vent pairs already contact in the source on every sampled pose, and the
triangle identities can change under response. The accepted result is that no
previously clear named pair becomes contacting in the sampled traces.

## Scope and reproduction

This is an isolated Godot 4.8 CPU-skinning and Blender 5.3.1 trial. It samples
discrete poses rather than continuous collision and does not establish cloth
or fur strands, GPU shading, hardware performance, distance-mesh behaviour,
crowd interaction, a physical gangway, footwear traction or client
integration. The approved GLB, distance exports, portraits and material
bindings are byte-identical; no global register or production-status change
is asserted.

Reproduce with `weather_stress_743_fox.gd`,
`fit_weather_probes_743_fox.py`, `patch_weather_probes_743_fox.py`,
`audit_weather_743_fox.py`, `test_weather_fit_743_fox.gd`,
`measure_balance_743.py` and `visual_weather_743_fox.py`. This evidence is
reviewable per-ID progress, not a live release record or final acceptance.
