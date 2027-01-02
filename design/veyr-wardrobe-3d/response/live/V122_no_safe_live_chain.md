# V122 live-response trial — fail-closed result

## Decision

No live-response ownership is accepted for V122 at source HEAD `4f632245ca5c8b34b76c283f2a8523125fcec7a1`. The exact GLB SHA-256 is `2d23e0691426b4ef7b314fd439b2f82be5ee7cba69eff1b49bdcb863da9e2d08`.

The skin has 57 joints. Forty-five influence visible geometry, and every skin joint is keyed in all five clips. `leaf_outer0.L` is visibly weighted (15 vertex influences on `Left outer leaves`) but keyed in `action_V122_step`, `idle-loop`, `run-loop`, `turn`, and `walk-loop`; it is animator-owned and rejected. The remaining 12 joints have zero visible weight. This package therefore advances no count and creates no fake live motion.

## Reproducible audits

- Static ownership: 57 joints, 45 weighted, 12 zero-weight, 0 safe visible unkeyed candidates.
- Blender high-step: 129 samples at 60 Hz across 2.1333335 s, 46 named sections, 15,746 evaluated triangles, 369 moving-vs-all pairs, and 47,601 exact mesh-BVH pair/pose checks.
- The paired amber vials travel 88.109825 mm (left) and 111.990664 mm (right) from their first sampled centers. Neither vial nor its suspension intersects the sampled coat panels or matching leg/knee meshes in the ten critical pairs. All descriptive gaps and 12 other authored contact pairs are recorded in `V122_action.json`.
- Godot 4.8 exact-import fail-closed lifecycle: 121,851 assertions, 1,200 signed environment/clip samples, 125 real crossfade samples, zero failures, all 45 unsafe takeover candidates rejected, and 0.0 m animator-owned pose mutation.
- `validate_rig.py`: PASS, 57 joints, 16,547 vertices, five clips measured. Isolated Godot smoke: 57 bones, 46 meshes, five moving clips, zero failures.

## Environment and collision guard

All five clips and five crossfades are exercised with signed gusts, updraft/downflow, carrier velocity, still air, reverse flow, and dry/wet/frozen/thaw states. With no solver-owned joint, the only truthful bounded collision response is a verified no-op. The source high-step BVH is audited separately; the package does not claim continuous collision detection or cloth simulation.

## Concept review and deviations

The source keeps the Hornfolk woman, orange-leaf antlers, goggles, dark locks with greenery, ivory coat and pointed lapels, green scarf, paired amber vials, dark trousers, and rear split panels. Against the concept it is substantially simplified and more cartoon-like in anatomy and face, goggles, antlers/leaves, hair and greenery, coat tailoring/folds/seams, vial construction, trouser folds, footwear, material breakup, and wear. The montage labels the existing high-step pose as authored, never live.

## Required repair

Add a dedicated visible secondary chain for a vial/suspension, coat panel, hair, leaf cluster, or ornament; bind visible vertices to it; leave it unkeyed in all five clips; retain the high-step action; and re-export under a new source hash. Then rerun ownership, exact BVH, unsafe negative control, Godot lifecycle, deformation, distance, portrait, material registry, and hardware render checks.

## Limits

BVH samples are discrete at 60 Hz. No live-response, continuous-collision, cloth, GPU/hardware performance, 40 m/120 m silhouette, portrait rebuild, material registry, crowd, game-client, or global quality claim is made.
