# 631 · The Pear Picker — conform the upper gaze plumage

[Concept sheet and motion brief](../../../../veyr-wardrobe/plates/631.md) ·
[Approved close rig](../../../rigged/631.glb) · [Approved distance pair](../../../lod/631.md).

In the original drawing the scarlet swept crest, long straight narrow bill,
dark eye patch and short reddish cheek stripe define the head. In the actual
close rig the dark brow feathers project visibly sideways like a visor,
especially in frontal view. The bill is retained because its length is
intentional. The six brow-feather islands are individually contracted towards
their inner roots and reduced vertically. Each ochre upper ridge becomes a
lower dark-brown orbital ridge. Feather vertex tint shifts from warm charcoal
at each root to darker tips. Correct the changed normals with the inverse
transpose. The result is a more compact eye silhouette, not a reconstruction
of the drawn feather detail.

[Matched four-view comparison](comparison.jpg): source above, candidate below;
front, quarter and profile at the exact same idle frame and quarter at the
pear-pocket action frame. In the comparison the brow no longer projects as
far from the skull and remains legible around the eye. Exact concept is a
stylized plumage illustration; the model still reads too geometrically and
the eyes are still shallow, with angular pupils. Dense directional facial
feathers, eye socket shape, head-to-throat material transitions and realistic
facial proportions still need sculpt/review. This is a conservative alternate
close candidate, not art approval. The separate
[material-partition candidate](../birdfolk-surface-material/hearthbound-merefolk.md)
and this candidate each start from the immutable approved source. Do not mix
their bindings; a combined variant would need explicit merge and revalidation.

## Actual geometry and deformation

[Candidate GLB](631.glb), [rebuild source](../../../src/refine_gaze_631.py), and
[geometry report](geometry.json). Eight affected islands, 222 changed split
positions and 228 changed colour vertices. Span across outer brow tips
241.96 → 190.75 mm; maximum individual displacement 25.95 mm.
Unchanged counts (14,116 triangles, 15,744 vertices and 42 surfaces), indices,
UVs, skin, animation and all other mesh and material data. Byte-level proof
limits changes to three gaze attribute buffers and position bounds.

[Independent Blender 5.3.1 import audit](motion.json): all five authored clips
including pear-pocket opening, 227 frames, 41 unchanged other mesh sections
per pose; exact identical other section/world matrices and zero difference
in joint matrices. 9,307 named pair/pose comparisons between gaze and all
other sections, with 9,080 equal intersection counts and zero newly
intersecting named pairs. The orbital assembly is embedded in the head in
both builds; the maximum existing gaze/head triangle-pair count rises from
232 to 252 (all other pairs clear). This is intentional overlap, not a complete
self-intersection or penetration-depth audit. No claim that every intersection
has been improved. [Static rig](static.json) and [actual Godot 4.8 five-clip
playback](godot.log) pass.

[Exact changed-hash material binding](binding.json) was independently rebuilt
against the approved 87-pair snapshot, withholding only the stale dependent
631 pair in the isolated root. [Engine verification](binding-verification.json):
385 assets, 8,526 surfaces, 11,056 checks, zero failures. The
[regenerated portrait manifest](portrait.json), [packed audit](portrait-audit.json)
and [Godot playback](portrait-godot.log) match the candidate input hash
(63,816 triangles, 54 joints, 810 animation channels, 2,141 fibre cards).
The portrait is reproducible and is not promoted or asserted to match concept.
The currently approved bindings, portrait, distance cuts and GLB remain intact.
No rendered GPU or complete live weather/contact approval.

## Reproduce

From the wardrobe directory, on the immutable approved source:

```sh
D=$(mktemp -d)
python src/refine_gaze_631.py rigged/631.glb "$D/631.glb" "$D/geometry.json"
blender -b -t 2 --python-exit-code 1 -P src/review_gaze_631.py -- "$PWD/rigged/631.glb" "$D/631.glb" "$D/views"
blender -b -t 2 --python-exit-code 1 -P src/audit_gaze_631.py -- "$PWD/rigged/631.glb" "$D/631.glb" "$D/motion.json"
python src/validate_rig.py "$D/631.glb" --json "$D/static.json"
godot --headless --script "$PWD/rig_smoke.gd" -- "$D"
python src/stage_gaze_631.py "$PWD" "$D/trial" "$D/631.glb"
python "$D/trial/materials/build_library.py" --root "$D/trial" --skip-maps
python "$D/trial/materials/tests/verify_registry.py" --root "$D/trial"
g++ -std=c++17 -O3 -fPIC -shared portrait/hero/occlusion.cpp -o "$D/occlusion.so"
python portrait/hero/build.py --root "$D/trial" --masters "$PWD/glb" --tailored "$D/trial/empty-tailored" --materials "$D/trial/materials" --lib "$D/occlusion.so" --out "$D/portrait" --jobs 1 631
godot --headless --script "$PWD/rig_smoke.gd" -- "$D/portrait"
```

For the one-figure packed audit, use `portrait/hero/audit.py`'s `one` function
with the trial close GLB, output portrait GLB, record from portrait.json,
master folder and empty tailored folder. The full command-line audit is
intentionally restricted to the complete 213-ID build.
