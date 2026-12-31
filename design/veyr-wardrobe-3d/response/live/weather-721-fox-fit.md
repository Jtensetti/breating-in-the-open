# 721 · The Courier Across the Salt Flats

The [Stormkin courier](../../../veyr-wardrobe/plates/721.md) must turn both ears backwards through a pierced straw hat while her head stays forward. The scarf knot sits behind the ears. The ivory coat splits around the brush. The [source checks](weather-721-fox-evidence/source-proof.json) bind this isolated test to the approved close export and its material library.

The [Godot controller](weather_fit_721_fox.gd) applies eight additive chains across 18 joints. It allows up to 3° across the brush, 1° per ear, 1.25° per linen panel with hem, 1° per rear vent and 3.8° for the silk scarf. The embroidered sprays follow their original panel weights. The crown and brim keep their head attachment. These limits are fitting choices. The [78 guards](weather_probes_721_fox.json) use skin-weighted vertex pairs fitted to the actual imported mesh.

## Listening in wind

[Measurements](weather-721-fox-evidence/action-clearances.json) cover all 129 samples of the listening action in each trace. At frames 62–70 both authored ear bases face backwards. With wind, both remain at least 179.94° from rest while the local head angle stays below 0.001°. The smallest sampled ear-to-crown gap over the action is 4.133 mm. The knot and scarf ends stay at least 120.29 mm away over the action and 124.93 mm away during the full rear pose. These gaps measure ear vertices to the nearest triangles. The separate surface audit found zero ear crossings with the crown, brim, band or scarf.

The [matched views](weather-721-fox-evidence/matched.jpg) show the authored pose on the left and the wind response on the right at [frame 69](weather-721-fox-evidence/pose.json). The last row shows both ear openings from above. The Blender render uses actual Godot transforms with approximate source materials. The brush still shows large polygonal tufts and the straw weave lacks the fine detail of the painted concept.

## Paired mesh tests

Each 60 Hz scenario includes the five clips and a six-second crossfade sequence. The two windy traces include vertical flow, actor velocity, dry and wet conditions, freezing and thaw. The reverse trace also increases wind speed by 25%.

| Trace | Poses | Named pair comparisons | Newly intersecting pairs | Peak brush motion | Peak scarf motion | Peak skirt motion |
|---|---:|---:|---:|---:|---:|---:|
| [Gust](weather-721-fox-evidence/gust.json) | 809 | 158,564 | 0 | 19.512 mm | 19.137 mm | 7.217 mm |
| [Reverse](weather-721-fox-evidence/reverse.json) | 809 | 158,564 | 0 | 20.072 mm | 19.086 mm | 7.245 mm |
| [Still](weather-721-fox-evidence/still.json) | 809 | 158,564 | 0 | <0.001 mm | <0.001 mm | <0.001 mm |

The audit compares each of eight moving sections against all other sections once per pair. All 21 unaffected sections keep identical vertex positions. No guard backoff occurred. Ten existing attachment contacts persist, including the brush root against the breeches and the knot against the hat. The specific triangles involved can change within those contacts. The results only cover the sampled poses. Continuous collision, strand-level fur, wet rendering, distance meshes, client integration and rendered hardware performance remain unverified.

[Lifecycle testing](weather-721-fox-evidence/lifecycle.json) passed 15,378 checks. Wetness reduced summed joint offsets from 10.863° to 7.467°. Maximum measured drift during freeze was 0.056°, and thaw permitted a 6.262° change. Deliberate probe collapse triggered 38 rejections in 38 trials. Of 1,944 angular extremes outside the operating budget, 164 triggered rejection.

## Reproduction

Run in the wardrobe 3D directory with Godot 4.8, Blender 5.3.1, Python with NumPy and SciPy, and ImageMagick. Use a fresh directory for captures. The first two commands after setup regenerate probes to a temporary file for comparison with the checked-in fit.

```bash
set -euo pipefail
L="$PWD/response/live"
D="$(mktemp -d)"
godot --headless --script "$L/weather_stress_721_fox.gd" -- "$PWD/rigged" "$D/control" unguarded 721
python3 "$L/fit_weather_probes_721_fox.py" "$D/control/721.json" "$D/probes.json"
cmp "$L/weather_probes_721_fox.json" "$D/probes.json"
godot --headless --script "$L/test_weather_fit_721_fox.gd" -- "$PWD/rigged/721.glb"
for trace in gust reverse still
do
  godot --headless --script "$L/weather_stress_721_fox.gd" -- "$PWD/rigged" "$D/$trace" "$trace" 721
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_721_fox.py" -- "$D/$trace/721.json" "$D/$trace.json"
done
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/measure_listening_721.py" -- "$D/action-clearances.json" "$D"/{gust,reverse,still}/721.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/visual_weather_721_fox.py" -- "$D/gust/721.json" "$D/visual"
montage "$D"/visual/{quarter,rear-quarter,side,hat}-{Authored,Live}.jpg -tile 2x4 -geometry 460x460+2+2 -background '#2f3540' -quality 91 "$D/matched.jpg"
```
