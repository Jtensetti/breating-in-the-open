# 722 · The Winter Herdsman

The [Stormkin herdsman](../../../veyr-wardrobe/plates/722.md) lifts his white-tipped brush as he mounts. The back vent in his long teal coat opens around the tail. Two scarlet feather-grass motifs mark the moving edges of the riding skirts. The [source checks](weather-722-fox-evidence/source-proof.json) bind this isolated test to the approved close export, the original plate and the existing Godot material library.

The [controller](weather_fit_722_fox.gd) applies eight additive chains across 18 joints. The chosen limits are 3° across the brush, 1° per ear, 1.25° per linen panel with hem, 1° per vent and 2.1° on the silk sash ends. Embroidery follows the original panel weights. The fleece collar, wrapped waist and belt retain their authored poses.

## Mounting in wind

[Measurements](weather-722-fox-evidence/action-clearances.json) cover 129 samples of the complete mounting action per trace. The lowest brush vertex rises 36.27 mm from the start to the midpoint in the authored clip. With weather enabled the rise ranges from 31.97 to 39.09 mm. The brush root and leg joint origins follow their authored trajectories to within 0.001 mm.

| Trace | Brush rise | Minimum brush to skirt | Minimum root to skirt | Minimum skirt to trousers |
|---|---:|---:|---:|---:|
| Gust | 31.97 mm | 6.405 mm | 6.515 mm | 24.648 mm |
| Reverse | 39.09 mm | 6.183 mm | 6.625 mm | 24.602 mm |
| Still | 36.27 mm | 6.332 mm | 6.571 mm | 24.729 mm |

Gaps are sampled vertex-to-triangle distances across both sides. The root subset contains 81 vertices with at least 80% weight on the first brush bone. The independent triangle audit found no brush-to-skirt or skirt-to-trouser crossings. [Matched views](weather-722-fox-evidence/matched.jpg) show the authored pose on the left and gust response on the right at [sample 64](weather-722-fox-evidence/pose.json). The bottom row focuses on the rear vent. Blender renders the captured Godot poses with approximate source colors. The close model retains coarse fur tufts and simpler embroidery than the painted plate.

## Clearance guards

The first 79 skin-weighted point guards missed two [right skirt and sleeve contacts](weather-722-fox-evidence/points-gust.json) and six [sash and trouser contacts](weather-722-fox-evidence/points-reverse.json). The [final fit](weather_probes_722_fox.json) adds two local triangle tests. These compare 8 skirt triangles with 18 sleeve triangles and 33 sash triangles with 24 trouser triangles. Each test checks the authored pose first so existing contacts remain possible.

The five original clips and a six-second crossfade were sampled at 60 Hz. The windy traces cover signed wind, vertical flow, actor velocity, dry and wet conditions, freezing and thaw. The reverse trace inverts the flow and increases wind speed by 25%.

| Trace | Poses | Pair comparisons | New pair contacts | Peak brush motion | Peak sash motion | Chain backoffs |
|---|---:|---:|---:|---:|---:|---:|
| [Gust](weather-722-fox-evidence/gust.json) | 809 | 132,676 | 0 | 21.883 mm | 20.399 mm | 50 |
| [Reverse](weather-722-fox-evidence/reverse.json) | 809 | 132,676 | 0 | 23.148 mm | 20.342 mm | 28 |
| [Still](weather-722-fox-evidence/still.json) | 809 | 132,676 | 0 | <0.001 mm | <0.001 mm | 0 |

All eight moving sections responded in both windy traces. The other 17 sections retained identical vertex positions. The local patches rejected 28 candidate steps in gust and 19 in reverse. Nineteen pairs already intersect at some point in the original clips, including attached embroidery and seams. Triangle contacts within those pairs can change. Continuous collisions, a physical saddle, strand-level fur, wet shading, distance meshes, device performance and client integration remain untested.

[Lifecycle testing](weather-722-fox-evidence/lifecycle.json) passed 15,378 checks. Wetness reduced summed joint offsets from 9.305° to 6.254°. Freeze drift reached 0.056° and thaw permitted a 3.482° change. Deliberate probe collapse triggered 43 rejections in 43 trials. Of 1,944 exaggerated angular offsets, 109 triggered rejection.

## Reproduction

Run in the 3D wardrobe directory with Godot 4.8, Blender 5.3.1, Python with NumPy and SciPy, and ImageMagick. The first stage rebuilds the guards from an unguarded capture and the retained point-only failure records. It compares the result with the checked-in fit without editing it.

```bash
set -euo pipefail
L="$PWD/response/live"
E="$L/weather-722-fox-evidence"
D="$(mktemp -d)"
godot --headless --script "$L/weather_stress_722_fox.gd" -- "$PWD/rigged" "$D/control" unguarded 722
python3 "$L/fit_weather_probes_722_fox.py" "$D/control/722.json" "$D/probes.json"
for trace in gust reverse
do
  python3 "$L/patch_weather_probes_722_fox.py" "$D/control/722.json" "$E/points-$trace.json" "$D/probes.json"
done
cmp "$L/weather_probes_722_fox.json" "$D/probes.json"
godot --headless --script "$L/test_weather_fit_722_fox.gd" -- "$PWD/rigged/722.glb"
for trace in gust reverse still
do
  godot --headless --script "$L/weather_stress_722_fox.gd" -- "$PWD/rigged" "$D/$trace" "$trace" 722
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_722_fox.py" -- "$D/$trace/722.json" "$D/$trace.json"
done
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/measure_mount_722.py" -- "$D/action-clearances.json" "$D"/{gust,reverse,still}/722.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/visual_weather_722_fox.py" -- "$D/gust/722.json" "$D/visual"
montage "$D"/visual/{quarter,rear-quarter,side,vent}-{Authored,Live}.jpg -tile 2x4 -geometry 460x460+2+2 -background '#2f3540' -quality 91 "$D/matched.jpg"
```
