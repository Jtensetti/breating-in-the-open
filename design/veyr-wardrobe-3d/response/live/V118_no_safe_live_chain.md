# V118 Afterparty in Haldren — fail-closed live-response ownership trial

## Decision

No live-response ownership is accepted and no production count advances. The exact V118 rig has no animator-free joint that influences geometry. All 46 skin joints are keyed in all five embedded clips. The 36 joints that influence vertices are animator-owned; the remaining ten joints have zero weighted vertex influence and cannot produce a visible secondary response.

The existing experimental proposal to use `ear.L` and `ear_tip.L` is not accepted. Both joints influence visible geometry and are keyed in every clip. Taking them over would overwrite authored ear motion. This package therefore leaves every joint unchanged during the environmental lifecycle.

## Hash-bound inputs

| Input | Exact value |
| --- | --- |
| Branch HEAD | `620658874be15ef68cf60dece19c9588baa07e0f` |
| Rigged GLB | `design/veyr-wardrobe-3d/rigged/V118.glb` |
| GLB SHA-256 | `ed6798914af44dd7c76b5416a92cc39a6c564e494a007b065a79313ac91edfcd` |
| Concept | `design/veyr-wardrobe/images/skeld-watch/V118.png` |
| Concept SHA-256 | `be05830df50c96229650fa5ac22044596806e3f06cacb64b34140b8b2ad8edd3` |

## Ownership audit

The audit reads animation channels and skin weights directly from the GLB. It does not infer ownership from joint names.

| Measure | Result |
| --- | ---: |
| Skin joints | 46 |
| Geometry-influencing joints | 36 |
| Safe unkeyed geometry joints | 0 |
| Keyed zero-weight joints | 10 |
| Embedded clips | 5 |
| Audit checks / failures | 52 / 0 |

The zero-weight set is `root`, `Seat`, `shoulder.L`, `GripL`, `shoulder.R`, `GripR`, `Sole.L`, `toe.L`, `Sole.R`, and `toe.R`. None is a usable visible secondary chain, and all are keyed regardless.

## Authored zip turn and exact-geometry audit

The plate-specific `action_V118_zip_turn` action is retained. Blender samples the exact imported action at 60 Hz and constructs BVHs from evaluated triangles for three moving named sections against every other named section. The authored contact set is recorded separately; the fail-closed response reproduces it with no new contact.

| Measure | Result |
| --- | ---: |
| Duration / samples | 1.706667 s / 103 |
| Named mesh sections / evaluated triangles | 40 / 15,564 |
| Moving-vs-all pairs / pair-pose BVH checks | 117 / 12,051 |
| Recorded authored contact pairs | 5 |
| New contact pairs from fail-closed response | 0 |
| Critical intersection frames | 0 |
| Physical zip teeth | 43 |
| Adjacent tooth pitch range | 18.899886–18.904000 mm |
| Maximum pitch change from start | 0.000238 mm |
| Chest turn range | 0.000002–115.978989° |
| Patent point to right leg minimum gap | 30.987291 mm |

The five authored contacts are retained rather than hidden: the zip teeth touch their intended diagonal piping, smoke insert, pull and tape for all 103 samples, while the ear drops touch the patent dress for 13 samples. These are existing authored contacts. The patent side point never intersects either leg, shoe, heel or leg zip in the sampled turn; the closest tested section is the right leg at 30.987291 mm. Zip teeth do not intersect either hand or the mechanical forearm casing. This is discrete frame sampling, not continuous collision detection.

## Godot 4.8 negative control

Godot imports the exact hash-bound GLB, exercises all five clips and 25 crossfades through signed world wind, reverse gust, updraft, carrier velocity, and dry/wet/frozen/thaw inputs, and verifies that the environmental layer changes no animator-owned bone pose. An unsafe control deliberately writes `ear.L`; the guard detects the write and restores the authored pose before the lifecycle.

| Measure | Result |
| --- | ---: |
| Environmental samples | 1,500 |
| Assertions | 111,074 |
| Failures | 0 |
| Clip crossfades | 25 |
| Unsafe ear-write control detected | yes |
| Live-owned bones | 0 |
| Maximum animator-owned pose mutation | 0.0 m |

This establishes a reproducible fail-closed lifecycle, not a live-response fit.

## Visual review and source deviations

The exact model retains the elf, red-black patent mini-dress, vertical silver zip, pale mechanical left arm, long ears, platinum bob, asymmetrical patent point and tall platform boots. Compared with the concept, anatomy and body silhouette are substantially slimmer and more cartoon-like. The face, hair and ears are simplified. Patent folds, seams, zip hardware, mechanical-arm detail, platform-boot construction and materials are substantially reduced.

- `V118-evidence/V118_concept_comparison.jpg` compares the exact GLB at rest with the exact concept.
- `V118-evidence/V118_authored_motion_montage.jpg` shows rest, the authored turn, close views of the patent point/boot and zip/mechanical arm, and an identical-camera fail-closed no-op pair.

## Required repair

Author a dedicated loose patent point, hair, or ear-ornament chain; bind visible vertices to it; keep that chain unkeyed in every gameplay clip; and re-export the GLB. Then rerun the hash audit, zip-turn BVH and deformation audit, Godot lifecycle, distance variants, portrait rebuild and material registry against the new model hash. Until then, a visible live-response claim would be fabricated.

## Limits

The renders are offline Blender Eevee inspection proxies. This package makes no claim for accepted live response, continuous collision, Godot GPU rendering, hardware performance, crowd performance, global coverage, distance versions, portrait rebuild or material-registry acceptance.

Reproduction commands are recorded in `V118-evidence/V118_commands.txt`; exact artifact sizes and SHA-256 values are in `V118_manifest.json`.
