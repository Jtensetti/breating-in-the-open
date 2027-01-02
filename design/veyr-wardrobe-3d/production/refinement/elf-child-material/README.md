# Elf-child upper-surface separation: four isolated candidates

These are real packed, rigged, independently importable GLBs for the four child
plates, **not replacements for the accepted close rigs**. The source meshes join
shirt, sleeves, wrist and palm into one surface. Treating the entire surface as
textile gives the hands fabric response; treating it as skin loses the textile.
The authored element-level dyes prove the skin partition. The original patterns,
coverage, proportions and all five animation clips remain intact.

| Plate / concept | Candidate | Exact source textile / skin triangles | Individual visual notes |
| --- | --- | ---: | --- |
| [113 The Road to School](../../../../veyr-wardrobe/plates/113.md) | [GLB](candidates/113.glb) | 1,836 / 284 | Cream gathered sleeves, red edging, ochre cape, red pants and Y-straps. Hood appears too stiff and the concept's mitten shapes still read small. |
| [123 On a Foal’s Back](../../../../veyr-wardrobe/plates/123.md) | [GLB](candidates/123.glb) | 1,836 / 284 | Teal jacket, gold loop trims, cream cuffs, brown hat and two braids maintain Stormkin identity. Hat brim is smoother and trousers have fewer folds than concept. |
| [133 The First Apples](../../../../veyr-wardrobe/plates/133.md) | [GLB](candidates/133.glb) | 1,836 / 284 | Ochre waistcoat, brown jacket and striped apron remain distinct. Curls and wooden clogs are simplified; the face is still stylized. |
| [143 At the Lock Gate](../../../../veyr-wardrobe/plates/143.md) | [GLB](candidates/143.glb) | 1,836 / 284 | Blue toggle coat, pale sash and gold-covered hood retain Merefolk identity. Cape is more geometric than the reference and the face/eyes need further close-up sculpting. |

The skin dye exactly matches four distal arm rings and palm caps in
[elf_children.py](../../../src/elf_children.py). Compact per-surface accessors
retain all original triangle corner positions, normals, UVs, colors, joint indices
and weights. The combined vertex count is unchanged; one more active surface per
figure. The source binary remains as a byte-exact prefix, so file byte count
increases even though the active vertex count does not. No new shape, texture or
anatomical coverage is claimed. The fabric slot uses linen as a conservative
proxy, not a proof of fibre composition; trims remain textile.

[Matched renders](evidence/matched-review.jpg) show original and candidate at
the same idle frame 18 and camera. Bottom row isolates the actual split with
diagnostic blue textiles and orange skin. Comparing to the original four-view
concepts, the major wardrobe cues remain readable; stylized eyes, hair details,
seams, drape and existing intersections need further work. The exact visual
dyes were not altered.

## Reproduce / verify

- [Split source](../../../src/refine_child_material.py),
  [motion audit](../../../src/audit_child_material.py),
  [visual review](../../../src/review_child_material.py),
  [isolated stage](../../../src/stage_child_material.py).
- Four [Godot rig results](evidence/godot-rig.log) and [static checks](evidence/static-rig.json)
  passed. Blender 5.3.1 found exact 1-micrometre-quantized world-space triangle
  multisets for 227/227 poses on **each** child across the five clips, and all
  7,037 targeted contact-pair/pose counts identical. Existing contacts were
  retained, not repaired. See each per-ID motion and partition JSON for details.
- [Binding verification](evidence/binding-verification.json): actual isolated
  complete 213-close + 62 current-distance-pair library verified in Godot 4.8
  (337 imports; zero failures). Four source-reviewed skin/textile assignments
  preserve all other material slots. The four obsolete distance pairs were
  excluded from this trial; do not merge trial bindings into the approved
  inventory.
- Rebuilt four portraits at the changed candidate hashes using the existing
  portrait pipeline; [manifest](evidence/portrait-manifest.json),
  [packed audit](evidence/portrait-audit.json), [Godot smoke](evidence/portrait-godot.log).
  All packed audits and five-clip imports passed. Portrait files are reproducible
  rather than duplicated here. Source-backfacing normals still observed on 113
  and 143. This is not portrait art approval.

No GPU benchmark, real weather test or promotion. Keep the current accepted
rigs/LODs, rebuild their dependent bindings only from accepted hashes. Next
candidate work: review directional weave/cuff trim and remaining face/hair
surfaces, fit and stress actual cloth motion and appropriate contacts per child,
then regenerate and audit distance tiers and portrait if promoting a new close
hash. This directory is entirely outside the game client.
