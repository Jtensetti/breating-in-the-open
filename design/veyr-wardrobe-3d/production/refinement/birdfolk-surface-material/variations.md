# Birdfolk variation plates — seven isolated semantic material refinements

These seven models are individual candidates for separately bound textiles,
armhole seams, feathers and scales. They are **not replacements** of the
verified close rigs or official portraits. The atlas and actual generator
dyes were read independently before each partition. All existing authored
geometry, weights, animation, original dye and UV corner data are retained.

| Plate / candidate | Coat / edge / wing root triangles | Trouser / scale triangles | Specific decision |
|---|---|---|---|
| [V106 Thermal Camera](../../../../veyr-wardrobe/plates/V106.md) · [GLB](candidates/V106.glb) | 556 canvas / 64 leather / 860 feather | 1,110 linen / 668 scale | Isolate the two brown cargo belts (128 leather triangles), rather than treating them as trouser cloth. Retain the plum collar and loaded cargo pockets. |
| [V206 Standard Bearer](../../../../veyr-wardrobe/plates/V206.md) · [GLB](candidates/V206.glb) | 556 wool / 64 embroidery / 860 feather | 1,046 linen / 668 scale | Night jacket, signal-gold trim and tawny plumage stay distinct; do not extend the gold treatment over living feathers. |
| [V306 Fanfare at the Gate](../../../../veyr-wardrobe/plates/V306.md) · [GLB](candidates/V306.glb) | 556 linen / 64 linen / 860 feather | 214 linen / 2,076 scale | Preserve the small trouser yoke beneath the embroidered bell skirt rather than treating the entire lower shell as scales. |
| [V114 Lookout](../../../../veyr-wardrobe/plates/V114.md) · [GLB](candidates/V114.glb) | 556 wool / 64 leather / 860 feather | 214 linen / 1,500 scale | Preserve the hidden trouser shell, storm coat collar and worn leather edge separately from blue-black plumage. |
| [V314 Chimney Sweep](../../../../veyr-wardrobe/plates/V314.md) · [GLB](candidates/V314.glb) | 556 linen / 64 linen / 860 feather | 918 linen / 924 scale | Both distinct waistcoat dyes belong to the same textile; the striped wing roots must not inherit the coat's fabric. |
| [V414 Honorary Admiral](../../../../veyr-wardrobe/plates/V414.md) · [GLB](candidates/V414.glb) | 556 wool / 64 embroidery / 860 feather | 918 linen / 796 scale | Navy cloth and gold edge retain different roughness/wetness responses; dark teal wing roots remain feathers. |
| [S106 Alarm over Haldren](../../../../veyr-wardrobe/plates/S106.md) · [GLB](candidates/S106.glb) | 556 canvas / 64 skin / 860 feather | 918 linen / 1,180 scale | The pale shoulder transition is exposed skin in the exact source palette, not leather or feather; separate rescue webbing remains unchanged. |

## Matched visual inspection

[Front](evidence/variant-matched-front.jpg) and [side](evidence/variant-matched-side.jpg)
are actual Blender reimports with the same pose, lighting and framing.
[Diagnostic regions](evidence/variant-partition.jpg) show the individual
face ownership, not new dye. V106 visibly has two leather cargo rings;
V306 and V114 retain short hidden textile yokes; V314's two cloth dyes
stay in the same garment region. The silhouettes remain faithful to the
existing rig. Compared with the atlas, the simplified beaks and eyes,
wing-root feather layering, coat seams and intricate headgear still need
dedicated close art work; this is a lossless semantic surface correction,
not that artistic sign-off. Region families are deliberately conservative
art proxies rather than measured textile compositions.

## Verification

- Exact geometry/corner attributes and five authored animation clips.
  Each [partition](evidence/V106-partition.json) has the per-ID SHA-256,
  dye and face counts; the candidates have 3 additional surfaces (4 for
  V106) without increasing active triangle or vertex counts.
- Blender 5.3.1 independent import: 227 integer frames per source and
  candidate, 454/454 matching world triangle section-poses for each ID.
  34,050 equal named pair-pose counts in total (4,313 + 4,540 + 4,540 +
  4,994 + 5,221 + 5,448 + 4,994). Existing intersections do not disappear.
  See per-ID motion reports, including [V106](evidence/V106-motion.json).
- [Static rig](evidence/variant-static-rig.json) and actual
  [Godot 4.8 five-clip smoke](evidence/variant-godot-rig.log): seven passed.
- [Trial bindings](evidence/variant-binding-verification.json): 395 GLBs,
  8,558 surfaces, 11,158 checks, zero failures. This isolated trial retains
  the 91 approved distance pairs at its source commit (none of these seven
  had accepted distance pairs). Actual official registry not replaced.
- [Candidate portrait manifest](evidence/variant-portrait-manifest.json),
  [packed audit](evidence/variant-portrait-audit.json) and
  [Godot playback](evidence/variant-portrait-godot.log): all seven rebuilt
  from their new candidate hashes and passed. These trial portraits are
  reproducible; official portraits remain unchanged.
- [Exact source proof](evidence/variant-source-proof.json).
- [Source partition](../../../src/refine_birdfolk_material_variations.py),
  [stage](../../../src/stage_birdfolk_material_variations.py),
  [motion audit](../../../src/audit_birdfolk_material_variations.py) and
  [matched render](../../../src/review_birdfolk_material_variations.py).

No continuous-clipping, full live weather, visual sign-off, rendered
hardware performance, or shipping approval is claimed.
