# 632 · The Bell Founder — lower throat plumage

[Concept sheet and motion brief](../../../../veyr-wardrobe/plates/632.md) ·
[Approved close rig](../../../rigged/632.glb) · [Approved distance pair](../../../lod/632.md).

The corvid concept's grey-blue throat bib breaks into tapered feathers,
whereas the actual model has six bright, tooth-like pale feathers in a
row. The lower front islands of `Nape feathers` are separately identified
from exact source geometry and source vertex colour. Compress each vane's
lateral width by 22%, taper the length by three tiers, keep its upper roots
anchored, and replace the chalk tone with a dark slate root-to-steel-tip
gradient. The rest of the blue-black mantle, swept crest, hooked beak and
gold eyes remain unchanged. Correct changed normals using inverse scale.

[Matched four-view comparison](comparison.jpg): source above, candidate
below; front, quarter and profile at the exact same idle frame and quarter
during the authored mould bend. The bib reads less like teeth; narrower
and staggered feather tips follow the dark mantle more naturally. The
shape still looks too necklace-like and the eyes too simple, with angular
pupils and a largely bald crown. More continuous facial and throat
feather layering, real socket detail and physical seams remain necessary.
This is one conservative, separate close trial, not an art approval.

## Geometry and tests

[Candidate GLB](632.glb) · [Rebuild source](../../../src/refine_throat_632.py)
· [Geometry report](geometry.json). Six distinct islands, 107 altered
split positions and colour vertices, peak displacement 11.46 mm.
Unchanged counts (13,432 triangles, 13,847 vertices, 48 surfaces),
indices, UVs, weights, joint matrices, animation and all other sections.
Exact buffer audit limits differences to the three nape attributes and
position bounds.

[Actual Blender 5.3.1 independent import](motion.json) covers all five
clips and 227 integer frames, 43 unchanged other mesh sections per pose,
and 9,761 named pair/pose comparisons. No newly intersecting named
pairs; 9,534 equal counts, existing nape/head maximum decreases from
216 to 215 and nape/bill remains 23. These are existing connected
anatomical feather contacts, not continuous or self-intersection proof.
Joint matrix max absolute delta zero. [Static rig](static.json) and
[actual Godot 4.8 five-clip smoke](godot.log) pass.

[Rebuilt candidate binding](binding.json) isolated the stale dependent
632 distance pair from a 91-pair snapshot; the two exact-source leather
calf strap overrides remain valid because their bytes are unchanged.
[Engine verification](binding-verification.json): 393 GLBs, 8,534
surfaces (236 preserved, 8,298 replaced), 11,120 checks, zero failures.
[Regenerated portrait](portrait.json) (60,464 triangles, 52 joints,
780 animation channels, 2,557 added fibre cards) matches the candidate
hash and passed [packed audit](portrait-audit.json) and
[actual Godot playback](portrait-godot.log). [Exact source proof](source-proof.json).

This candidate starts from the approved rig independently of the earlier
[material partition](../birdfolk-surface-material/hearthbound-merefolk.md)
and [live sash controller](../../../response/live/weather-632-fit.md).
Do not combine the trial bindings or use the weather guard with this new
source hash until the combined variant passes fresh tests. Official
assets, bindings, distances and portraits remain unchanged.

## Reproduce

Use the sequence in the [631 gaze trial](../631-gaze/README.md), replacing
the model ID with 632, `refine_gaze_631.py` with
[`refine_throat_632.py`](../../../src/refine_throat_632.py),
`audit_gaze_631.py` with [`audit_throat_632.py`](../../../src/audit_throat_632.py),
`review_gaze_631.py` with [`review_throat_632.py`](../../../src/review_throat_632.py),
and `stage_gaze_631.py` with [`stage_throat_632.py`](../../../src/stage_throat_632.py).
The refine script takes three positional paths: source, candidate and
geometry report; the stage creates a separate registry.
