# V116 Bearfolk Gatekeeper — fail-closed live-response ownership trial

## Decision

No live-response ownership is accepted and no production count advances. The exact V116 rig has no animator-free joint that influences geometry. All 57 skin joints are keyed in all five embedded clips. The 43 joints that influence vertices are therefore animator-owned; the remaining 14 joints have zero weighted vertex influence and cannot produce a visible secondary response.

Taking over a thigh-plate, armour, boot, fur, or locomotion joint would overwrite authored motion. This package deliberately leaves every joint unchanged during the environmental trial.

## Hash-bound inputs

| Input | Exact value |
| --- | --- |
| Branch HEAD | `a349a8bae863f961dd6313e99aa0a9bb261db8bf` |
| Rigged GLB | `design/veyr-wardrobe-3d/rigged/V116.glb` |
| GLB SHA-256 | `cfb8b49639f8970c2deffd26ef7773d96473c2e32b79526d17a28cd048c29d5c` |
| Concept | `design/veyr-wardrobe/images/skeld-watch/V116.png` |
| Concept SHA-256 | `a37fd286718f1ab7a95bee3256af6bf5bfb5bbe823b873a5eb7b9fcd7ff18a4a` |

## Ownership audit

The audit reads animation channels and skin weights directly from the GLB. It does not infer ownership from name patterns.

| Measure | Result |
| --- | ---: |
| Skin joints | 57 |
| Geometry-influencing joints | 43 |
| Safe unkeyed geometry joints | 0 |
| Keyed zero-weight joints | 14 |
| Embedded clips | 5 |
| Audit checks / failures | 63 / 0 |

The zero-weight set is `root`, `panel.L`, `panel.R`, `sash`, `fringe`, `Seat`, `shoulder.L`, `GripL`, `shoulder.R`, `GripR`, `Sole.L`, `Sole.R`, `vent.L`, and `vent.R`. These are not a usable secondary chain because they have no vertex influence, and they are keyed regardless.

## Authored kneel and collision audit

The plate-specific `action_V116_kneel` action is retained. Blender samples the exact imported action at 60 Hz and constructs BVHs for all named mesh sections at every pose. Six moving lamellar sections are tested against all other named sections.

| Measure | Result |
| --- | ---: |
| Duration / samples | 2.1333335 s / 129 |
| Named mesh sections | 46 |
| Moving-vs-all section pairs | 270 |
| Pair-pose BVH checks | 34,830 |
| Recorded authored contact pairs | 24 |
| Critical bottom-row/boot intersection frames | 0 |
| Smallest critical surface gap | 74.579895 mm |

The 24 contact pairs are retained evidence rather than hidden as failures. Most are expected overlap among adjacent rigid lamellae and attachment overlap with the doublet, belt, and pouches. Two noncritical contacts remain defects for art review: the left bottom lamella overlaps the left full sleeve in 18 sampled frames and the left vambrace in 14 sampled frames. The motion check's critical condition still passes: neither bottom lamellar row intersects its boot or boot-fastening section in any sampled frame. This is discrete frame sampling, not continuous collision detection.

## Godot 4.8 negative control

Godot imports the exact hash-bound GLB, exercises all five clips and crossfades through signed world-wind, reverse wind, updraft, carrier velocity, and dry/wet/frozen/thaw inputs, and verifies that the environmental layer changes no animator-owned bone pose.

| Measure | Result |
| --- | ---: |
| Environmental samples | 1,200 |
| Assertions | 105,673 |
| Failures | 0 |
| Live-owned bones | 0 |
| Maximum animator-owned pose mutation | 0.0 m |

This establishes a reproducible fail-closed lifecycle, not a live-response fit.

## Visual review and source deviations

The exact model preserves the concept's white Bearfolk silhouette, amber visor, high black collar, faceted ivory breastplate, asymmetric shoulder armour, cream/rust layered thigh plates, broad trousers, boots, and round tail. The imported asset is visibly more faceted and simplified than the concept in the face, fur direction, collar folds, plate wear, seams, fasteners, glove articulation, and layered armour thickness. The authored kneel montage is explicitly not labelled as a live pose.

- `V116-evidence/V116_concept_comparison.jpg` compares the exact GLB at rest with the concept.
- `V116-evidence/V116_authored_motion_montage.jpg` shows rest and the embedded kneel action, including a lamella/boot close view.

## Required repair

Author a dedicated fur or ornament secondary chain, bind visible vertices to it, keep that chain unkeyed in all gameplay clips, and re-export the GLB. Then rerun the hash audit, plate-action BVH audit, Godot lifecycle and deformation checks, concept comparison, distance variants, portrait rebuild, and material registry checks against the new model hash. Until then, a visible live-response claim would be fabricated.

## Limits

The renders are offline Blender Eevee inspection proxies. This package makes no claim for accepted live response, continuous collision, Godot GPU rendering, hardware performance, crowd performance, global coverage, distance versions, portrait rebuild, or material-registry acceptance.

Reproduction commands are recorded in `V116-evidence/V116_commands.txt`; exact artifact sizes and SHA-256 values are in `V116_manifest.json`.
