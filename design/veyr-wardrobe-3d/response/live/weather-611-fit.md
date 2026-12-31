# 611 · The Mountain Rescuer — active rescue line and feather fan

[Atlas and landing-flare motion check](../../../veyr-wardrobe/plates/611.md) · [Approved close rig](../../rigged/611.glb).

The red rescue vest and cream Y-harness hold the rope above the barred tail; the rope must stay attached when the figure spreads her wings to land in snow. Keep the existing authored pose and all unowned joints. Add the rope (0.65°) and three independently anchored feather fan bones (1.2° each) to the additive live layer. Install only on close hash `5afdca6b006969eb7485d5ecfefc908915198ae7b6eb2259be1cd6c01febfcaf`. Use the provisional cordage and feather material response profiles, not measured physical coefficients.

The [47 weighted point pairs](weather_probes_611.json) use actual imported vertices, fitted to 75% of their minimum separation over the authored trace. Initial point-only fits still allowed [one new named intersection during gust](weather-611-evidence/point-gust.json) and [six during reverse gust](weather-611-evidence/point-reverse.json). Retain those failed tests. The final controller adds three local triangle patches (5×6, 6×6, 4×4 triangles, including immediate triangle neighbours) fitted to these contacts. Compare each patch to the authored pose, not an absolute intersection-free state, so existing attachment overlap is not treated as a newly introduced collision. Reject newly intersecting patch pairs or point gaps and reduce the additive pose.

## Measured deformation

Godot 4.8 captured actual skeletal transforms at 60 Hz across all five imported clips, including the landing flare, and a 360-sample crossfade (809 paired poses per trace). Blender 5.3.1 independent BVH tests measured 162 named section pairs in each pose: **393,174 named pair/pose comparisons** across gust, reverse and still. The whole-character match is [rendered from actual CPU-skinned Godot mesh surfaces](weather-611-evidence/matched.jpg), with the [exact pose](weather-611-evidence/pose.json). The rescue rope remains on the harness and the tail silhouette is visually stable.

| Trace | Peak rope / left / centre / right travel (mm) | New intersecting named pair/poses |
|---|---:|---:|
| [Gust + wet/frost/thaw](weather-611-evidence/gust.json) | 0.752 / 7.060 / 7.583 / 7.017 | 0 |
| [Reverse + wet/frost/thaw](weather-611-evidence/reverse.json) | 0.758 / 7.009 / 7.596 / 7.067 | 0 |
| [Still](weather-611-evidence/still.json) | each below 0.001 | 0 |
| [Unguarded control](weather-611-evidence/control.json) | see report | 1 |

Gust/reverse produced 66/63 guard backoffs, including ten patch rejections each, no unsafe baselines. Authored attachment overlaps remain: 6,063 named pair/poses in the original, 6,044 gust / 6,060 reverse in the final trace. This is not a collision-free rig certification. The rope/harness and adjacent feathers intentionally intersect in the source.

[Lifecycle](weather-611-evidence/lifecycle.log): 24,021 checks, zero failures. Dry chain response .296/.774/.777/.778° decreases in wet to .194/.678/.680/.681°, freeze drift zero, thaw permits up to 1.454° change. 725/2,160 extreme rotations rejected, and 30/30 deliberately collapsed vertex-pair negative controls rejected. Unowned joints and reset are checked. Actual patch candidate tests number in the millions per trace; the guard is a conservative prototype, **not render-hardware performance evidence**.

The plotted views use vertex colours and source material approximation, not the live weather shader. Exact talon contact with terrain, continuous collision, self-intersection within sections, active rope use, complete cloth simulation, final look and production hardware remain open. The separate surface candidates are not installed; no accepted rig was replaced.

## Reproduce

From the wardrobe directory:

```sh
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/weather_stress_611.gd" -- "$PWD/rigged" "$D/control" unguarded 611
OPENBLAS_NUM_THREADS=1 python "$L/fit_weather_probes_611.py" "$D/control/611.json" "$D/points.json"
for mode in control gust reverse still; do
  if [ "$mode" != control ]; then
    godot --headless --path "$PWD" --script "$L/weather_stress_611.gd" -- "$PWD/rigged" "$D/$mode" "$mode" 611
  fi
  blender -b -t 2 --python-exit-code 1 -P "$L/audit_weather_611.py" -- "$D/$mode/611.json" "$D/$mode.json"
done
godot --headless --path "$PWD" --script "$L/test_weather_fit_611.gd" -- "$PWD/rigged/611.glb"
blender -b --python-exit-code 1 -P "$L/visual_weather_611.py" -- "$D/gust/611.json" "$D/rendered"
```

To reconstruct the local patches: merge the introduced sample records per named pair from both archived point-only reports, summing introduced counts, into one copy of either report. Run `python "$L/patch_weather_probes_611.py" "$D/control/611.json" merged.json "$D/points.json"` against the fresh point fit. The checked-in JSON is the fitted configuration actually tested; it does not depend on a new stochastic simulation.
