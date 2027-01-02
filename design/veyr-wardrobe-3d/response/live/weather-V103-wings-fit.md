# V103 four-wing live-response fit

## Scope and pinned inputs

This package is isolated to V103, **The Crane Runway Inspector**, on `design/veyr-kit-1.5.1` at source head `17d3e3069f931eb0e1583908a080d3dc44941dd4`. It does not modify the GLB, model source, concept, existing chain patch, material library, game client, or another atlas ID.

Pinned source hashes:

- rigged GLB: `c42ef678bf8945ee9477df6daefd12bd4381d641927e46a3124307420ee69ec0`
- model source: `510c51043947768e74e113e4c091a0bd0338e838163a4f45b2df2fafbc2f6211`
- concept plate: `96dd5908451abc4e98bd223af025c71895da3c9f7dbc68d73360890400da5e5b`
- existing hash-bound chain patch: `1df497d1ce5e0f217e9b64841f421f2bdbf1224e19b8728a96905aabb1e98eb5`

The existing `response/live/chain-patches/V103.json` baseline is validated and consumed unchanged. The importer carries its exact fitted left-fore-wing/runway-tail triangle terms into the local guard document; it does not publish a second copy at the baseline path.

## Ownership and response

The actual skeleton exposes four independent three-joint branches. The live layer owns exactly these 12 bones:

- `fore_root.L`, `fore_mid.L`, `fore_tip.L`
- `fore_root.R`, `fore_mid.R`, `fore_tip.R`
- `hind_root.L`, `hind_mid.L`, `hind_tip.L`
- `hind_root.R`, `hind_mid.R`, `hind_tip.R`

The two fore and two hind branches are registered separately against the chest anchor. Each uses the existing `membrane` material-response profile, a two-degree additive chain limit, and 2.2 Hz presentation frequency. Head, neck, rope-bun braids, coat tail, collars, wing sockets, shoulders, hands and the rest of the body remain animator-owned. Godot lifecycle testing checked 23,548 assertions with zero failures, including strict unowned-bone equality on every stage frame.

The local guard contains 20 fitted skin-weighted point probes across eight nearby named-section pairs, plus the exact existing fitted triangle pair. Point thresholds are 60% of the minimum distance measured over all 809 authored samples. All 146 moving-section pairs still receive authoritative sampled Blender BVH coverage; absent point probes are not treated as clearance proof.

## Capture and Blender BVH audit

Each scenario contains 809 paired authored/live poses at 60 Hz:

| Take | Frames |
|---|---:|
| `action_V103_overhead_inspect` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfade sequence | 360 |

The Blender audit compares the four named moving sections against each other and all 35 other named sections: 146 section pairs, or 118,114 pair-poses per scenario.

| Scenario | Introduced contact states | Unsafe authored bases | Guard backoffs | Peak wing displacement |
|---|---:|---:|---:|---:|
| guarded gust | 0 | 0 | 0 | 15.21 mm |
| guarded reverse | 0 | 0 | 1 | 15.23 mm |
| guarded still | 0 | 0 | 0 | 0.0005 mm numerical ceiling |
| unguarded accepted-amplitude control | 0 | 0 | 0 | 15.21 mm |
| rejected unguarded 12-degree control | 116 | 0 | 0 | 90.90 mm |

The 12-degree trace is deliberately retained as failed evidence. It is not a production setting. The accepted two-degree unguarded control happens to remain clear, demonstrating that the guard is not manufacturing movement or contact results. Reverse flow exercises one useful point-probe backoff without introducing a BVH contact state.

Wing roots are authored inside their matching socket geometry in every frame. Consequently, those four opening relations are baseline contacts rather than free-space pairs. The audit reports changed triangle membership inside the authored attachment, but no transition from a clear authored state to a colliding live state.

## Plate-specific inspection action

The 129-frame overhead-inspection take produces a 24.11-degree head rotation relative to the neck. The rope bun remains separated from every named collar layer at all sampled authored and live poses:

- upper collar minimum vertex gap: 19.45 mm
- middle collar minimum vertex gap: 83.62 mm
- lower collar minimum vertex gap: 105.07 mm

All four independently rigged wing roots cycle during the take:

- left fore: 41.01 degrees, 550.24 mm relative centroid path
- right fore: 41.00 degrees, 551.17 mm relative centroid path
- left hind: 29.12 degrees, 399.57 mm relative centroid path
- right hind: 29.12 degrees, 386.47 mm relative centroid path

Every pair of root-angle tracks differs by at least 11.89 degrees at one sampled frame, supporting independent branch ownership rather than a duplicated transform. The beam itself is not encoded in the GLB, so relative head rotation is the measurable proxy for “turn toward the overhead beam.”

## Godot 4.8 lifecycle and negative controls

The actual GLB test covers stale-hash refusal, begin/end ordering, duplicate begin/end refusal, exact pose restoration, reset, dry/wet response, freeze, reversed-flow thaw, one-second hitch rejection, strict ownership, the imported exact triangle guard, and a fitted point-pair collapse.

- dry sum: 6.5199 degrees across 12 owned joints
- wet sum: 6.3417 degrees, lower than dry
- maximum frozen relative drift: 0.0 degrees
- thaw relative change: 1.0453 degrees
- exact forced triangle rejection: 1/1
- collapsed fitted point rejection: true
- stale source hash: rejected
- one-second hitch: rejected and restored

The exact and collapsed controls are intentionally impossible poses used only to prove rejection and restoration.

## Evidence boundary

These results prove discrete CPU-skinned pose capture, sampled triangle BVH comparison, local Godot lifecycle behavior and a manually reviewed Blender proxy montage for this one GLB hash. They do not prove continuous collision, aerodynamic force, Blender cloth simulation, Godot GPU rendering, hardware performance, crowd behavior, global registry admission, game-client integration, or quality completion for another atlas ID.
