# 641 · Channel Pilot — swept brow feather refinement

[Original concept and motion](../../../../veyr-wardrobe/plates/641.md) ·
[Approved close rig](../../../rigged/641.glb) · [Approved distance pair](../../../lod/641.md).

The concept has long black swept crest, a dark low eye stripe and warm
pale crown feathers flowing into the cheek and throat. The original 3D
eyebrow protrudes like two bright white horizontal tabs. The six separate
brow feather islands are contracted toward their inner roots and slightly
toward the skull. The two short raised orbital ridges are lowered and
narrowed. Their colors shift from pale ivory to warm slate at the roots and
near-charcoal at the tips. Normals are transformed by inverse scale and
renormalized, not painted over the old geometry. Amber iris, dark pupils,
bill and long crest remain untouched.

[Same-camera, same-pose evidence](comparison.jpg): source above, candidate
below; front, quarter, profile at idle frame 18 and quarter at the
point-channel action frame 18. Actual rendered brow is smaller and darker,
less like a visor; it blends into the crest. The eyes still read as raised
amber beads, throat is too cylindrical with large stacked feather blocks,
crest is too rigid, and the cheek color boundary is too sharp compared to
the concept. This is a conservative alternate close candidate, not final
anatomy or facial grooming approval.

[Candidate GLB](641.glb), [rebuild source](../../../src/refine_gaze_641.py)
and [geometry evidence](geometry.json) show 225 changed split positions,
228 changed color vertices and span 261.19 → 217.75 mm. Eight altered islands,
identical triangle, vertex, surface counts, indices, UVs and skin. Actual
Blender independent [motion/contact audit](motion.json) using
[src/audit_gaze_631.py](../../../src/audit_gaze_631.py) restricts changed bytes
to the designated gaze attribute buffers and position bounds. All 227
authored poses including pointing channel, 37 unchanged other meshes per
pose, zero joint matrix difference, 8,399 named pair/pose comparisons,
8,172 equal pair counts and no newly intersecting named pairs.
Existing gaze/head attachment intersections remain; peak triangle pairs increase from 245 to 274 (crown contact stays 6). Not a penetration-depth
or continuous-contact audit. [Static rig](static.json) and
[Godot 4.8 five-clip playback](godot.log) pass. 

[Isolated changed-hash material binding](binding.json) and
[verification](binding-verification.json): 213 close rigs and 100 distance
pairs (413 imports, 8,554 surfaces, 11,280 engine checks, no failures).
The stale 641 distance pair was withheld from that trial only.
[Rebuilt portrait manifest](portrait.json), [packed audit](portrait-audit.json)
and [Godot playback](portrait-godot.log) pass at the candidate hash;
63,748 triangles, 2,865 fibre cards. Not an approved replacement portrait.
[Rebuild staging script](../../../src/stage_gaze_641.py) and
[matched render script](../../../src/review_gaze_641.py) are supplied.
Use the reproduction sequence in [631](../631-gaze/README.md) with ID
641 and the existing shared gaze audit. No approved model, distance,
material binding or portrait changed. The separately tested
[weather controller](../../../response/live/weather-641-fit.md) is bound
to the original close hash; this alternate would require re-fitting and
full combined validation before use. GPU and whole-character live gate
remain open.
