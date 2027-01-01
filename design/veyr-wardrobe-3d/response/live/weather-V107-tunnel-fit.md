# V107 tunnel-runner live response

This isolated package adds a hash-bound, sampled secondary-response trial for V107, **The Shortcut through the Tunnel**. It does not change the GLB, source generator, animations, production status, material registry, distance assets, or game client.

## Source and design read

The exact close asset is SHA-256 `c693c8e4f464bb1428d18ab5cc4e55cd76095020ca6bfd78e97a849523f568f5` from source HEAD `724c9772723189a466bb1cdb9726a0e726bea6d2`. The imported asset has 59 joints, 41 named mesh sections, 17,350 triangles and five clips. It contains the high plum jacket, twelve separate overlapping white pointed silk meshes, asymmetric rigid elbow treatment, close trousers, long bright-edged boots, separate retracting stud rows, a large white-tipped brush and orange rear hinge plates described by the concept.

All animation clips key the brush and pleat helpers. The adapter therefore does not replace those keys: `begin_pose()` restores the last additive result before animation evaluation, and `end_pose()` applies a bounded offset after evaluation. Boots, soles, studs, paws, grips, body motion and the banked support action remain entirely animator-owned.

The first candidate also offset `pleat0/1 L/R`. That design is rejected and preserved in `rejected-inner-panel-trial.json`: its reverse capture introduced two adjacent-panel overlap pose-pairs. The accepted ownership is deliberately narrower:

- `brush_00..brush_06`: one seven-joint fur chain, four-degree total budget;
- `pleat2..5 L/R`: eight independent silk helpers, 3.2-degree budget each;
- `pleat0/1 L/R`: animator-owned because their intentional overlap leaves insufficient safe additive room;
- `panel.L/hem.L` and `panel.R/hem.R`: not used because inspection proved that no V107 mesh vertices are weighted to them;
- boots, `Sole.*`, `stud.*`, hands and grips: animator-owned.

This keeps all twelve authored panels in every capture and every collision audit while only eight outer panels receive the live offset.

## Guard and material response

`weather_probes_V107_tunnel.json` contains 87 exact-skin weighted point guards fitted from the imported topology over all 809 authored poses. Candidates are discovered from named surface pairs and guarded at 85% of the measured authored minimum. These finite point tests are a fast runtime veto, not triangle collision proof. The separate Blender audit is authoritative for the sampled triangle state.

The brush uses the shared fur coefficients (`flexibility 0.62`, `absorbency 0.70`, `damping 0.68`). The outer pleats use silk (`0.93`, `0.42`, `0.33`). Wet response is reduced; frozen response holds; thaw returns toward neutral. The exact lifecycle test completed 23,547 checks with zero failures, including stale-hash rejection, strict ownership, exact pose restoration, duplicate begin/end rejection, a one-second hitch rejection, wet/freeze/thaw, and 85 rejected out-of-budget negative controls from 540 forced cases.

## Captured evidence

Each scenario captures the five real clips plus a six-second crossfade sequence at 60 Hz:

| Clip | Paired poses |
|---|---:|
| `action_V107_deploy` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfade | 360 |
| **Total** | **809** |

The nine live-moving named sections are compared with all 41 named sections. De-duplication yields 324 section pairs and 262,116 section-pair poses per scenario.

| Scenario | Introduced overlap pose-pairs | Changed triangle-pair poses | Guard backoffs | Unsafe authored baselines | Peak additive displacement |
|---|---:|---:|---:|---:|---:|
| gust | 0 | 1,071 | 40 | 0 | 20.5904 mm |
| reverse | 0 | 962 | 0 | 0 | 20.6467 mm |
| still | 0 | 0 | 0 | 0 | 0.000329 mm |
| unguarded accepted ownership | 0 | 1,428 | 0 | 0 | 20.5904 mm |
| rejected 13-chain reverse trial | 2 | 1,822 | 7 | 0 | 21.6072 mm |

The unguarded outer-chain control happens not to introduce an overlap in the sampled set; it is retained because that negative result is useful and must not be rewritten into a failure. The rejected broader ownership and lifecycle negative controls provide the actual rejection evidence.

## Banked support action

`measure_V107_support.py` uses `production/poses/V107-support.json` and independently reconstructs the moving support plane from the 65 exact 30 Hz frames embedded in the 129-pose 60 Hz capture. The independent result differs from the production record by at most **0.0002 mm**, attributable to the float32 Godot capture.

| Measurement | Independent authored/live range |
|---|---:|
| banked shoe clearance | -0.0028 to 153.0461 mm |
| banked stud clearance | -0.0031 to 145.0030 mm |
| stored stud relative to boot | 3.9780 to 3.9782 mm |
| extended stud relative to boot | -12.0220 to -12.0218 mm |

Stored contacts are 8 left and 8 right; extended contacts are 17 left and 16 right, unchanged by the live adapter. The flat studio pose record reports a left sole at -7.6 mm and a right sole at +25.3 mm. That is expected on this turn and is **not** labelled a floor penetration: acceptance uses the moving banked plane.

The action-only BVH check reports zero authored and zero live overlaps for the brush against all twelve panels and the orange hinge plates across the 65 support frames. The rear hinge silhouette measures 100.0872 mm wide by 104.4595 mm high at the selected action pose and has zero authored/live vertex delta because it remains hips-owned.

## Visual review

`authored-live-montage.jpg` uses one captured action pose and shared framing for front, quarter, rear, skirt/hinge close-up and stud/boot close-up. The outer silk and brush motion is visible but restrained; the hinge, support and hardware do not drift.

The rear still carries genuine faction ambiguity. The plum riding jacket, pale split skirt and brush can read as Stormkin before the Skeld boot hardware is visible. The three orange hinge plates, twelve pointed panels and single rigid elbow guard help, but do not fully remove that rear-only ambiguity. This is a source-design review note, not a live-layer failure.

## Reproduction and limits

Run the stress capture with Godot 4.8, the BVH/action/visual scripts with Blender, and the lifecycle script with Godot. Every script rejects a mismatched GLB hash. `source-proof.json` pins the concept, generator, pose files, support record and GLB.

This evidence is discrete CPU skinning and Blender BVH at sampled poses. It is not continuous cloth collision, a Godot GPU image, hardware performance, crowd acceptance, client integration, material-registry acceptance, or a claim that the source model itself was changed.
