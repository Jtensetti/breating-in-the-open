---
name: veyr-character-audit
description: >-
  Use to verify Veyr character GLBs or sign off a wardrobe batch, check the 213-model roster, skeleton and clip parity, contact drift, Godot imports, transitions and visual review coverage.
---

# Audit a wardrobe build

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

Use a fresh output directory and keep the original close rigs intact. Record the exact source revision and tools. Inspect the reference and an exception first, then rebuild the full roster without an ID filter.

```sh
set -e
python3 portrait/living/actors.py build "$target"
python3 portrait/living/actors.py check "$target"
python3 portrait/living/feet.py rigged "$target/rigged" --report "$target/feet.json"
python3 portrait/living/cloth.py --root . --report "$target/cloth.json"
godot --headless --script "$PWD/portrait/living/check_godot.gd" -- "$target/rigged" "$target/godot.json"
python3 portrait/living/review.py all "$target/rigged" "$target/views"
python3 portrait/living/verify.py "$target"
```

## Read the evidence

1. Require one source and one distinct output per expected ID, all eight peoples and four factions. Check inverse binds, skin weights, finite channels, nondegenerate faces and the 18,000-triangle close ceiling. Preserve all five named clips and their original non-idle motion.
2. Compare contact transforms on keys and midpoints. Investigate any delta above 0.1 mm against the source. Separately test sole penetration on uneven terrain. A relative measurement alone cannot prove ground contact.
3. Require the Godot report to cover all IDs and clips, including blink and glance exits on every animated face. Reconcile facial exclusions, probe-only garments and missing bindings by ID. Report errors with a reproducer. Keep thresholds unchanged.
4. Open the paired sheets. Review V115 and examples from every people and faction in motion before aesthetic sign-off. Check hands, mouths, sleeves, headgear, silhouettes and extreme poses. Record remaining manual checks separately from rendered coverage.
5. Keep studio renders, runtime footage, GPU timings and human decisions distinct. Report missing client, collision, crowd, hardware and art checks explicitly. Never infer release approval from a successful import.

For a regression, rerun `actors.py build` and `check` with the same IDs in another directory. Retain the failing evidence and compare the affected shapes and joint tracks against the source. Run the full audit again after correction.
