# Eight child upper-surface separation trials

The child rigs already have age-appropriate clothing. These are isolated
rigged candidates, not replacements for the approved close rigs. A joined
shoulder/sleeve/wrist/palm mesh previously tied fabric and the hands to the
same material response. Each source constructor and exact source dye census
identify the correct material boundary. This change allows independent
texture and environmental response for textile, skin and glove leather.
No anatomy, coverage, garment outline, rig, pose or animation is altered.

| Concept / cut | Candidate | Textile / distal triangles | Matched visual observation and remaining difference |
| --- | --- | ---: | --- |
| [313 On Frosty Ground](../../../../veyr-wardrobe/plates/313.md) | [GLB](candidates/313.glb) | 1836 / 284 skin | Red winter coat, crossed keeper cords, white mitten emblems and quilted knees. Concept's smaller antenna/hood silhouette and heavier boot fur remain simplified. |
| [323 Along the Herding Path](../../../../veyr-wardrobe/plates/323.md) | [GLB](candidates/323.glb) | 1836 / 284 skin | Coral field coat, cream hat, chin ties and cobalt trousers; coat seams and draping are smoother than the reference. |
| [343 First Spring Rain](../../../../veyr-wardrobe/plates/343.md) | [GLB](candidates/343.glb) | 1836 / 284 skin | Gold rain coat, marine shoulder flap, green sash. The reference's curled flyaways and detailed weatherproof panel junctions remain approximate. |
| [423 The First Riding Lesson](../../../../veyr-wardrobe/plates/423.md) | [GLB](candidates/423.glb) | 1516 / 604 leather | Dark green split riding coat, copper buttons, red hood, mask and brown trousers. Glove leather extends over the distal sleeve; the mask is much smoother than drawn. |
| [443 On the Canal Bridge](../../../../veyr-wardrobe/plates/443.md) | [GLB](candidates/443.glb) | 1516 / 604 skin | Ochre hood, teal capelet, green coat and pale wrapped sash. The dark visible hands/forearms are the source's skin dye, not glove leather; water-repellent cuff folds and mask surface detail remain simplified. |
| [523 By the Foal Paddock](../../../../veyr-wardrobe/plates/523.md) | [GLB](candidates/523.glb) | 1836 / 284 skin | Indigo button coat, hooked horns and buff trousers. Coat embroidered motifs, hair volume and tailored skirt folds remain approximate. |
| [533 On Bread Day](../../../../veyr-wardrobe/plates/533.md) | [GLB](candidates/533.glb) | 1836 / 284 skin | Green bell-sleeved bolero, cream gathered shirt, rust striped apron and bread pouch. Plaid weave and braids still need finer sculpting. |
| [543 Island Excursion](../../../../veyr-wardrobe/plates/543.md) | [GLB](candidates/543.glb) | 1836 / 284 skin | Gold cape, blue jacket with bars, red sash and tall boots. Cape folds and fringe are more angular than the concept. |

[Matched concept / original / candidate / diagnostic split](evidence/matched-review.jpg)
uses the same actual idle pose and camera for each comparison. Blue is a
temporary textile diagnostic; orange indicates skin or, on 423, glove
leather. It is not a new dye. See individual source/candidate/partition JPGs.
The source constructor for 423 explicitly remaps LINEN to HIDE and emits HIDE
digits; 443 remaps LINEN to skin on the exposed forearm. The other six use
the distal skin rings and palm caps from the shared upper constructor.
The original color differences between all eight outfits remain intact.

## Evidence and reproduction

- [Split source](../../../src/refine_child_material_other.py),
  [motion/contact audit](../../../src/audit_child_material_other.py),
  [matched render source](../../../src/review_child_material_other.py).
  Exactly 2,120 triangles per joined section, no additional active
  triangle or vertex, one additional surface for each candidate.
  All positions, normals, UVs, colors, joint indices and weights match
  per source triangle corner; the original buffer remains as a byte-exact
  prefix. The extra compact accessors increase total file size.
- [Exact checked source tree records](evidence/source-proof.json), with original
  concept image/text, close GLB and source constructor blobs verified against
  the start commit. The per-ID partition JSONs give the source and candidate
  SHA-256, full dye census and exact partition. [Static rig](evidence/static-rig.json)
  and [Godot 4.8 five-clip import/motion](evidence/godot-rig.log) pass (8/8).
- Actual Blender 5.3.1 independent imports yield exact 1-micrometre-quantized
  world triangle multisets on 227/227 integer frames per child, 1,816 total.
  All 22,246 selected contact-pair/pose counts are identical. These include
  fingers, bindings, sleeve openings, wing roots, skirts, horns, hoods,
  braids, pouch and loaf as applicable. Existing overlaps are retained,
  not repaired; this is not continuous physical contact.
- [Isolated staging script](../../../src/stage_child_material_other.py),
  [changed-hash bindings and Godot material verification](evidence/binding-verification.json):
  213 close rigs and 93 current pairs (399 imports, 8,519 surfaces,
  11,171 checks, zero failures). Eight stale candidate-dependent distance
  pairs excluded only from the trial. Source-reviewed family is skin or
  glove leather; linen is a conservative proxy for the retained mixed textiles.
- [Rebuild wrapper](../../../src/rebuild_child_portraits_other.py),
  [new portrait manifest](evidence/portrait-manifest.json),
  [packed audit](evidence/portrait-audit.json) and
  [Godot playback](evidence/portrait-godot.log). Eight portraits rebuilt from
  the changed hashes, no packed audit errors and all clips imported. For 523
  and 533 the stale tailored overrides were deliberately disabled for this
  isolated trial; the accepted portrait files and inputs are unchanged.
  All eight still have inherited backfacing normals (see counts per ID);
  those are not an art approval. 533 additionally has 976 fibre cards.

Run the four child scripts against the immutable wardrobe root; provide the
isolated stage root to materials/build_library.py --skip-maps and
materials/tests/verify_registry.py. The portrait wrapper accepts the existing
portrait/hero source directory and the existing build.py CLI arguments; use
the isolated root, its materials, the base GLB masters, an empty tailored
folder, the compiled occlusion library, and the eight IDs above. The full
portrait CLI audit expects all 213 IDs; use its one() function for the
eight model records, then run rig_smoke.gd against the portrait folder.

No full weather, GPU performance, portrait art or promotion approval.
Approved rigs and their corresponding distances and material bindings
remain unchanged. Next: review directional weave, individual embroidery,
mask shading, eyes, hair, folded cuffs and authored intersections; rebuild
dependent distances and portrait before promoting any candidate.
