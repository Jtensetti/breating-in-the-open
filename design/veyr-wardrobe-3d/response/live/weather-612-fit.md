# 612 · The Shaft Guard — active fleece and feather fan

[Atlas and folded-wing buckle motion check](../../../veyr-wardrobe/plates/612.md) · [Approved close rig](../../rigged/612.glb).

The ochre vest has two cream fleece lining edges that must stay inside the wing openings around the side buckles, and a separate barred fan below the Y-harness. Add independently anchored left/right fleece (each 0.65°) and three feather sections (each 1°) to the additive live layer. Install only on close hash `41af2df4016ccd96db6b01fb33a2ddaa80c11426a28231626799583c75132051`. Preserve the source pose and unowned bones. Wool is softer and more heavily damped under simulated wetness than the feathers; profiles remain provisional, not measured physical coefficients.

The [51 weighted point pairs](weather_probes_612.json) come from actual imported vertices' minimum authored separation across the trace, scaled to 75%. No local triangle patches are activated. The original lining attachment to the chest, harness and wing coverts, and adjacent feather overlaps remain intentional.

## Measured deformation

Godot 4.8 captured actual skeletal transforms at 60 Hz across all five clips, including the folded-wing buckle release, and a 360-sample crossfade (809 paired poses). Independent Blender 5.3.1 BVHs tested 210 named pairs per pose; **509,670 named pair/pose comparisons** across gust, reverse and still.

| Trace | Peak left/right fleece / left/centre/right fan travel (mm) | New intersecting named pair/poses |
|---|---:|---:|
| [Gust + wet/frost/thaw](weather-612-evidence/gust.json) | 2.089 / 2.083 / 6.341 / 6.921 / 6.293 | 0 |
| [Reverse + wet/frost/thaw](weather-612-evidence/reverse.json) | 2.095 / 2.089 / 6.345 / 6.921 / 6.342 | 0 |
| [Still](weather-612-evidence/still.json) | each below 0.001 | 0 |
| [Unguarded control](weather-612-evidence/control.json) | see report | 0 |

Gust/reverse triggered 12/5 point backoffs; no unsafe baseline. All 6,472 originally intersecting named attachment/adjacency pair poses remain, sometimes with changed triangle locations. The unguarded trace also has no new named intersection, so the guard cannot be credited with preventing an observed collision in this specific test.

[Lifecycle](weather-612-evidence/lifecycle.log): 25,942 checks, zero failures. Dry chain rotations .466/.468/.643/.645/.645° attenuate in wetness to .256/.262/.564/.564/.568°, freeze drift .040° or less, thaw permits 1.212° relative change. 544/2,700 forced rotations rejected and all 21 artificial vertex-pair collapses rejected. These last cases deliberately translate a bone beyond the rotational layer to check the distance predicate, not physical collision simulation.

[Matched whole-character render](weather-612-evidence/matched.jpg) from the actual captured CPU-skinned Godot mesh; [exact pose](weather-612-evidence/pose.json). The fleece still fits around the wing opening and the tail reads as the same fan from three angles. Vertex colours approximate the source shading, without weather shader. The release mechanism's actual finger/metal contact, continuous collision, self-intersection within sections, complete fabric motion, final look and GPU performance are unapproved. No approved model or portrait was replaced.

## Reproduce

From the wardrobe directory:

```sh
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/weather_stress_612.gd" -- "$PWD/rigged" "$D/control" unguarded 612
OPENBLAS_NUM_THREADS=1 python "$L/fit_weather_probes_612.py" "$D/control/612.json" "$D/points.json"
cmp "$D/points.json" "$L/weather_probes_612.json"
for mode in control gust reverse still; do
  if [ "$mode" != control ]; then
    godot --headless --path "$PWD" --script "$L/weather_stress_612.gd" -- "$PWD/rigged" "$D/$mode" "$mode" 612
  fi
  blender -b -t 2 --python-exit-code 1 -P "$L/audit_weather_612.py" -- "$D/$mode/612.json" "$D/$mode.json"
done
godot --headless --path "$PWD" --script "$L/test_weather_fit_612.gd" -- "$PWD/rigged/612.glb"
blender -b --python-exit-code 1 -P "$L/visual_weather_612.py" -- "$D/gust/612.json" "$D/rendered"
```
