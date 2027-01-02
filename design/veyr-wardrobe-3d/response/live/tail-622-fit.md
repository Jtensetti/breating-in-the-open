# 622 · The Winter Migration — active headwind tail

[Atlas and motion check](../../../veyr-wardrobe/plates/622.md) ·
[Approved close rig](../../rigged/622.glb) · [Approved distance pair](../../lod/622.md).

The navy migration coat has a layered chest, grain stalk embroidery, leather wraps and a separate sash and tether. The long tail must remain clear of the coat in the folded headwind action. The exposed fan is slightly more restrained than 621 (1.25° rather than 1.5° per chain) to preserve its narrow headwind profile. Add three independently anchored feather fan
chains to the existing additive live layer; preserve the primary pose, all
unowned bones, and approved GLB. The controller installs only for the close
SHA-256 `625c4e4c6cc384accc9cf92ffda310b17c2140c2b9d0f91959937762c7079da8`.
Each chain is limited to 1.25 degrees. All three use a provisional feather
response profile (not measured physical properties). The [14 weighted point
pairs](tail_probes_622.json) are fitted from original mesh vertices: minimum
distance across the original 809 sampled poses, reduced to 75% for the guard.
The source tail has intentional overlapping adjacent feathers; those contacts
are not removed. Only the guard's distance probes are active for this fitting,
not the optional local triangle patch infrastructure.

## Actual deformation measurements

Godot 4.8 imported the exact approved mesh and captured 809 paired authored and
additive poses (60 Hz, five clips including headwind fold and a 360-sample
crossfade). Independent Blender 5.3.1 BVHs evaluated 63 named pairs per pose:
three fan pairs and each fan against 20 actual coat, trousers, sash, tether, waist, leg wraps, wing covert and wing fan sections. Across three final runs: **152,901 named
pair/pose comparisons**.

| Trace | Left / centre / right peak travel | New intersecting named pair/poses |
|---|---:|---:|
| [Gust + wet/frost/thaw](tail-622-evidence/gust.json) | 10.989 / 11.759 / 10.968 mm | 0 |
| [Reverse + wet/frost/thaw](tail-622-evidence/reverse.json) | 10.994 / 11.786 / 11.026 mm | 0 |
| [Still](tail-622-evidence/still.json) | each below 0.001 mm | 0 |
| [Unguarded control](tail-622-evidence/control.json) | 10.989 / 11.759 / 10.968 mm | 0 |

No new named pair started intersecting; the two adjacent feather overlaps
remain in every authored and driven sample, with different triangle locations
in some wind samples. No unsafe point-probe baselines. The normal wind test
did not need a guard backoff, and the unguarded control also passed these
named contacts. The guard cannot be credited with preventing an observed
collision in this trace.

[Lifecycle test](tail-622-evidence/lifecycle.log): 26,420 checks, zero failures.
Stale source and invalid/hitch calls reject, reset preserves all 53 local
rotations, unowned joints unchanged, all three wet responses attenuate from
0.807–0.811 degrees dry to 0.703–0.710 degrees wet, freeze drift below 0.040
degrees, thaw permits 1.514 degrees relative change. The original coarse
54-angle test and a later sweep of 1,620 single-bone extreme rotation cases
did not produce a probe rejection ([first](tail-622-evidence/lifecycle-initial.log),
[sweep](tail-622-evidence/lifecycle-sweep.log)). Rather than imply that those
poses were unsafe, an additional deterministic negative control translates one
bone so a real bound vertex coincides exactly with its paired vertex: 14/14
collapses rejected, with bone transforms restored. This last artificial test
is outside the permitted rotational layer. It proves that the weighted gap
predicate works, not that there is physical collision avoidance at extreme
rotations.

[Rendered matched diagnostic](tail-622-evidence/matched.jpg) shows the actual
captured named contact meshes, not a whole character render or weather shader.
[Exact pose](tail-622-evidence/pose.json). The green coat and three individually
colored tail fans are identifiable. This is a conservative movement probe,
not a new cloth solver, full external mount collision test, self-collision
within one section, continuous intersection test, or rendered hardware
benchmark. The separate bird surface candidate is not the installed GLB.

## Reproduce

From the wardrobe directory:

```sh
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/tail_stress_622.gd" -- "$PWD/rigged" "$D/control" unguarded 622
OPENBLAS_NUM_THREADS=1 python "$L/fit_tail_probes_622.py" "$D/control/622.json" "$D/probes.json"
cmp "$D/probes.json" "$L/tail_probes_622.json"
for mode in gust reverse still; do
  godot --headless --path "$PWD" --script "$L/tail_stress_622.gd" -- "$PWD/rigged" "$D/$mode" "$mode" 622
  blender -b -t 2 --python-exit-code 1 -P "$L/audit_tail_622.py" -- "$D/$mode/622.json" "$D/$mode.json"
done
blender -b -t 2 --python-exit-code 1 -P "$L/audit_tail_622.py" -- "$D/control/622.json" "$D/control.json"
godot --headless --path "$PWD" --script "$L/test_tail_fit_622.gd" -- "$PWD/rigged/622.glb"
blender -b --python-exit-code 1 -P "$L/visual_tail_622.py" -- "$D/gust/622.json" "$D/rendered"
```
