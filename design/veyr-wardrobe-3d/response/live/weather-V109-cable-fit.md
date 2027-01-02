# V109 cable-step live response

This package adds bounded secondary response to **The Cable Dancer** without changing the source GLB or any animator-owned action. It is bound to the exact SHA-256 `b58114118f0135357f5fda2d690761d3d1f524e5240756b60e5b54e7cc800c54` from branch `design/veyr-kit-1.5.1` at `0ece7416080c6f9b654c5b8577f646d82be9e058`.

## Ownership

| Live additive ownership | Animator / skin ownership |
| --- | --- |
| `locks`, `ends` (red lock mass) | Reed tattoos, jacket body/skin, spine and chest |
| `tie.L`, `tie.R` (free gather ties) | Harness, waist leather and shoulder shell |
| No other bones or named sections | Legs, soles, toes, shoes, both claws, ears and the cable-step action |

The live layer cannot install on a stale model hash. It restores every authored bone pose before animation evaluation, applies the bounded response afterward, and leaves all unowned bones byte-equivalent at the captured transform precision.

## Simulation and environment checks

- Five source clips were sampled at 60 Hz: action 129, idle 145, walk 61, run 41 and turn 73 frames.
- The six-clip crossfade sequence contributes 360 frames, for **809 authored/live pose pairs per scenario**.
- Gust, reverse, still and unguarded scenarios were captured.
- Wet response stayed below dry response; frozen response held with 0.0° relative drift; thaw changed by 2.1361°.
- Godot 4.8 lifecycle: 23,554 checks, 0 failures, 20/216 forced negative-control excursions rejected, stale hash rejected, hitch rejected, duplicate begin/end rejected and exact reset verified.
- The accepted live bones are four helpers only. Twenty-one tattoo/harness/claw/support bones were explicitly checked as animator-owned.

## Full named-section BVH audit

The GLB contains 41 named mesh sections. `Red locks` and `Gather ties` are the two live-moving sections. They were tested against every other named section, with the moving/moving pair de-duplicated: **79 section pairs × 809 poses = 63,911 pair/pose checks per scenario**.

| Scenario | Peak red-lock response | Peak gather-tie response | New overlap poses | Unsafe base | Guard backoffs |
| --- | ---: | ---: | ---: | ---: | ---: |
| gust | 12.4801 mm | 4.7034 mm | 0 | 0 | 0 |
| reverse | 12.6037 mm | 4.7082 mm | 0 | 0 | 0 |
| still | 0.00036 mm numerical residue | 0.00004 mm | 0 | 0 | 0 |
| unguarded calibration | 12.4801 mm | 4.7034 mm | 0 | 0 | 0 |

`changed_triangle_pairs` is not treated as failure: existing authored overlaps can change triangle identity while remaining overlaps. The acceptance condition is zero newly introduced overlap poses. This is a discrete Blender BVH audit of captured Godot CPU skinning, not continuous collision.

## Decisive plate action

All 129 action frames were measured independently in `action-check.json`.

- Live-response-induced tattoo, skin, harness and claw drift is exactly 0.0 m.
- Median tattoo-to-skin nearest-surface spacing spans only 0.0487 mm through the authored action.
- The harness changes 4.1943° relative to the chest; its fixed matched-point relation to the tattoo field changes by as much as 22.8500 mm. This is authored harness slide, not live response.
- The cable is an explicit +X cylinder at `y=-0.0164105013 m`, `z=0.220 m`, radius `0.0123124598 m`. The flat `y=0` floor is not used as the cable.
- The load-bearing claw retains a 0.3396–0.3449 mm cable gap in all 129 frames, with zero **support-claw** penetration frames, while the hips travel 0.18898 m sideways.
- The independent vertex-to-cylinder check also finds a preserved source-action defect: the animator-owned inactive left claw enters the analytic cable volume on frames 23–26 and 52–55; the inactive right claw does so on frames 73–76 and 102–105. The worst measured depth is 9.7632 mm. These 16 frame/side events are not caused or altered by the live layer.
- The source pose JSON reports zero wire crossings, but that narrower test does not establish zero mesh-volume penetration. This package explicitly makes no global zero-claw-penetration or continuous cable-collision claim.

## Visual review and deviations

The same captured action pose is rendered with shared cameras for authored and live states in front, quarter, rear, tattoo/harness close and claw/cable close views. The montage is `weather-V109-cable-evidence/authored-live-montage.jpg`.

`weather-V109-cable-evidence/concept-comparison.jpg` places the exact four-view concept above the exact verified neutral/source pose sheet and selected authored action close views. `concept-comparison.json` records the comparison view by view and explicitly avoids claiming that the concept and action row use an identical body pose.

The base model preserves the concept's red hair, long ears, asymmetric harness, single shoulder cap, branching back tattoo, mauve cropped trousers, drawstrings and toe claws. It remains visibly simpler than the concept: tattoos are sparser and angular, hair is shorter and blockier, trousers have fewer seams/pockets/wrinkles, and the harness/metalwork/claws have less fine construction detail. These are source-model deviations, not introduced by the response.

## Rejected candidates

Two failed guard fits are intentionally preserved. The first rotation-only negative control rejected 0/144 excursions. The next fit still allowed probes on static-weighted vertices and rejected 0/216 excursions. Neither was accepted. The final fitter requires nonzero live-bone influence and the accepted lifecycle rejects 20/216 forced excursions while restoring the exact authored pose.

## Evidence boundary

No source model, animation, production status, registry, material binding or client file was changed. The package does not claim hardware rendering, continuous cloth/cable collision, or integrated gameplay performance. It supplies hash-bound response code, discrete Godot/Blender tests, action measurements, proxy inspection renders and preserved negative controls for isolated review.
