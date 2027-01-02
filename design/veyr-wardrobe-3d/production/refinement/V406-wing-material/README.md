# V406 — First Voice of the Opera, exact material partition trial

[Atlas and motion brief](../../../../veyr-wardrobe/plates/V406.md) · [four-view reference](../../../../veyr-wardrobe/images/merefolk/V406.png) · [accepted close rig](../../../rigged/V406.glb) · [trial GLB](V406.glb) · [same-pose review](review.jpg)

Merefolk Birdfolk adult singer from the Rookery Stair. The opera silhouette is a white crest, narrow bill, red earrings, a copper drape caught at a sunburst pin, and a fitted dark-blue embroidered corset with a white tail. The final-note motion sweeps a wing out while the copper silk stays at the pin and clear of the white tail. Inspected the original concept PNG (Git blob `e6f7595d3489fc4d3d47e32a7a2912bf496ea425`) and plate text at branch commit `c1fef84407b9b691025bfc197978a7f760da0b25`. The current playable look is still stylized: round eyes, blockier crest, simplified bill, large embroidery and less drape detail than the concept. This trial does not claim to fix those.

## Design decision and actual edit

The original 1,480-triangle `Joined chest and wing roots` is one neutral composite surface; both the upper breast and wing roots use the same ivory dye, so the palette heuristic cannot recover the authored region boundary. In [bird_women.py](../../../src/bird_women.py), `body(3)` constructs the torso first (258 polygons), then two wing roots (450 polygons). The [Blender source probe](../../../src/source_faces_V406.py) regenerates those exact polygon coordinates and colours. The [partition tool](../../../src/refine_material_V406.py) compensates for the measured rest-space vertical translation of −0.619650 mm; maximum source vertex mapping residual is 0.00001536 mm. Every exported triangle maps to one and only one authored polygon, and every corner dye matches the source. It appends three index groups, keeping all original BIN bytes and all position, normal, UV, dye, joint and weight accessors unchanged. All triangle indices occur exactly once across the three groups.

| Region | Triangles | Material | Rationale |
|---|---:|---|---|
| Ocean-blue fitted torso | 428 | linen, UV repeat 64 | Keep the blue dye and gold scroll overlays distinct from plumage. |
| Ivory upper breast | 128 | feather, UV repeat 32 | In the illustration the white exposed chest continues up into the throat plumage above the corset. The authored torso identity proves where it is; **assigning it feather rather than linen is a conscious art interpretation**, not an assertion that the source named the material feather. |
| Ivory wing roots | 924 | feather, UV repeat 32 | Exact source wing-root identity, separate from the body despite identical ivory pigment. |

The initial two-part trial assigned all torso triangles to linen. Visual comparison with the concept showed the white upper breast should read as plumage; rejected that trial and built the three-part version. The review sheet shows unchanged original dye in two identical source/trial poses, and a deliberately exaggerated blue/green/amber diagnostic of the actual partition (not the in-game colours). The two feather surfaces currently share the same profile resource; their separation retains explicit source region identity for subsequent UV/feather direction work. The extra two submitted surfaces add draw-call potential, and the per-surface accessor count increases by 2,190 because the original attributes are shared rather than compacted. There are still exactly 17,654 triangles; no geometry, skin or animation change. The trial is a separate file, not a replacement for the verified rig.

## Measured checks

- [Face provenance and exact binary proof](partition.json): 1,480 unique matches, 1,480 exact source dyes, original 1,495,996 BIN bytes preserved, triangle multiset exact, all original skin/animation bytes retained.
- [Blender actual imported motion](motion.json): all 227 poses at 30 Hz across 5 clips have identical quantized world-space triangles for the split region (1 µm quantization). 15 selected pairs × 227 = 3,405 equal BVH intersection counts. No new named contacts. Copper silk vs each tail fan, train, wing fans and coverts: no intersections in the selected samples. Silk/pin connection, chest/scrolls and chest/coverts overlap in source and trial and are documented, not treated as physical clearance.
- [Static rig validator](validator.json) and [Godot smoke](godot-smoke.log): 52 joints, 39 meshes, five verified moving clips. [Godot actual material + motion](godot-material-motion.json): 11,804 joint-pose comparisons, max translation/basis error zero; actual imported triangle counts 428/128/924 and profile resources linen/64/0, feather/32/0, feather/32/0. 227 normalized wet/frost/dry state updates during authored animation, no errors; stale original digest rejected with no mutation. Headless state verification is not live wind, cloth/contact simulation, GPU shader compilation or rendered appearance.
- [Isolated binding proof](stage-proof.json), [trial V406 binding](binding.json), [full staged material verifier](stage-verify.log): using 48 distance pairs and all 213 close rigs, substituted only this trial, 309 actual Godot imports, 10,448 checks, 0 failures, 8,450 surfaces. The active material registry remains bound to the approved source; no stale optional mask or physical-chain registration was silently promoted.
- [Portrait build manifest](portrait.json), [single-ID source/output binary audit](portrait-audit.json), [Godot portrait smoke](portrait-smoke.log): 71,928 triangles, 2,647 fibre cards, all 780 animation channels and 52 joints retained; zero audit errors. One existing back-facing vertex-normal warning in right copper silk (triangle 339). Portrait remains a generated product and was not promoted.

## Reproduce

From the complete 3D wardrobe directory, a fresh isolated output under a scratch path; Blender 5.3.1, Python/NumPy/SciPy and Godot 4.8:

```sh
D=$(mktemp -d)
blender -b -P src/source_faces_V406.py -- "$D/source-faces.json"
python src/refine_material_V406.py rigged/V406.glb "$D/V406.glb" "$D/partition.json"
python src/stage_material_V406.py . "$D/V406.glb" "$D/partition.json" "$D/stage"
python "$D/stage/materials/build_library.py" --root "$D/stage" --skip-maps
python "$D/stage/materials/tests/verify_registry.py" --root "$D/stage"
godot --headless --script "$PWD/src/test_material_V406.gd" -- "$PWD/rigged/V406.glb" "$D/stage" "$D/godot-material-motion.json"
blender -b -P src/audit_material_V406.py -- "$PWD/rigged/V406.glb" "$D/V406.glb" "$D/motion.json"
blender -b -P src/review_material_V406.py -- "$PWD/rigged/V406.glb" "$D/V406.glb" "$D/review"
```

For portrait rebuild, [use the existing portrait builder](../../../portrait/README.md) with the staged rigged folder, local original `glb` masters and a fresh empty tailored folder, compile the same occlusion library, run `portrait/hero/build.py` with `V406` as the sole positional ID, then `portrait/hero/audit.py` module's `one((source, output, record, masters, tailored))` on the generated record. The full command-line audit intentionally requires 213 IDs and was not misrepresented as a single-ID check.

Before consideration for promotion, review actual breast and feather grain direction, optimise shared vertex accessors without breaking deformations, individually improve eyes/bill/crest and copper drape, compare the portrait visually, test real physical secondary wing/cape movement against the tail during wind, wet and frost, and regenerate all affected hash-bound dependencies. No final art, client, hardware or full-quality gate is approved here.
