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
