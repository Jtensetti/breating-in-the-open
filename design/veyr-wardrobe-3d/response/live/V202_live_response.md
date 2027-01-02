# V202 — The Wedding on the Plain: bounded pearl response

## Decision

`ACCEPT_BOUNDED_PEARL_RESPONSE` for the exact close rig SHA-256 `dcf0f2db81cdce50846a1efa97d489b9aaa6058130ac204dafa1c7cf96608346`.

This package adds post-animation response only to the two real hanging-pearl chains: `strand.L → beads.L` and `strand.R → beads.R`. The paired gold cap spirals remain rigid with the animator-owned head carrier. The authored `tail_0…tail_10` curl and `action_V202_wedding_curl` remain animator-owned and unchanged.

## Plate and implementation

The exact Stormkin plate describes paired gold spirals with hanging pearls, a deep-blue coat, cream breeches, floral side panels, and a scalloped arch above the curled tail. The response therefore uses the existing pearl joints instead of substituting the tail calibration chain. Each pearl chain has a supported 25° total bound, 0.80 Hz response, and the `pearls_on_silk` wet/frozen profile. Sixty-three topology-derived fitted probes cover the bridal cap, cap spirals, cheeks, eyes, skull, collar, and sleeves.

## Exact tests

All retained scenarios cover 809 paired authored/live poses at 60 Hz: all five clips plus the six-clip crossfade sequence. Every pose checks 69 exact named-section pairs (55,821 pair-pose checks), with zero unsafe authored baselines.

| Scenario | Peak exact pearl movement | Guard backoffs | Introduced exact-BVH contacts |
|---|---:|---:|---:|
| signed gust | 28.454 mm | 46 | 0 |
| reversed wind/carrier | 33.845 mm | 55 | 0 |
| still | 0.00018 mm | 0 | 0 |
| unguarded supported 25° control | 33.807 mm | 0 | 0 |

The supported amplitude ladder remained clean at 8° (10.869 mm), 16° (21.696 mm), and the shared runtime maximum of 25° (33.807 mm). The retained fit is therefore 25°, with an additional 11° per-owned-joint runtime bound and the fitted clearance probes.

The deliberately invalid geometric control rotates all four real owned pearl joints +90° about local X. It produces 3,064 introduced exact-BVH pair-poses: left/right pearls against the bridal cap and cheek scales. The same fitted runtime guard rejects the corresponding joint rotations. This is a real skinned-mesh collision control, not a synthetic distance assertion.

Lifecycle testing executes stale-hash rejection, strict begin/end discipline, signed wind and carrier motion, wet response, frozen hold, thaw, hitch rejection, reset, four-bone ownership, and 144 forced joint controls. It records 32,649 checks, zero failures, 136 forced guard rejections, 0° frozen drift, and 0.039565° thaw change.

## Authored ownership

At all 129 wedding-curl samples, `head`, `neck`, `chest`, `spine`, `hips`, and all eleven tail joints have exactly zero authored/live 3×4 transform-component delta. The source action records 0–359.999986° tail roll, a 0.031238–0.047945 m arch gap, and exactly 0 m cap-spiral drift. The live layer neither rewrites nor simulates those elements.

## Honest limits and observed deviations

The offline source is more compact and faceted than the painted concept in its face, floral embroidery, pearl spacing, and coat folds. This package does not change model geometry, materials, rigging, animation, LODs, portraits, registries, status files, or the game client.

The evidence proves discrete 60 Hz Blender 4.3.2 exact-topology BVH behavior plus the fitted Godot runtime guard. It does not claim continuous collision, Godot GPU equivalence, hardware performance, client integration, crowd behavior, or distant LOD behavior.
