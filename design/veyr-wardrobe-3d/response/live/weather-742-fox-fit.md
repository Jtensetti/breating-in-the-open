# 742 · Cutting Reeds at the Waterline

The [Merefolk reed cutter](../../../veyr-wardrobe/plates/742.md) bends deeply
while the white coat opens around a lifting brush. The exact close rig is fixed
by the [source proof](weather-742-fox-evidence/source-proof.json). This isolated
fit adds bounded response to the brush, both ears, the right lower tunic panel
and the right rain shingle. The left lower panel and both knotted silk ends stay
on authored weights: attempts to drive them introduced real sampled contacts,
so the accepted trial deliberately chooses less motion instead of hiding the
failure.

## Bend, layers and brush

The [action measurement](weather-742-fox-evidence/action-measurements.json)
covers all 129 samples of `action_742_reap`. The deepest bend is frame 64, at
36.644° head-to-hips axis tilt versus 1.313° at the start. The distal brush
lifts 18.293 mm on average and remains at least 146.003 mm from either lower
tunic panel and 230.635 mm from either rain shingle in the sampled action.

The left shingle's mean radial position remains 10.288 mm outside its lower
panel at the deepest bend. The same radial proxy is negative on the right, so
it is not accepted as proof of right-side layer ordering; direct sampled vertex
clearance remains 18.253 mm there and 23.565 mm on the left. The model contains
no water plane, reeds or cutting tool, so literal waterline and tool contact
cannot be tested.

The [matched views](weather-742-fox-evidence/matched.jpg) show the same deepest
bend with shared framing before and after the live layer. Review against the
atlas confirms the fox anatomy, white layered work coat, ochre shoulder flap,
blue bias wrap, dark tall boots and rear opening around the white-tipped brush.
The close model remains more faceted than the painting, with broader cloth
planes, simpler embroidery and less material grain.

## Weather and sampled contact

Five imported clips plus a six-second mixed crossfade were sampled at 60 Hz.
Gust and reverse include signed horizontal and vertical flow, actor velocity,
dry and wet phases, freezing and thaw. Blender 5.3.1 independently reskins the
Godot captures and audits each moving named section against all other named
sections with triangle BVHs.

| Trace | Poses | Named pair-poses | New contacts | Peak brush | Peak ears | Peak right panel | Peak right shingle |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-742-fox-evidence/gust.json) | 809 | 80,900 | 0 | 14.198 mm | 1.369 / 1.380 mm | 2.564 mm | 2.090 mm |
| [Reverse](weather-742-fox-evidence/reverse.json) | 809 | 80,900 | 0 | 14.997 mm | 1.374 / 1.380 mm | 2.536 mm | 2.089 mm |
| [Still](weather-742-fox-evidence/still.json) | 809 | 80,900 | 0 | <0.001 mm | <0.001 / <0.001 mm | <0.001 mm | <0.001 mm |

All five monitored sections exceed 0.1 mm in both weather traces. There are no
unsafe sampled baselines and no accepted trace uses a local triangle patch.
The original [point-only gust](weather-742-fox-evidence/rejected-point-only-gust.json)
introduced 15 pair-poses, including knot/tunic, knot/trousers, knot/boot and
right-panel/sash contacts. Reduced amplitudes still introduced six contacts in
the [conservative attempt](weather-742-fox-evidence/rejected-conservative-gust.json).
Freezing only the knot ends left seven knot/left-panel contacts in the
[bilateral attempt](weather-742-fox-evidence/rejected-bilateral-gust.json).
The final scope therefore freezes both components of that pair and retains
motion only where the complete audit remains clean.

[Lifecycle testing](weather-742-fox-evidence/lifecycle.json) passes 17,298
checks with zero failures. All 24 collapsed weighted-probe controls are
rejected, as are 73 of 1,512 forced angular extremes. Wetness reduces settled
offset from 3.799° to 2.422°, freeze drift is 0.069°, and thaw permits 0.572°
of reversed change.

## Scope and reproduction

This is an isolated Godot 4.8 CPU-skinning and Blender 5.3.1 trial. It samples
discrete poses rather than continuous collision and does not establish cloth
or fur strands, GPU shading, hardware performance, distance-mesh behaviour,
crowd interaction, water contact or client integration. The accepted GLB,
distance exports, portraits and material bindings are byte-identical; no
global register or production-status change is asserted.

Reproduce with `weather_stress_742_fox.gd`,
`fit_weather_probes_742_fox.py`, `audit_weather_742_fox.py`,
`test_weather_fit_742_fox.gd`, `measure_reap_742_action.py` and
`visual_weather_742_fox.py`. The retained `patch_weather_probes_742_fox.py`
rebuilds the rejected exploratory guards; the accepted probe file has no local
patches. This evidence is reviewable per-ID progress, not a live release record
or final acceptance.
