# V119 live-response trial — fail-closed result

## Decision

No live-response ownership is accepted for V119 at source HEAD `620658874be15ef68cf60dece19c9588baa07e0f`.

The exact rigged source is bound to SHA-256 `93ba4e767a4924a0a116f919ce04b02cbcc9ae6e8a47985bd90a17e0b443ae50`. Its skin contains 59 joints: 49 influence geometry and all 59 are keyed in every one of the five embedded clips. Consequently there is no visible, weighted, unkeyed plait, antenna, ornament, or other secondary chain that a runtime solver can safely own. Wing roots, hinges, membranes, the long plait, both feelers, and both pouch controls remain animator-owned.

This is a negative quality package, not an accepted live-response implementation. It advances no production count.

## Exact audits

- Static GLB ownership audit: 59 joints and all animation channels inspected; 49 geometry-influencing joints; 10 zero-weight joints; 0 safe live-owned candidates.
- Blender `action_V119_spread_to_tuck`: 129 samples at 60 Hz across 2.1333335 seconds, 30 named mesh sections, 225 unique moving-vs-all section pairs, and 29,025 pair/pose BVH checks.
- The plait had zero sampled intersections with `Wing sockets` and all four wing membranes. Minimum sampled gaps were 3.084522 mm to sockets, 52.124087 mm to the left long wing, 20.308798 mm to the left lesser wing, 54.902148 mm to the right long wing, and 25.987633 mm to the right lesser wing.
- The paired pouch center-height delta remained 0.038064–0.132472 mm; relative drift from the first sample was -0.094355–0.000053 mm. This is descriptive source evidence, not a threshold-based acceptance.
- Seventeen authored contact pairs were observed and recorded verbatim in `V119_action.json`. They are baseline source contacts; this package authors no new contact and rejects any runtime mutation that would create one.
- `validate_rig.py`: PASS, 59 joints, 18,488 vertices, five clips measured.
- Isolated Godot 4.8 smoke: one GLB, 59 bones, 30 meshes, five moving clips, zero failures.
- Godot fail-closed lifecycle: 132,464 assertions over 1,200 environment/clip samples plus 125 samples across five real animator crossfades, zero failures, 49 unsafe ownership candidates rejected, zero live-owned bones, and exactly 0.0 m animator-owned pose mutation.

## Environment exercise

The lifecycle test evaluates signed world wind, updraft/downward components, carrier velocity, still air, reverse flow, and dry/wet/frozen/thaw flag transitions over all five clips, including `action_V119_spread_to_tuck`. Because ownership is unavailable, the correct behavior is a verified no-op on all 49 geometry joints. This deliberately does not claim cloth simulation, continuous collision, or visible live response.

## Concept review and source deviations

The concept presents a naturalistic, strongly built Wingfolk woman with a long dark plait, antennae, detailed translucent amber wings, a black halter tied in orange, paired red pouches, white shorts, thigh straps, a right knee brace, and practical shoes. The exact model preserves those identifiers but is materially simpler and more cartoon-like. Anatomy and facial planes are generalized; hair, plait, and antennae are blockier; wing membrane translucency and vein structure are reduced; the halter, pouches, shorts, straps, brace, and shoes use simpler construction; seams, edge wear, surface breakup, and material aging are sparse.

The comparison sheet uses the exact existing concept and source render. The motion montage uses the exact existing model render and authored pose sheet. It intentionally does not fabricate an identical-camera authored/live pair: there is no legitimate live pose to compare, and relabeling animator-owned motion as live would be false evidence.

## Required repair before a positive trial

Author a dedicated visible secondary chain for the plait, antennae, or a new ornament; bind visible vertices to it; leave that chain unkeyed in all five clips; preserve the wing roots, wing hinges, membrane deformation, pouch controls, and animator-authored action. Re-export, bind a new source hash, then rerun ownership, spread-to-tuck BVH, unsafe negative control, Godot lifecycle, deformation, portrait rebuild, 40 m/120 m silhouette, material registry, and hardware render checks.

## Limits

The BVH audit is discrete at 60 Hz and is not continuous collision detection. Pouch levels are measured, not physics-validated. The visual evidence is offline source evidence. No hardware performance, GPU timing, global quality, crowd, client integration, distance, portrait, material registry, or continuous-collision claim is made. The interrupted headless Eevee scratch render remained in `/tmp`; its single discarded frame hash was `3f9b8dc92909ad6057881ef5536b61a5e459f8abb3a17a33fff23f42bf6b85ea` and is not part of this package.

