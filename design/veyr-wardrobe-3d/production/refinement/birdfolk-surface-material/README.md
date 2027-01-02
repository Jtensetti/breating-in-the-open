# Birdfolk 611 / 612 / 621 / 622 — textile, feather and scale separation

**Candidate assets, not replacements of the approved close rigs.** The original
models combine the jacket and wing bases into one dyed surface, and the trousers
and living tarsus into another. Their different wind, moisture and wear responses
cannot be bound independently. These four individually inspected adult outfits now
have explicit, compact indexed material regions, preserving their original dye,
geometry, UVs, normal and skin attributes, rig and animations.

| Plate and GLB | Garment body / edge | Plumage | Trouser / scaled tarsus triangles |
|---|---|---|---|
| [611 Mountain Rescuer](../../../../veyr-wardrobe/plates/611.md) · [candidate](candidates/611.glb) | 556 wool / 64 linen | 860 | 982 / 668 |
| [612 Shaft Guard](../../../../veyr-wardrobe/plates/612.md) · [candidate](candidates/612.glb) | 556 linen / 64 wool | 860 | 918 / 924 |
| [621 Herd Scout](../../../../veyr-wardrobe/plates/621.md) · [candidate](candidates/621.glb) | 556 linen / 64 linen | 860 | 854 / 1,052 |
| [622 Winter Migration](../../../../veyr-wardrobe/plates/622.md) · [candidate](candidates/622.glb) | 556 wool / 64 linen | 860 | 918 / 924 |

The Skeld rescue vest retains its red quilt dye and cream webbing, the shaft
guard keeps ochre and fleece against a white feather head, the Tavara scout keeps
the emerald coat and gold fittings, and the migration coat remains navy with
brass and a red sash. The tarsus is now a separate scale response rather than
cloth. These family assignments are authoring proxies, not laboratory material
measurements. The exact source dye partition is documented per ID:
[611](evidence/611-partition.json), [612](evidence/612-partition.json),
[621](evidence/621-partition.json), [622](evidence/622-partition.json).
All four add three surfaces without increasing active vertex or triangle totals.

## Review and verification

[Matched front quarter and segmentation](evidence/matched-front.jpg) ·
[Matched side](evidence/matched-side.jpg). Both candidates and approved assets
were actually reimported and rendered at idle frame 18 using identical cameras.
The diagnostic blue/green/orange/yellow show the garment, feathers, scales and
edge, not proposed dye changes. The reviewed concept plates still show more
organic feather layering, expressive eyes and tailored seams than the current
stylized models. This pass only resolves those two mixed material surfaces each;
it does not assert art-director approval, better feather sculpting or all seams.

* Blender 5.3.1 independent import: 454/454 matching world triangle section-poses
  per ID on the five authored clips (227 frames per rig). 18,387 named
  contact-pair/pose counts identical between source and candidate.
  [611](evidence/611-motion.json), [612](evidence/612-motion.json),
  [621](evidence/621-motion.json), [622](evidence/622-motion.json).
  Existing contacts are retained, not claimed removed.
* [Static rig inspection](evidence/static-rig.json) and
  [Godot 4.8 import and five animations](evidence/godot-rig.log): four candidates
  verified. The binary original buffer prefix and all skin and animation data
  match, and each original triangle corner attribute is preserved exactly.
* [Material rebind](evidence/binding-verification.json): independent full-stage
  registry rebuilt for the candidates, withholding their four stale distance
  pairs in that trial stage. 351 assets / 8,504 surfaces, 10,796 checks, zero
  failures. Eight mixed slots replaced by twenty source-reviewed slots. No
  changes to active registry, approved distances or close hashes.
* [Rebuilt portrait manifest](evidence/portrait-manifest.json) and
  [packed portrait audit](evidence/portrait-audit.json), plus
  [Godot reimport](evidence/portrait-godot.log): four trial portraits recreated
  against candidate hashes. This evidence does not substitute the active portrait
  assets or establish artistic portrait approval.
* [Exact source commit and blob proof](evidence/source-proof.json).

## Rebuild

Run from the wardrobe directory with Python/NumPy, Blender 5.3.1 and Godot 4.8.
Use [the deterministic splitter](../../../src/refine_birdfolk_material.py),
[Blender comparison](../../../src/audit_birdfolk_material.py),
[matched camera review](../../../src/review_birdfolk_material.py), and
[isolated staging script](../../../src/stage_birdfolk_material.py).

```sh
python src/refine_birdfolk_material.py 611 612 621 622
for id in 611 612 621 622; do
  blender -b -t 2 --python-exit-code 1 -P src/audit_birdfolk_material.py -- "$id"
  blender -b -t 2 --python-exit-code 1 -P src/review_birdfolk_material.py -- "$id"
done
# Approved registry root with all currently accepted source assets:
python src/stage_birdfolk_material.py "$APPROVED_ROOT" "$TRIAL_ROOT"
python materials/build_library.py --root "$TRIAL_ROOT" --skip-maps
python materials/tests/verify_registry.py --root "$TRIAL_ROOT"
```

Promotion requires art review, regenerated and reverified dependent distance,
portrait and material assets, and live calibration against each new digest.
No GPU performance claim and no client changes.
