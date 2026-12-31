# Birdfolk 631 / 632 / 641 / 642 — distinct cloth, edge, feather and scale regions

**Four additional isolated candidates, not replacements of the approved close
rigs.** The previous [Skeld and Stormkin trials](README.md) split the mixed
upper and lower body mesh. These Hearthbound and Merefolk plates use the
same verified compact procedure, but different authored source dyes, explicit
individual material intent, and their own coat/apron/wing/neck contact lists.

| Atlas and candidate | Body / edge triangles | Wing root plumage | Trousers / scale triangles |
|---|---|---:|---|
| [631 Pear Picker](../../../../veyr-wardrobe/plates/631.md) · [GLB](candidates/631.glb) | 556 linen / 64 linen | 860 | 982 / 796 |
| [632 Bell Founder](../../../../veyr-wardrobe/plates/632.md) · [GLB](candidates/632.glb) | 556 wool / 64 linen | 860 | 918 / 924 |
| [641 Channel Pilot](../../../../veyr-wardrobe/plates/641.md) · [GLB](candidates/641.glb) | 556 wool / 64 linen | 860 | 854 / 1,308 |
| [642 Bell Singer](../../../../veyr-wardrobe/plates/642.md) · [GLB](candidates/642.glb) | 556 silk / 64 silk | 860 | 918 / 924 |

The picker retains the dark olive bodice and yellow pear-pocket cloth
against the red embroidered vest. The founder retains the rust vest,
dark leather apron and blue-black wings; the edge is a conservative linen
binding, not a declaration of measured composition. The pilot retains her
navy wool proxy and signal mantle, the singer the ivory silk proxy and
separate blue-and-gold vine. For all, the living wing root and the scaled
tarsus are now separate physical material regions. The dyes were verified
against the actual geometry and the source region mappings in
`bird_first.body/lower` and `bird_original_men.anatomy`. No colour-only copy.

[Matched front quarter and segmentation](evidence/late-matched-front.jpg) ·
[Matched side](evidence/late-matched-side.jpg). Actual Blender reimport at
the same idle frame 18 and cameras. Diagnostic colours show distinct
regions, not replacement dye. The original drawing's natural plumage and
beak contours, eyes and feather layering are richer; the 631 bill reads
particularly thin in profile, and the 642 head and shoulders retain stylized
forms. This pass resolves material identity, not all anatomy and seams.
Cloth/fleece leather and embroidered overlays outside the two joined
meshes remain unchanged.

## Measurements and reproducibility

* Each candidate adds three material surfaces, with no increase in active
  triangle or vertex count. All original triangle corner attributes, binary
  prefix, joints and animation data preserved exactly. Per-ID proof:
  [631](evidence/631-partition.json), [632](evidence/632-partition.json),
  [641](evidence/641-partition.json), [642](evidence/642-partition.json).
* Blender 5.3.1 independent import, five clips / 227 sampled integer frames
  per source and trial: 454/454 matching world triangle section-poses per
  ID. 17,706 equal contact-pair/pose counts altogether (4,540 + 4,994 +
  4,086 + 4,086), including apron fold and button regions, foundry apron
  and side laces, signal mantle and wrap, throat lapels and reversible vine.
  [631](evidence/631-motion.json), [632](evidence/632-motion.json),
  [641](evidence/641-motion.json), [642](evidence/642-motion.json).
  Existing contacts are unchanged rather than falsely declared absent.
* [Static rig](evidence/late-static-rig.json) and
  [actual Godot 4.8 five-clip playback](evidence/late-godot-rig.log) passed.
* [Isolated binding test](evidence/late-binding-verification.json) withheld
  the four stale dependent distance pairs in the trial root only: 369 GLBs,
  8,522 surfaces, 10,940 checks, zero failures; eight formerly mixed
  slots resolved into twenty source-reviewed assignments. Existing
  approved assets and registry are unchanged.
* The four [candidate portrait builds](evidence/late-portrait-manifest.json)
  match the changed source hashes, pass [packed audit](evidence/late-portrait-audit.json)
  and [actual Godot import and playback](evidence/late-portrait-godot.log).
  This does not substitute the approved portraits or establish artistic
  or GPU performance approval.
* [Exact source commit/blob proof](evidence/late-source-proof.json).

From the wardrobe directory with Python/NumPy, Blender 5.3.1 and Godot 4.8:

```sh
python src/refine_birdfolk_material_late.py
for id in 631 632 641 642; do
  blender -b -t 2 --python-exit-code 1 -P src/audit_birdfolk_material_late.py -- "$id"
  blender -b -t 2 --python-exit-code 1 -P src/review_birdfolk_material.py -- "$id"
done
python src/stage_birdfolk_material_late.py "$APPROVED_ROOT" "$TRIAL_ROOT"
python materials/build_library.py --root "$TRIAL_ROOT" --skip-maps
python materials/tests/verify_registry.py --root "$TRIAL_ROOT"
```

Promotion requires external art review, dependent LOD/portrait/binding
rebuilds against each new digest, live-contact checks and actual rendered
hardware measurements. No game client changes.
