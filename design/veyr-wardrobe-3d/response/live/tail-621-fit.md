# 621 · The Herd Scout — active saddle tail

[Atlas and motion check](../../../veyr-wardrobe/plates/621.md) ·
[Approved close rig](../../rigged/621.glb) · [Approved distance pair](../../lod/621.md).

The embroidered split coat must leave room for the scout's barred tail during
the authored saddle fan action. Add three independently anchored feather fan
chains to the existing additive live layer; preserve the primary pose, all
unowned bones, and approved GLB. The controller installs only for the close
SHA-256 `c5c6db0ead337c138c9c0c2edbb906e021df23a11cd28d50484ef708751e38a9`.
Each chain is limited to 1.5 degrees. All three use a provisional feather
response profile (not measured physical properties). The [15 weighted point
pairs](tail_probes_621.json) are fitted from original mesh vertices: minimum
distance across the original 809 sampled poses, reduced to 75% for the guard.
The source tail has intentional overlapping adjacent feathers; those contacts
are not removed. Only the guard's distance probes are active for this fitting,
not the optional local triangle patch infrastructure.

## Actual deformation measurements

Godot 4.8 imported the exact approved mesh and captured 809 paired authored and
additive poses (60 Hz, five clips including saddle fan and a 360-sample
crossfade). Independent Blender 5.3.1 BVHs evaluated 54 named pairs per pose:
three fan pairs and each fan against 17 actual coat, trousers, scout button,
wing covert and wing fan sections. Across three final runs: **131,058 named
pair/pose comparisons**.

| Trace | Left / centre / right peak travel | New intersecting named pair/poses |
|---|---:|---:|
| [Gust + wet/frost/thaw](tail-621-evidence/gust.json) | 13.241 / 14.177 / 13.208 mm | 0 |
| [Reverse + wet/frost/thaw](tail-621-evidence/reverse.json) | 13.248 / 14.191 / 13.310 mm | 0 |
| [Still](tail-621-evidence/still.json) | each below 0.001 mm | 0 |
| [Unguarded control](tail-621-evidence/control.json) | 13.241 / 14.177 / 13.208 mm | 0 |

No new named pair started intersecting; the two adjacent feather overlaps
remain in every authored and driven sample, with different triangle locations
in some wind samples. No unsafe point-probe baselines. The normal wind test
did not need a guard backoff, and the unguarded control also passed these
named contacts. The guard cannot be credited with preventing an observed
collision in this trace.

[Lifecycle test](tail-621-evidence/lifecycle.log): 24,980 checks, zero failures.
Stale source and invalid/hitch calls reject, reset preserves all 50 local
rotations, unowned joints unchanged, all three wet responses attenuate from
0.968–0.972 degrees dry to 0.848–0.852 degrees wet, freeze drift below 0.040
degrees, thaw permits 1.819 degrees relative change. A deliberately forced,
extreme pose rejected 1/54 cases, not a representative motion error.

[Rendered matched diagnostic](tail-621-evidence/matched.jpg) shows the actual
captured named contact meshes, not a whole character render or weather shader.
[Exact pose](tail-621-evidence/pose.json). The green coat and three individually
colored tail fans are identifiable. This is a conservative movement probe,
not a new cloth solver, full external saddle collision test, self-collision
within one section, continuous intersection test, or rendered hardware
benchmark. The separate bird surface candidate is not the installed GLB.

## Reproduce

From the wardrobe directory:

```sh
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/tail_stress_621.gd" -- "$PWD/rigged" "$D/control" unguarded 621
OPENBLAS_NUM_THREADS=1 python "$L/fit_tail_probes_621.py" "$D/control/621.json" "$D/probes.json"
cmp "$D/probes.json" "$L/tail_probes_621.json"
for mode in gust reverse still; do
  godot --headless --path "$PWD" --script "$L/tail_stress_621.gd" -- "$PWD/rigged" "$D/$mode" "$mode" 621
  blender -b -t 2 --python-exit-code 1 -P "$L/audit_tail_621.py" -- "$D/$mode/621.json" "$D/$mode.json"
done
blender -b -t 2 --python-exit-code 1 -P "$L/audit_tail_621.py" -- "$D/control/621.json" "$D/control.json"
godot --headless --path "$PWD" --script "$L/test_tail_fit_621.gd" -- "$PWD/rigged/621.glb"
blender -b --python-exit-code 1 -P "$L/visual_tail_621.py" -- "$D/gust/621.json" "$D/rendered"
```
