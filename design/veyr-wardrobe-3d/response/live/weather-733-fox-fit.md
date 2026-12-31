# 733 · The Harvest Dance

The [Hearthbound fox child](../../../veyr-wardrobe/plates/733.md) must keep the
crossing-step silhouette readable from a child's-eye-height view. The approved
rig and source hashes are fixed by the [source proof](weather-733-fox-evidence/source-proof.json).
This isolated controller adds bounded response to both ear tufts and the blue
striped apron fold. The sash follows the existing apron weights. The white-tipped
brush retains the authored animation; it is deliberately not an additive live
chain in the accepted trial.

## Active motion and contacts

All five clips and a six-second mixed crossfade were sampled at 60 Hz. Gust and
reverse include signed horizontal and vertical flow, actor velocity, dry and wet
states, freezing and thaw. Blender audits the actual Godot CPU-skinned triangles
for every moving named section against every other named section.

| Trace | Poses | Named pair-poses | New named pair contacts | Ear peaks | Apron peak | Sash peak |
|---|---:|---:|---:|---:|---:|---:|
| [Gust](weather-733-fox-evidence/gust.json) | 809 | 76,046 | 0 | 1.764 / 2.258 mm | 4.615 mm | 2.104 mm |
| [Reverse](weather-733-fox-evidence/reverse.json) | 809 | 76,046 | 0 | 1.775 / 2.232 mm | 4.557 mm | 2.106 mm |
| [Still](weather-733-fox-evidence/still.json) | 809 | 76,046 | 0 | <0.001 mm | <0.001 mm | <0.001 mm |

No sampled guard baseline is unsafe. The [Godot lifecycle](weather-733-fox-evidence/lifecycle.json)
passes 18,738 checks with zero failures, rejects all 38 deliberately collapsed
weighted-probe cases, and rejects 38 of 648 forced angular extremes. Wetness
reduces settled offset from 3.545° to 2.272°; freeze drift is 0.056° and thaw
permits 1.084° of reversed change.

An earlier additive brush version was rejected rather than hidden. Even after
reducing its limit from 2.5° to 0.5°, Blender found the same new brush/left-breeches
triangle contact during crossfade sample 289. The [rejected report](weather-733-fox-evidence/rejected-brush-gust.json)
and [log](weather-733-fox-evidence/rejected-brush-gust.log) retain that result.
The accepted controller therefore leaves the brush on its existing authored
animation until topology or clearance is revised.

## Crossing-step reading

The [visibility assay](weather-733-fox-evidence/action-visibility.json) casts rays
from an external front-quarter point at the moving head/eye height against the
actual CPU-skinned apron triangles. Both red shoes retain 100% sampled vertex
visibility in authored and live states across all 129 action frames. This is a
sampled apron-occlusion measure, not a raster, camera-frustum, full-body
self-occlusion or continuous-physics result.

The [matched render](weather-733-fox-evidence/matched.jpg) uses the same captured
pose and shared framing. It was visually checked against the exact four-view
atlas: the red cropped jacket, apple embroidery, blue sash, striped apron,
balloon breeches, white-tipped brush and red shoes read correctly. The close
model remains more faceted in the face and fur, has simpler cloth grain and
embroidery, and lacks the atlas's fine apron creasing. Blender approximates the
source colours; this is not Godot GPU shading or a hardware performance sample.

Reproduce with `weather_stress_733_fox.gd`, `fit_weather_probes_733_fox.py`,
`audit_weather_733_fox.py`, `test_weather_fit_733_fox.gd`,
`visual_weather_733_fox.py` and `measure_child_view_733.py`. The approved GLB,
distance exports, portraits and material hashes are unchanged, so no binding or
portrait rebuild is asserted. This is reviewable per-ID progress, not a live
release record, continuous collision proof, crowd pass or final acceptance.
