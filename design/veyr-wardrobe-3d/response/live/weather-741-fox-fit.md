# 741 · Pilot of the Narrows

The [Merefolk pilot](../../../veyr-wardrobe/plates/741.md) signals with her left
arm while the pointed bottle-green coat tails divide around the white-tipped
brush. The exact close rig is fixed by the
[source proof](weather-741-fox-evidence/source-proof.json). This isolated fit
adds bounded response to the brush, both ears, woven sash ends, pointed tails,
their rear vents and the crossover fly. The short pilot mantle remains on the
authored chest/mantle weights so the signal does not acquire an artificial
secondary lift.

## Signal and rear opening

The [action measurement](weather-741-fox-evidence/action-measurements.json)
covers all 129 samples of `action_741_signal`. The left hand reaches 630.799 mm
laterally from the chest and remains in the long-signal window for 48 frames.
The hips travel 121.689 mm laterally during the side step. Across the same live
poses, the lower fifths of the pointed tails remain 387.246–543.718 mm apart.
The distal brush stays at least 120.074 mm from the left point and 130.410 mm
from the right point. The pilot mantle has exactly zero additive displacement.
The asset contains no boat or rail mesh, so deck contact, rail clearance and
the literal boat-height camera cannot be verified here.

The [matched views](weather-741-fox-evidence/matched.jpg) show the same captured
signal pose with shared framing. Visual review against the exact atlas confirms
the bottle-green asymmetric coat, copper frogs, brick sash, dark leaf-edged
shoulder cloth, tall deck boots, inverted-V rear opening and white-tipped brush.
The close model remains more faceted in face and fur, has simpler leaf stitch
and cloth grain, and its tail tufts are broader than the painted concept.

## Weather and sampled contact

The five imported clips plus a six-second mixed crossfade were sampled at
60 Hz. Gust and reverse include signed horizontal and vertical flow, actor
velocity, dry and wet phases, freezing and thaw. Blender independently reskins
the actual Godot captures and audits every moving named section against every
other named section.

| Trace | Poses | Named pair-poses | New contacts | Peak brush | Peak sash | Peak pointed tail | Backoffs |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-741-fox-evidence/gust.json) | 809 | 114,069 | 0 | 17.237 mm | 14.746 mm | 5.927 mm | 24 |
| [Reverse](weather-741-fox-evidence/reverse.json) | 809 | 114,069 | 0 | 17.982 mm | 14.681 mm | 5.962 mm | 22 |
| [Still](weather-741-fox-evidence/still.json) | 809 | 114,069 | 0 | <0.001 mm | <0.001 mm | <0.001 mm | 0 |

All six monitored sections move above 0.1 mm in both weather traces. There are
no unsafe sampled baselines. The first point-only gust was rejected because
one left-tail/crossover-fly contact escaped 79 point guards. Its
[report](weather-741-fox-evidence/rejected-point-only-gust.json) is retained.
The final fit adds one local guard over six tail and three fly triangles from
that exact failure; it is not a generic collision hull.

[Lifecycle testing](weather-741-fox-evidence/lifecycle.json) passes 15,858
checks with zero failures. All 37 collapsed weighted-probe controls are
rejected, as are 242 of 1,944 forced angular extremes. Wetness reduces settled
offset from 8.557° to 5.747°, freeze drift is 0.040°, and thaw permits 2.986°
of reversed change.

## Scope and reproduction

This is an isolated Godot 4.8 CPU-skinning and Blender 5.3.1 trial. It samples
discrete poses rather than continuous collision and does not establish cloth
or fur strands, GPU shading, hardware performance, distance-mesh behaviour,
crowd interaction, boat contact or client integration. The approved GLB,
distance exports, portraits and material bindings are byte-identical; no
global register or production-status change is asserted.

Reproduce with `weather_stress_741_fox.gd`, `fit_weather_probes_741_fox.py`,
`patch_weather_probes_741_fox.py`, `audit_weather_741_fox.py`,
`test_weather_fit_741_fox.gd`, `measure_signal_741.py` and
`visual_weather_741_fox.py`. This evidence is reviewable per-ID progress, not
a live release record or final acceptance.
