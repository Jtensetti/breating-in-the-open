# 512 · The Snow Clearer — close beard clearance candidate

This is an isolated reviewable derivative of the verified close rig, **not an approved replacement** for [512](../../../rigged/512.glb). The [plate](../../../../veyr-wardrobe/plates/512.md) and four-view image were read at branch tip `9de4a112d6584a45e59b595cc879ffb446f6b51d` (plate Git blob `955826dec6479531ac70052cf07ee83dda62d920`, image `d018bc80040a239001bf2cf54bcbf02dedde8b13`). The original 40/120 m [accepted pair](../../../lod/512.md) and all other original files are untouched.

The original illustration has a full grey forked beard above the upturned rain collar; the broad horns and pointed red-brown rain cape must remain recognisable. The close source's head sweep caused 30 integer-frame beard/shoulder intersections. The first lifted distance-style trial fixed those but created mouth overlaps. This version localises the refit below the glTF Y plane of 1.650 m. It smoothly lifts only the lower locks (21 mm parameter), modestly narrows them (16% at full influence) and advances the tips (35 mm parameter), rather than squeezing the whole beard against the face. The inverse-transpose normal transformation and position bounds are derived analytically. The upper beard, mouth, eyes, hair, horns, clothing, original weights, materials, UVs, animation and triangles stay intact.

[Identical-pose close comparison](review.jpg) · [Candidate GLB](512.glb) · [Exact edit](edit.json) · [All named beard contacts](all-beard-contacts.json) · [Atlas motion](atlas-motion.json)

| Check | Source | Candidate |
|---|---:|---:|
| Beard/shoulder overlap frames across five clips | 30 | 0 |
| New named beard/other intersection poses | — | 0 |
| Neck/face contact frames | 227 | 227 |
| Mouth contact frames | 140 | 140 |
| Broad chest contact frames | 227 | 227 |
| Triangles | 17,776 | 17,776 |
| Joints | 43 | 43 |

The 37 original mesh sections were kept; Blender 5.3.1 sampled 36 other sections against the beard across 227 integer frames (8,172 pair/pose checks). No new named pair/pose intersections. Existing beard attachment contacts (face, hair) and chest contacts persist; their triangle overlap totals were reduced for face/chest in every clip, and mouth/hair counts were unchanged. The atlas's 16 grouped checks all report zero candidate overlaps, including the head scan and collar motion; the rigid horn arc was also retested. 450 imported vertices move (maximum 34.52 mm). Minimum beard triangle-area ratio 0.451; no degenerate triangles introduced. Verified [rig validator](rig-validation.json) and [Godot 4.8 five-clip smoke](godot.log). A short lower fork remains visibly fuller from the side; the illustration has more organic shaping and fine irregular fibres, and the low-detail close face and raised collar remain stylised. Do not equate this local clearance repair with overall concept/portrait approval.

## Dependency test

[Rebinding proof](stage-proof.json) confirms no changes outside POSITION/NORMAL accessor buffers and POSITION bounds. The isolated material root omitted the two stale 512 distance cuts. [Candidate binding only](candidate-close-5.json); [material verifier](stage-verify.log) reports 325 models / 10,576 checks / 0 failures against the original 57-pair snapshot minus that pair. The official registry was not rewritten. Reapply and check the distance cuts against any adopted close hash.

Portrait recovery requires the matching **tailored dense** source, so the exact same transform was applied to the verified old tailored 512 digest `e292c2e6bc9fc8804c2de127c11366488390da0ab51ab4f9d2d29ff2d34adf87`. [Dense edit](tailored-edit.json) · [Rebuild manifest](portrait-rebuild.json) · [Binary audit](portrait-audit.json) · [Godot smoke](portrait-smoke.log). The regenerated portrait retains 30 tailored sections, 178,362 triangles, 1,440 fibre cards, all 645 animation channels and 43 joints. No fatal binary warnings or smoke failures; 507 tailored input back-facing normals and eight close source input back-facing normals remain shading warnings. Regeneration is a dependency test, not proof of animated portrait clearance or acceptable GPU cost. The generated 13 MB portrait is reproducible and is not substituted into the existing portrait bundles.

Reproduce from a full checkout using [refine_beard_512.py](../../../src/refine_beard_512.py), [audit_beard_512.py](../../../src/audit_beard_512.py), [review_beard_512.py](../../../src/review_beard_512.py), and [stage_beard_512.py](../../../src/stage_beard_512.py). Use `--tailored` on the exact dense 512 source regenerated per [portrait README](../../../portrait/README.md). The default deformation parameters reproduce this trial. The approved rig and register remain responsible for gameplay until source integration and distance/portrait/living checks are completed.

## Source-reviewed rain leather and live weather follow-up

The authored [512 model source](../../../src/m512.py) calls the cape leather explicitly (`Oiled storm leather`, line 92), uses that palette for the cape, shoulder pieces, lower flaps and collar, and constructs the rear oxblood strap separately from its brass Hardware slot. The previous runtime heuristic assigned linen to these eight dye surfaces. [Exact original GLB palette audit](official-material-review.json) and [candidate palette audit](candidate-material-review.json) establish that every slot-0 dye vertex is from the authored leather/edge palette, not merely a name guess. The official close material bindings now use the source-reviewed leather family for these eight surfaces; the front harness was already leather; the metal and linen shirt are unchanged. The accepted distance meshes are consolidated and continue their neutral/unresolved review status. This addresses a specific physical-material error, not every mixed surface in the wardrobe.

The [rebound candidate binding](candidate-close-5-rebound.json) and [isolated Godot verifier](rebound-verify.log) passed the same 325-asset test following the semantic correction. The portrait was rebuilt again with the corrected profile ([manifest](portrait-rebound.json), [binary audit](portrait-rebound-audit.json), [Godot five-clip smoke](portrait-rebound-smoke.log)); both previous rebuild and this updated one are recorded. The [material review source](../../../src/material_review_512.py) pins both exact accepted and candidate GLB hashes. The stage script can migrate the source-reviewed keys only after the byte comparison establishes they are not the changed beard surface.

### Active simulation pilot on the isolated candidate

Six independently weighted response chains (beard, bilateral flap and rear branches, storm/point cape) were exercised during actual Godot 4.8 imported clip playback and a 360-sample animation crossfade at 60 Hz. The controller deliberately leaves the keyed collar alone. The ring and yoke inherit the cape response and are included in mesh contacts. A first wool-coefficient calibration and point-only guard established a specific beard/mouth intersection weakness (90 gust and five reverse new named pair poses). The final fit has 129 weighted-point guards plus a 12-by-6 skin-triangle patch from the observed beard/mouth contact triangles and neighbours. The final runs use the source-reviewed leather profile on all rain layers and the hair profile on the beard.

| Verified candidate test | Paired poses | Newly intersecting named pair poses | Blocked chain evaluations | Unsafe authored point baselines |
| --- | ---: | ---: | ---: | ---: |
| Signed gust | 809 | 0 | 141 | 0 |
| Opposite stronger wind / carrier motion | 809 | 0 | 82 | 0 |
| Still, ordinary animation | 809 | 0 | 0 | 0 |

All 201 moving-section/other-section pairs were checked by CPU skin-matrix reconstruction and Blender BVH per paired pose (162,609 checks per scenario). The gust/reverse include dry, wet, frozen and thaw transitions, vertical wind and target velocity. Final gust peak added deformation: beard 1.71 mm, lower flap 6.12 mm, cape 8.27 mm, yoke/ring 8.27 mm. In still air all six sections had zero additive movement. These are sample-based tests (not swept continuous cloth collision); initial garment attachment intersections may persist, local guards preserve the authored baseline, and the ring's sound contact cue has not been audio-tested. No production live-collision record is accepted for the original close hash. This candidate rig has a different hash; its distance cuts need revalidation and the generated portrait needs visual/collision review before replacement.

[Unguarded wool pilot](live/unguarded-wool.json) · [point-only gust](live/point-only-wool-gust.json) · [point-only reverse](live/point-only-wool-reverse.json) · [final leather gust](live/leather-gust.json) · [reverse](live/leather-reverse.json) · [still](live/leather-still.json).

Reproduce with the [Godot fit](../../../response/live/snow_fit_512.gd), [capture](../../../response/live/snow_stress_512.gd), [point calibration](../../../response/live/fit_snow_probes_512.py), [patch fit](../../../response/live/patch_snow_probes_512.py), [probes](../../../response/live/snow_probes_512.json) and [independent audit](../../../response/live/audit_snow_512.py). Install the candidate in the isolated material stage, copy the response scripts and existing live-layer/triangle helpers into its response/live directory, then run each scenario from the candidate stage. The controller validates the library roster and fitted probe hash against the actual candidate; it fails closed on the approved original hash. The Godot stage material verifier, animation smoke, and independent CPU skin/BVH tests are not rendered target hardware benchmarks.
