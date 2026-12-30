# 421 · The Relay Courier — active riding coat and scarf

[Original plate](../../../veyr-wardrobe/plates/421.md) · [Approved distance fittings](../../lod/421.md) · [Separate saddle-insert correction](../../production/refinement/421-insert/README.md).

The green tailored Stormkin relay coat must split over the saddle while each gold swallow remains legible from behind. The [actual close source](../../rigged/421.glb) SHA-256 `f4d45bec612c457214586664f6e5eb40a09212b3f90af33e58951e1acc2f9c73` has independent front panels and rear vents, each with a two-bone local chain. Its two swallows are rigidly weighted to the respective vent; the scarf is partly weighted to its own bone. Keep the approved primary animation, mask and hardware unchanged. [Relay controller](relay_fit_421.gd) uses four individually anchored chains at a total 2° each and one 1.5° scarf chain. Wool/loden response is a provisional artistic engineering profile, not a measured physical constant. It drives actual inherited skin deformation under signed world wind, updraft, carrier motion, wet damping, freeze hold and thaw through the existing 120 Hz additive layer. The profile only installs against the exact approved hash.

The [56 fitted weighted point pairs](relay_probes_421.json) are actual GLB vertices fitted to all 809 authored poses. The first unguarded and **point-only** gust traces introduce one new right coat/cream waist intersection at crossfade frame 290: [negative](relay-evidence/421/point-only.json). The point guard alone cannot exclude triangle crossing. The corrected guard tests six exact tracked skirt triangles against six insert triangles, including immediate edge neighbours of the failed contact, using the existing triangle separating-axis implementation. It snapshots original per-triangle contact state and rejects new local triangle crossings. It is not a continuous global cloth solver.

| Trace | Left skirt peak | Right skirt peak | Left/right emblem peaks | Scarf peak | Newly intersecting named pair/poses |
|---|---:|---:|---:|---:|---:|
| [Gust + wet/frost/thaw](relay-evidence/421/gust.json) | 12.98 mm | 11.96 mm | 4.02 / 4.06 mm | 2.51 mm | 0 |
| [Reverse + wet/frost/thaw](relay-evidence/421/reverse.json) | 12.95 mm | 12.09 mm | 4.06 / 4.10 mm | 2.50 mm | 0 |
| [Still](relay-evidence/421/still.json) | <0.001 mm | <0.001 mm | <0.001 mm | <0.001 mm | 0 |
| [Point-only gust, rejected](relay-evidence/421/point-only.json) | 12.98 mm | 11.96 mm | 4.02 / 4.06 mm | 2.51 mm | 1 |

Every trace captures the actual Godot 4.8 imported bind matrices, mesh topology and 809 paired poses at 60 Hz (five clips and a 360-frame six-state crossfade). Blender 5.3.1 independent BVHs cover all 125 named pairs of the five moving mesh sections against each other and the remaining 23 sections: **303,375 pair/pose comparisons** across three final traces. Point-only and [unguarded](relay-evidence/421/unguarded.json) failures are not counted as passes. Two gust and one reverse local patch guard candidate steps were rejected. No unsafe point-probe baselines. Existing garment seam/belt/scarf attachments and 35 original right skirt/waist contact frames remain in the approved rig. The source rig is unchanged; the separate close trial removes that waist contact, but the live layer is not silently rebound to it.

[Swallow readability geometry](relay-evidence/421/readability.json) uses 129 mounting samples per trace and the actual rear X-Y projection relative to frame zero. Across the two wind traces the minimum projected area ratio stays at least 0.85782; the greatest authored-to-live projected ratio difference is 0.00315. Maximum plane RMS is 2.665 mm and minimum emblem-to-garment sampled vertex/surface gap is 17.5747 mm. This is measured motif geometry, not a human recognition score or a rendered gameplay-camera evaluation.

[Lifecycle](relay-evidence/421/lifecycle.log): 19,222 checks, no failures, all unowned local rotations unchanged, exact reset, stale digest rejection, unsafe hitch rejection; 22 deliberately extreme guard rejections, separate wet attenuation for all five chains, max frozen relative drift 0.069°, thaw change 1.681°. It does not certify external saddle collision, rigid hardware cues, self-intersections within one skinned section, continuous contact or full character weather and performance. Rigid metal fasteners have no loose chain in this plate.

## Reproduce

From the wardrobe directory with Godot 4.8, Blender 5.3.1, Python/NumPy/SciPy:

```sh
set -eu
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/relay_stress_421.gd" -- "$PWD/rigged" "$D/unguarded" unguarded
OPENBLAS_NUM_THREADS=1 python "$L/fit_relay_probes_421.py" "$D/unguarded/421.json" "$D/probes.json"
cmp "$D/probes.json" "$L/relay_probes_421.json"
for scenario in gust reverse still point-only; do
  godot --headless --path "$PWD" --script "$L/relay_stress_421.gd" -- "$PWD/rigged" "$D/final-$scenario" "$scenario"
  OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$L/audit_relay_421.py" -- "$D/final-$scenario/421.json" "$D/$scenario.json"
done
OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$L/audit_relay_readability_421.py" -- "$D" "$D/readability.json"
godot --headless --path "$PWD" --script "$L/test_relay_fit_421.gd" -- "$PWD/rigged/421.glb"
```
