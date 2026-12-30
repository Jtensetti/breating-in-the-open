# 342 · The Lyrhaven Courier — simultaneous wing, cape and sash response

[Plate](../../../veyr-wardrobe/plates/342.md) · [Approved close and distance fittings](../../lod/342.md). The reference has an asymmetrical embroidered leaf cape, silver hair, navy bar-fastened coat, ochre knotted sash and four narrow amber wings. The plate's action is an immediate dock launch: the cape edge must lift without snagging either membrane. The original verified close GLB remains immutable, SHA-256 `1748811010770e82f3ba8294c37b90424ca6d0f4f3ed595b5cc34a92fb85a5ac`.

## Live implementation

[courier_fit_342.gd](courier_fit_342.gd) installs six separate bounded additive chains (four independently skinned wing pairs, the single cape edge bone, and sash/fringe). Each uses the existing material-response profile (membrane, embroidery, silk respectively). Wing direction comes from chest-local imported rest-span, cape direction from the actual cape rest joint, sash from the hips-local sash-to-fringe joint vector. Three-degree wing / two-degree cape / two-degree sash total local budgets are provisional engineering constraints, not measured physical stiffness. Every primary animation channel stays in the original five clips. At 120 Hz internal steps the driver uses world-relative signed airflow, time-varying carrier motion, wet damping, freeze hold and thaw. The figure's source digest and material roster must match; don't use the calibration mode in actual play.

[Forty skin-weighted point-pair probes](courier_probes_342.json) are fitted against the actual mesh coordinates, inverse binds and 809 authored poses. The first point-only implementation exposed a new intersection on the left embroidered cape with the left brocade sleeve at launch frame 20 and crossfade frame 259 under reverse wind. The [negative trace](wing-evidence/342/point-only-reverse.json) is preserved. The corrected controller also checks a 4-triangle cape patch against 10 adjoining sleeve triangles, identified from that actual failure and edge neighbors. The same imported triangles are re-skinned during the Godot guard. It records the current authored-pose triangle-contact state and rejects a new intersecting triangle pair at each bounded candidate step, with a conservative 2 µm separation margin. Existing attachment/contact is not falsely marked clear. This is a local patch, not a global cloth solver. The offline audit cross-checks the entire named set independently.

## Tests on actual imported poses

Godot 4.8 captured the five clips plus a six-state, 360-frame crossfade at 60 Hz. Each trace contains 809 paired original/candidate frames, all 32 actual mesh sections; Blender 5.3.1 independent BVH tests 171 pairs (six moving sections with each other and all 26 remaining sections), i.e. 138,339 pair/pose combinations per trace. Gust and reverse include dry, wet, freeze and thaw plus updraft and carrier velocity. The point-only reverse and unguarded initial traces are explicit controls.

| Trace | Peak long membranes L/R | Peak short membranes L/R | Cape | Sash | Newly intersecting named pair/poses |
|---|---:|---:|---:|---:|---:|
| [Gust + wet/frost/thaw](wing-evidence/342/gust.json) | 24.26 / 24.54 mm | 17.90 / 18.06 mm | 3.59 mm | 16.85 mm | 0 |
| [Reverse + wet/frost/thaw](wing-evidence/342/reverse.json) | 24.27 / 24.53 mm | 17.79 / 18.01 mm | 3.61 mm | 16.79 mm | 0 |
| [Still](wing-evidence/342/still.json) | <0.001 mm | <0.001 mm | <0.001 mm | <0.001 mm | 0 |
| [Point-only reverse, rejected](wing-evidence/342/point-only-reverse.json) | 24.27 / 24.53 mm | 17.79 / 18.01 mm | 3.63 mm | 16.79 mm | **2** |

The three final traces total **415,017 named pair/pose tests**. Each wing/own aperture overlaps in every authored pose, as expected at their socket attachment; cape/coat and sash/knot are also in continuous attachment contact. However cape/sleeve is already intersecting in 745 baseline poses, and cape/low silver hair in 14 baseline poses (13 in each final wind trace). These remain real fit issues, not solved by the guard. Additional triangle pair changes inside already intersecting named pairs are recorded rather than hidden. The cape/sleeve patch corrects the two *new* intersections from the failed control; it rejected 141 gust and 295 reverse candidate steps and permits actual cape and sash movement. The wider skin-weighted proximity guard also remains active. Zero unsafe starting point-probe baselines. Do not claim whole-character collision freedom.

[Lifecycle report](wing-evidence/342/lifecycle.txt): 15,380 checks, 0 failures, exact original ownership and rotation restoration, stale hash rejection, independent dry/wet settled response for wings/cape/sash, frozen local offset drift 0.069° or less, thaw reversal 1.659°, three deliberately extreme guard rejections, and explicit triangle SAT controls (coplanar separated, crossing, boundary contact, parallel separated). These values are local sums and presentation angles, not physics lab measurements.

## Reproduce

From the wardrobe directory, on the unchanged exact close source:

```sh
set -eu
base="$PWD/response/live"
out=$(mktemp -d)
godot --headless --path "$PWD" --script "$base/courier_stress_342.gd" -- "$PWD/rigged" "$out/initial" unguarded
OPENBLAS_NUM_THREADS=1 python3 "$base/fit_courier_probes_342.py" "$out/initial/342.json" "$out/probes.json"
cmp "$out/probes.json" "$base/courier_probes_342.json"
for scenario in gust reverse still point-only-reverse; do
    godot --headless --path "$PWD" --script "$base/courier_stress_342.gd" -- "$PWD/rigged" "$out/$scenario" "$scenario"
done
for scenario in initial gust reverse still point-only-reverse; do
    OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$base/audit_courier_342.py" -- "$out/$scenario/342.json" "$out/$scenario.json"
done
godot --headless --path "$PWD" --script "$base/test_courier_fit_342.gd" -- "$PWD/rigged/342.glb"
```

This is not a full live-acceptance record. Hair and feelers remain authored; collar/sleeve ease, pre-existing nape contact, whole garment self collision, cloth contact cues, live distance-tier handoff and rendered weather on target hardware require separate tests. The client and approved rig are untouched.
