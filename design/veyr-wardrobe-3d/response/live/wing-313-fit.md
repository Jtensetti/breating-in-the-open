# 313 · Wind-responsive winter Wingfolk membranes (close-mesh partial check)

This is a **partial live quality result**, not a whole-character live acceptance. [313's distance cuts](../../lod/313.md) preserve the verified baked outfit and its exact original four independent wing chains. This opt-in prototype now adds actual environmentally responsive bending on top of the currently evaluated close animation. It does not change the GLB or any game-client file. The child keeps its age-appropriate winter clothing; the still-baked hood, braid, antennae, coat hems, keeper cords, mittens and fittings are separate remaining live tasks.

## Integration and source fit

Use [wing_fit_313.gd](wing_fit_313.gd) in an isolated preview. The exact approved 313 close SHA-256 must match both the [material roster](../../materials/README.md) and [the measured probe file](wing_probes_313.json); unsupported or stale sources fail closed. Keep one controller instance per actor, and register it only once. The existing additive layer owns a three-joint chain for each of the four membranes; each actual imported rest span provides a chest-local flow direction. The material profile is the existing membrane family (normalized flexibility 0.8, absorbency 0.05, damping 0.36). A provisional six degree total bend budget and 2.2 Hz spring frequency were selected for this trial, explicitly not a measured physical stiffness. The individual wing geometry carries the original source weight distribution and independent membrane texture.

```gdscript
var fit = preload("wing_fit_313.gd").new()
var enabled = fit.install(rig, verified_close_sha256, material_library)
# Evaluate the ordinary AnimationPlayer in manual mode every tick.
if enabled and fit.begin_pose():
    player.advance(delta)
    if not fit.end_pose(delta, world_wind, world_velocity, kemi_flags):
        fit.reset()
else:
    player.advance(delta)
```

The driver uses [the existing bounded layer](wardrobe_live_layer.gd), strips last frame's offsets before animation evaluation, and applies wind relative to parent/actor motion after evaluation. It damps in wetness and freezes the relative membrane bend until thaw. It does not change physical hitboxes, momentum, damage, clothing or audio. A shared guard tests all four chains together, preserving their independent motion, with nine skin-weighted point-pair distances fitted from actual imported 313 source mesh geometry. The pairs are between each side's long and lesser membrane, each long wing and the upper coat, and right long wing and hood. Candidate nearby pairs are derived on every eighth authored pose; selected pairs are separated by 25 mm in the reference pose, then their minimum distance is measured over all 809 authored samples. The runtime backoff threshold is 60% of that measured minimum. Distant pairs beyond 40 mm are not included in the point guard; they are still checked in the independent triangle audit. These thresholds describe an engineering fit for this trace, not all physically possible poses.

## Actual mesh evidence

Godot 4.8 imported this exact asset, evaluated all five clips and a six-state, 360-frame crossfade sequence (idle, walk, run, turn, mitten action, idle) at 60 Hz. Each trace records 809 paired poses, the original animation and the additive result. Two opposite rotating traces with horizontal flow, updraft, gusts and time-varying carrier velocity exercise dry (439 samples), wet (193), wet-frozen (177), then thaw. Each trace includes 60 settling samples at each clip's beginning, omitted from the recorded 809. Still-air and unguarded comparison traces are retained.

The independent Blender 5.3.1 BVH audit reconstructs the imported skin, including inverse bind matrices and actual bone transforms, and tests all six wing-wing pairs and 60 wing-garment pairs against the actual 3D surfaces. All 15 obstacle mesh positions are invariant between each authored pose and its additive candidate. The sampled comparison covers the original winter coat, hood, braid, trousers, side hardware, mitten shells, fingers, keeper cords and split under-hem. Each trace checks 53,394 named pair/pose combinations, for 213,576 across four traces (both authored and candidate; broad-phase disjoint pairs excluded before BVH). There were zero intersections in any tested authored or additive pair. This provisional fit did not need to back off during the specified traces; it does reject six of 216 forced single-joint configurations beyond the budget in a separate negative probe test.

| Trace | Left long / right long peak vertex difference | Left lesser / right lesser | Collision poses |
| --- | ---: | ---: | ---: |
| [Gust + wet/frozen/thaw](wing-evidence/313/gust.json) | 31.53 / 31.54 mm | 25.40 / 25.65 mm | 0 |
| [Reverse + wet/frozen/thaw](wing-evidence/313/reverse.json) | 31.36 / 31.53 mm | 25.19 / 25.53 mm | 0 |
| [Still air](wing-evidence/313/still.json) | under 0.001 mm | under 0.001 mm | 0 |
| [Unguarded comparison](wing-evidence/313/initial.json) | 31.53 / 31.54 mm | 25.40 / 25.65 mm | 0 |

[Lifecycle evidence](wing-evidence/313/lifecycle.txt): 24,013 checks, zero failures, including rejection of stale source bytes, restoration of all 57 original local rotations every cycle, unchanged unowned joints, duplicate begin/end and hitch handling; fixed-animation wind settles to a 19.086° sum of 12 local additive angles and 18.608° when wet. Frozen offsets hold with zero measured drift when the wind reverses, and thaw produces up to a 3.142° change in a local offset. These are aggregate local angles, not the physical tilt of a single wing.

## Reproduce

From the wardrobe 3D directory, with Godot 4.8, Blender 5.3.1, Python/NumPy/SciPy:

```sh
set -eu
base="$PWD/response/live"
out=$(mktemp -d)
godot --headless --path "$PWD" --script "$base/wing_stress_313.gd" -- "$PWD/rigged" "$out/initial" unguarded
OPENBLAS_NUM_THREADS=1 python3 "$base/fit_wing_probes_313.py" "$out/initial/313.json" "$out/probes.json"
cmp "$out/probes.json" "$base/wing_probes_313.json"
for scenario in gust reverse still; do
    godot --headless --path "$PWD" --script "$base/wing_stress_313.gd" -- "$PWD/rigged" "$out/$scenario" "$scenario"
done
for scenario in initial gust reverse still; do
    OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$base/audit_wing_313.py" -- "$out/$scenario/313.json" "$out/$scenario.json"
done
godot --headless --path "$PWD" --script "$base/test_wing_fit_313.gd" -- "$PWD/rigged/313.glb"
```

This test samples actual meshes but not continuous swept contacts, self-intersection, liquid deposition, frost shader response, sound, render review, distance-tier live switching, cloth simulation or crowd GPU performance. The controller is close-only and must not be used by the client or unreviewed shapes. Do not mark the entire plate live-verified on these results. Next: fit coat/keeper-cord/antenna/braid response against the moving wings, actual rendered comparison and distance-tier live/weather tests.
