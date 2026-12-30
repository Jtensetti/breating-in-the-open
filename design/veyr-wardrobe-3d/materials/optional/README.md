# Optional material masks for joined close surfaces

This experiment is off by default. It leaves the original GLBs, library, binding table and review queue unchanged. Run the normal library first. A shared mask adapter can then replace only the 56 reviewed two-profile slots on 38 plates. The baseline still records all 68 mixed surfaces as pending review.

## How to try it

Use the same verified file SHA as the initial library bind. Keep one adapter per library and reuse it across the actor pool. Call `attach` before any optional skin consolidation.

```gdscript
const PaletteMasks = preload("res://materials/optional/palette_masks.gd")
var masks := PaletteMasks.new()
# Once per close actor, after a successful library.bind()
var changed := masks.attach(library, binding, plate, sha)
# Optional next step after attaching the masks
var batch_data := batcher.attach(actor, binding)
# Restore in reverse order when changing the wardrobe
if not batch_data.is_empty():
    batcher.detach(binding)
if changed > 0:
    masks.detach(binding)
```

Attachment returns zero without changing the actor if the slot contract, source hash, imported triangle count or imported colour partition fails validation. The adapter only touches slot 0 on listed opaque surfaces with the original composite override. The shader uses the same weather and wear instance indices as the base shader. Masking affects visible surface response only. Physics and contact lookup still use the baseline family.

## Evidence and limits

The sidecar stores plate hashes, source references, linear colour tests, expected triangle counts, main and accent profiles and UV repeats. The builder checks disjoint dye sets and requires all three vertices of a triangle to agree. The runtime validates these tests against Godot's imported mesh colours before changing any material. All existing surfaces, bones and weights stay in place. The mask shader uses a flat vertex flag and a single selected detail sample per fragment.

The current set covers 83,644 triangles, including 35,548 accent triangles. Examples include skin under sleeves, scales below trouser hems and wing coverts next to coat panels. The untouched twelve slots are four complex portraits (321, 541, 941, V303), six V116 lamellar rows with ambiguous panel pigments, the V106 leg with a third leather band and the V406 torso where garment and wing share ivory. They require more than the current two-family dye test.

The batcher skips nodes using the optional shader, leaving their individual material choices intact. This may raise draw calls compared with batching those nodes under a generic composite. Cache use and GPU time must be measured on target hardware. Real renderer tests must also confirm colour space, transition seams, weather and normal maps before shipping. The headless test checks shader uniform reflection, imported masks, stale-hash refusal, weather parameter updates, consolidation and restoration. It cannot certify rendered appearance or GPU timing.

## Reproduce

From the project directory containing `materials/`, supply the path to the folder containing `rigged/`.

```sh
python materials/optional/build_masks.py /path/to/wardrobe
godot --headless --script materials/optional/test_masks.gd -- /path/to/wardrobe
```

Rebuild after generating standard bindings. Existing palette hashes must match the inputs. If a reviewed asset changes, inspect its source, colours and triangle boundaries again before updating the tracked palette. When the baseline weather shader changes, port its weather equations to this optional shader before visual comparison.
