# Optional material masks for joined close surfaces

This experiment is off by default. It leaves the original GLBs, library, binding table and review queue unchanged. Run the normal library first. A shared mask adapter can then replace only the 68 source-reviewed two- or three-profile slots on 42 plates. The baseline still records all 68 mixed surfaces as pending review.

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

The sidecar stores plate hashes, source references, linear colour tests, expected triangle counts, main, accent and optional third profiles and UV repeats. The builder checks disjoint dye sets and requires all three vertices of a triangle to agree. The runtime validates these tests against Godot's imported mesh colours before changing any material. All existing surfaces, bones and weights stay in place. The mask shader uses flat per-triangle profile flags and a single selected detail sample per fragment.

The current set covers 94,146 triangles, including 40,587 accent and 530 third-profile triangles. Examples include skin under sleeves, scales below trouser hems and wing coverts next to coat panels. 68 of 68 mixed slots now have some optional source-reviewed separation, with the original 68 still queued for art review.

### Seven additional slots

- **V106 · Joined legs and scaled ankles:** the exact authored pattern uses CHALK for the trousers, two separate scale pigments for the bare lower legs and LEATHER for the two horizontal bands. The three-profile separation maps 1,110 linen, 668 scale and 128 leather triangles, without modifying or splitting the skin. Source: `src/bird_women.py` lines 40–44 and 149–192.
- **V116 · six lamellar rows:** the original maker explicitly assigns leather to the first panel of each row and ivory to the right central panels. Preserve all uncertain darker/colored panels and edging as a neutral composite instead of guessing. The left rows each have 36 leather and 180 neutral triangles; the right rows each have 36 ceramic/ivory, 36 leather and 144 neutral triangles. Original metal hardware primitives are unchanged. Source: `src/v116.py` lines 10 and 75–86.

[Same-pose rendered partition review](mask-review-V106-V116.jpg) shows the reimported isolated named sections at frame 18 of idle, in two angles. Columns: authored dyes front, diagnostic mask front, authored dyes 45°, diagnostic mask 45°. Rows: V106 trousers/ankles; V116 lamellar panels. Diagnostic colors are deliberately exaggerated to reveal boundaries: blue linen, green scales, orange leather, purple ivory/ceramic and grey neutral composite. This is a Blender visual check of the actual assigned triangle partition, **not** a Godot weather-shader render. The image's triangle counts are checked by [the render script](render_mask_review.py).

### Five further source-reviewed partitions

- **321, 541, 941, V303 · Portrait:** the authored base skin and the distinct sclera/highlight pigments are now isolated from the rest of the mixed face. Source: `m321.py:70-144`, `m541.py:7` + `court.py:36-108`, `m941.py:29-47` + the same court portrait, and `finish_v303.py:29,68-92`. The exact triangle counts are 775/55, 1,320/84, 368/19 and 1,264/136 skin/eye respectively. Lips, brows, iris, shadow, cheek markings and any other non-distinct pigments deliberately remain conservative composite; white highlights are not a claim that the iris is correctly material-separated. The V303 high-impact eye and skin pigments come from the approved fitted export, not the pre-fit photograph.
- **V406 · Joined chest and wing roots:** `bird_women.py:32-49,94-126` establishes OCEAN as the deep blue coat. It maps 428 linen triangles; the 1,052 remaining IVORY triangles are shared by the coat and wing coverts, so remain neutral composite. Do not classify their material from pigment alone.

[Reimported source and diagnostic partitions](mask-review-portraits-V406.jpg) show the four portrait rows and V406 torso, each at idle frame 18 viewed front and 45 degrees. Orange skin and cyan sclera/highlight distinguish the source-confirmed surface families; blue linen and grey composite show V406's unresolved shared ivory. The [render script](render_mask_review_portraits.py) checks all assigned triangle counts; the Godot [regression](../evidence/mask-test.txt) independently imports all 68 slots across 42 actors, including eight three-profile masks, with zero failures. This is sampled material-mask evidence, not actual shader weather render or final face-art approval.

All 68 mixed slots now have some accepted optional source-reviewed partitioning, but not all triangles within them are semantically isolated. The ambiguous six V116 lamellar row regions, remaining facial composite (iris, lips, shadows and markings), and V406 shared ivory still require geometry/material-boundary authoring. Real shader rendering and final art approval remain outstanding for all mixed slots.

The batcher skips nodes using the optional shader, leaving their individual material choices intact. This may raise draw calls compared with batching those nodes under a generic composite. Cache use and GPU time must be measured on target hardware. Real renderer tests must also confirm colour space, transition seams, weather and normal maps before shipping. The headless test checks shader uniform reflection, imported masks, stale-hash refusal, weather parameter updates, consolidation and restoration. It cannot certify rendered appearance or GPU timing.

## Reproduce

From the project directory containing `materials/`, supply the path to the folder containing `rigged/`.

```sh
python materials/optional/build_masks.py /path/to/wardrobe
godot --headless --script materials/optional/test_masks.gd -- /path/to/wardrobe
blender -b -t 3 --python-exit-code 1 -P materials/optional/render_mask_review.py -- "$PWD" /tmp/mask-review-V106-V116.jpg "$PWD/src"
blender -b -t 3 --python-exit-code 1 -P materials/optional/render_mask_review_portraits.py -- "$PWD" /tmp/mask-review-portraits-V406.jpg "$PWD/src"
```

Rebuild after generating standard bindings. Existing palette hashes must match the inputs. If a reviewed asset changes, inspect its source, colours and triangle boundaries again before updating the tracked palette. When the baseline weather shader changes, port its weather equations to this optional shader before visual comparison.
