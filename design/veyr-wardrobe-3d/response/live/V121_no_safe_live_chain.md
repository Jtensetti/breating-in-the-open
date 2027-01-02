# V121 The Signal Light Operator — fail-closed response and collision audit

## Decision

No live-response ownership is accepted and no production count advances. The exact V121 export has no animator-free joint that influences visible geometry. The only proposed candidate, `lead`, influences 116 vertices of the visible `Lead coil`, but it is keyed in `action_V121_switch_lead`, `idle-loop`, `run-loop`, `turn`, and `walk-loop`. Taking it over would overwrite authored cable motion.

The bounded Godot layer therefore fails closed: it evaluates signed environmental inputs but performs zero pose writes. An unsafe write to `lead` is detected and restored before lifecycle sampling.

## Hash-bound inputs

| Input | Exact value |
| --- | --- |
| Branch HEAD | `4f632245ca5c8b34b76c283f2a8523125fcec7a1` |
| Rigged GLB | `design/veyr-wardrobe-3d/rigged/V121.glb` |
| GLB SHA-256 | `f9f1c9f839a1cc9fcae50c0e43916c383847135e501c69ac4e0ba272371d5d37` |
| Concept | `design/veyr-wardrobe/images/skeld-watch/V121.png` |
| Concept SHA-256 | `969015bc48962fb3251aab1745bf38a45611268635d33d600ba3b4e9b3344621` |

## Ownership audit

The audit reads animation channels and skin weights directly from the GLB. It does not infer ownership from names.

| Measure | Result |
| --- | ---: |
| Skin joints | 34 |
| Geometry-influencing joints | 22 |
| Safe unkeyed geometry joints | 0 |
| Keyed zero-weight joints | 12 |
| Embedded clips | 5 |
| Audit checks / failures | 40 / 0 |

The zero-weight set is `root`, `Seat`, `Gaze`, `shoulder.L`, `GripL`, `shoulder.R`, `GripR`, `PocketMouth`, `Sole.L`, `toe.L`, `Sole.R`, and `toe.R`. None can produce the required visible cable, cowl, pocket, or sightline response, and all twelve are keyed regardless.

## Authored pocket reach, cable clearance, and sightline audit

Blender samples the exact imported `action_V121_switch_lead` at 60 Hz and rebuilds evaluated mesh BVHs at every sample. Ten moving named sections are checked against all 32 named sections. Existing authored contacts are recorded rather than hidden.

| Measure | Result |
| --- | ---: |
| Duration / samples | 1.706667 s / 103 |
| Named sections / evaluated triangles | 32 / 16,993 |
| Moving-vs-all unique pairs | 265 |
| Pair-pose BVH checks | 27,295 |
| Recorded authored contact pairs | 20 |
| Cable/arm critical intersection frames | 0 |
| Positive sensitivity intersections | 36 / 65 trials |

The minimum exact sampled gaps to the waist cable are 70.768 mm for the elbow pivot, 75.044 mm for the forearm, 64.635 mm for the digits, and 58.490 mm for the palm. No cable/arm pair intersects. The left digits intersect the open upper pocket in two samples, recording the intended pocket reach; the palm remains at least 31.399 mm from that pocket section. The sight strip remains at least 90.411 mm from the cowl, and the ivory shell remains at least 48.467 mm from it.

The authored gaze marker changes direction by 29.995° over the shot, with a maximum adjacent 60 Hz step of 0.439° and a 61.423 mm marker-position span. This records a smooth authored tracking motion rather than an Euler-wrap artifact; the simultaneous sight-strip/cowl clearance above confirms that the mask opening remains geometrically unobstructed in the sampled action.

The 20 recorded authored pairs include intended connected or nested construction: elbow/forearm/shoulder/palm, cable/rib knit/seat/culotte, mask/sight-strip/gasket/lenses/head, cowl/shoulders/rib knit/crossing, pocket/lid, and digits/pocket. These are source contacts, not new response contacts. The positive sensitivity control sweeps a temporary copy of the cable into the elbow at the first pose and detects 36 intersections; it does not modify the source or output pose. This is discrete exact-mesh sampling, not continuous collision detection.

## Godot 4.8 fail-closed lifecycle

Godot 4.8 imports the exact hash-bound GLB and exercises all five clips across signed gust, reverse gust, updraft with carrier velocity, wet, frozen, and thaw phases. It also executes five real crossfade paths. The response guard permits no joint takeover.

| Measure | Result |
| --- | ---: |
| Environmental samples | 1,500 |
| Crossfade samples | 125 |
| Assertions | 74,684 |
| Failures | 0 |
| Unsafe `lead` write detected and restored | yes |
| Live-owned bones | 0 |
| Maximum animator-owned pose mutation | 0.0 m |

The isolated rig smoke test independently reports 34 bones, 32 meshes, five clips, and zero failures. `validate_rig.py` reports 34 joints, 28,988 vertices, five measured clips, and zero failures.

## Visual review and source deviations

The exact model preserves the Shadowfolk man's bright blue eyes behind an ivory slit mask, folded grey cowl, dark ribbed vest, thick waist lead, jointed silver arm, orange pocketed culottes, dark stockings, and boots.

Compared with the concept, the production source is substantially more cartoon-like and simplified in anatomy, face and mask construction, cowl folds, ribbing, cable routing, pocket structure, metal-arm segmentation, boot construction, surface wear, and material response. The comparison and montage deliberately label the existing action as authored and the response result as fail-closed. No live pose is shown because no legitimate live-owned chain exists.

## Required repair

Add one or more dedicated secondary joints for the lead coil, loose cowl edge, or pocket ornament; bind visible vertices to them; keep those joints unkeyed in all gameplay clips; and re-export the GLB. Then rerun ownership, exact action BVHs, deformation, Godot lifecycle, LODs, portrait rebuild, and material registry against the new model hash. Until then, a visible live-response claim would be fabricated.

## Limits

This package does not accept live response, continuous collision, cloth physics, Godot GPU rendering, hardware performance, crowd performance, global coverage, distance versions, portrait rebuild, or material-registry synchronization. Reproduction commands are in `V121-evidence/V121_commands.txt`; exact artifact sizes and hashes are in `V121_manifest.json`.
