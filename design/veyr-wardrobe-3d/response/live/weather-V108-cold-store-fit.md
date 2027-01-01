# V108 — Cold Store central-storm-flap live-response trial

This isolated package is bound to `design/veyr-kit-1.5.1` at
`0ece7416080c6f9b654c5b8577f646d82be9e058` and exact rigged GLB SHA-256
`ade488ddd6d578c43c29f7fbf481e3341d60975fcc2ff0b4614b25e532f83eea`.
It does not edit the source model, rig, materials, registry, game client or any
other plate.

## Ownership

Only the existing central rear storm-flap chain `cape_a` → `cape_b` receives a
bounded additive offset (2.2 degrees total, canvas presentation profile). The
right upper arm, elbow, black bellows, forearm, hand, inflated sleeve, rigid
pressure collar, all five orange cases, side shoulder panels, ears and tail are
animator-owned. The [rejected candidates](v108-cold-store-evidence/rejected-candidates.json)
record why a broader response was not admitted.

The fit uses 48 topology-derived sampled point guards at 85% of the minimum
authored spacing measured over all 809 authored poses. Those guards are a
finite candidate filter, not a continuous collision solver. Independent BVH
evidence below remains the sampled overlap authority.

## Captured motion and collision evidence

Each signed trace contains 809 paired authored/live poses: 129 normalized
samples of `action_v108_reach`, 145 idle, 41 run, 73 turn, 61 walk, and a
360-tick six-stage crossfade. Live integration is stepped at 60 Hz. The five
clip sweeps cover every clip endpoint but normalize their sampling counts to
the fixed 449-pose suite; they are not wall-clock playback benchmarks.

The exact Godot-imported single surface is split back into 44 authored source
sections by zero-error triangle correspondence. The central `cape` is compared
against all other 43 sections at every pair: 34,787 section/pose checks per
trace. Gust, reverse, still and unguarded traces each introduced zero new
sampled BVH-overlap frames. Gust peaks at 2.3132 mm, reverse at 2.3317 mm, and
still has only 0.000247 mm floating-point residue. Gust wet (`BLOT`) and
wet+frozen (`BLOT|FRUSEN`) phases retain nonzero captured offsets, peaking at
2.3075 mm and 2.2107 mm respectively. These are discrete samples, not
continuous collision or hardware performance evidence.

The lifecycle test passes 24,506 checks with zero failures. It rejects a stale
hash and a one-second hitch, preserves every unowned joint, restores the exact
authored pose, and rejects 4 of 72 deliberately forced cape rotations. Dry
response reaches 0.8070 summed degrees; freeze drift is 0.0 degrees and thaw
changes the frozen offset by 0.2533 degrees. The wet trial at the single fixed
maximally folded pose is completely guard-blocked (`wet_sum_degrees = 0.0`).
That is an honest safe no-motion result, **not** a successful fixed-pose wet
deformation and not a global live-response gate.

## Plate action

At captured action frame 67 (source time 1.675 s), the imported relative
forearm rotation is 92.0000 degrees from relaxed. The right upper-sleeve convex
hull retains 92.8475% of relaxed volume (13.1848 L → 12.2418 L), close to the
existing production report's independent 92.91% ring-volume result. The
sampled sleeve-to-torso clearance changes from 11.793 to 9.668 mm and
sleeve-to-collar from 35.642 to 4.297 mm. The nearest paw/case sample changes
from the right side case at 127.063 mm relaxed to the front case at 47.909 mm
folded. Sleeve, bellows and all cases have exactly 0.0 mm authored/live vertex
delta at the matched poses.

The [matched montage](v108-cold-store-evidence/matched-montage.jpg) uses shared
orthographic cameras for authored/live front, quarter, rear, sleeve and flap
views. It is a neutral Blender geometry proxy, because the transform capture
does not reconstruct the embedded atlas shader. It supports silhouette and
same-pose review only. The [concept-comparison sheet](v108-cold-store-evidence/concept-comparison.jpg)
places the original four-view painted plate beside the same captured front and
rear neutral geometry, making the broader shoulders, chunkier collar/cases,
simplified face/fur/hardware, reduced fold density and preserved bulky suit
proportions directly reviewable. See [concept deviations](v108-cold-store-evidence/concept-deviations.json).

## Reproduction

Run the unique scripts in this directory against the locked GLB. The stress
capture writes temporary JSON/F32 transforms, `split_V108_cold_store_capture.py`
recovers exact named sections, and `audit_weather_V108_cold_store.py` performs
the full moving-versus-all BVH pass. `test_weather_fit_V108_cold_store.gd`
produces the lifecycle report, `measure_V108_plate_action.py` measures the
plate action, and `visual_weather_V108_cold_store.py` produces matched proxy
views. `build_V108_cold_store_manifest.py` verifies all assertions and writes
the root package manifest.

## Evidence boundary

This is an isolated response trial. It makes no source-rig change, material
approval, client-integration claim, continuous-collision claim, GPU-import
claim, rendered hardware-performance claim, global quality-gate claim or final
release/admission decision.
