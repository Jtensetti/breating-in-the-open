# V112 — The Shaft Doctor: isolated live-response validation

## Scope and source lock

- Source branch/head: `design/veyr-kit-1.5.1` at `ec781b6cf148a1a5f0625707515ba97013403bf9`.
- Close GLB: `rigged/V112.glb`, SHA-256 `da2c94ed01a74da317b7512bded53c69fe039197d2eb8e9172971caa9dbe79bb`.
- Concept: `design/veyr-wardrobe/images/skeld-watch/V112.png`, SHA-256 `59345aa7fee4b4f5d0bc755abc7830f893007f80b49b54de342b9c00d9f6ca0b`.
- Exact five imported clips plus a six-clip crossfade sequence are sampled at 60 Hz: 809 authored/live pose pairs per scenario.
- This package is additive and isolated. It does not modify the source model, rig, materials, LODs, portraits, shared helpers, registries or production status.

## Plate interpretation and ownership

The design-critical authored read is the short translucent turquoise pocket vest over the pale wrap coat, with the lower zips opened for a stair climb and both lower panels clearing both boots. The mask, hood, vest transparency, zipper opening, boots, trousers, right wrap panels and the authored stair motion remain animator/material owned.

The accepted live layer owns only the existing distal `sidehem.L` helper. Its maximum rotation is 3 degrees with a response coefficient of 0.30. It can affect three named sections: `Left back zip`, `Left front zip`, and `Left side gusset`. This deliberately leaves the broader `side.L` root animator-owned.

The first candidate owned `side.L` and `sidehem.L`. It was rejected after exact-topology BVH found one introduced pose-pair in gust and one in reversed flow. That rejected evidence is preserved in `V112-rejected-broad-fit.json`; it is not shipped.

## Environment and lifecycle

The stress runner feeds signed three-axis wind, signed updraft and signed carrier velocity. `reverse` negates and scales wind/carrier direction; `still` passes zero wind/velocity. Dry, wet and frozen flags are exercised through the shared layer, followed by thaw.

Lifecycle test results:

- 20,666 checks, 0 failures.
- Dry peak summed offset: 0.163129 degrees.
- Wet peak summed offset: 0.131221 degrees.
- Frozen relative drift: 0.0 degrees.
- Thaw change: 0.131221 degrees.
- Stale hash, duplicate begin/end and 1-second hitch were rejected.
- 13 explicitly animator-owned action bones were checked unchanged every lifecycle step.
- One deliberately corrupted guard threshold was rejected; the fitted threshold was restored immediately. Large angular/translation perturbations did not trip this narrow point set and are retained as attempted negative controls in the case count (61 total, 1 rejection).

## Discrete mesh-deformation audit

Each accepted scenario tests every live-moving named section against every other named section using actual CPU-skinned vertices and Blender BVH. There are 108 section pairs × 809 pose pairs = 87,372 pair/pose checks per scenario.

| Scenario | Peak vertex displacement | Guard backoffs | Introduced overlap pose-pairs | Changed triangle-pair pose counts |
| --- | ---: | ---: | ---: | ---: |
| gust | 1.111708 mm | 7 | 0 | 742 |
| reverse | 1.125060 mm | 2 | 0 | 826 |
| still | 0.000133 mm numerical residue | 0 | 0 | 0 |
| unguarded calibration | 1.111708 mm | 0 | 0 | 781 |

`unsafe_base` is zero in all four captures. “Changed triangle-pair pose counts” records changed overlap membership, including changes inside already-overlapping authored seams; it is not an introduced-intersection count. This is discrete 60 Hz evidence, not continuous collision detection.

## Stair action evidence

The exact `action_V112_stairs` clip contributes 129 authored/live pairs. The 30 Hz source report measures the authored lower openings as:

- left front: 43.323–123.305 mm;
- left back: 48.267–519.768 mm;
- right front: 41.881–83.694 mm;
- right back: 35.179–176.543 mm.

The three live-moving sections have zero BVH contact frames against either wash boot or either trouser in both authored and live poses. Minimum sampled panel-to-own-boot separation is 139.358 mm for the left front zip and 142.529 mm for the left gusset; the back zip minimum is 168.860 mm. The protected mask, hood, vest, boots, right panels and pockets have exactly 0.0 mm authored/live vertex delta. Source waistcoat/pocket materials include alpha 0.66 and 0.48 surfaces; the proxy comparison is not alpha-sorting proof.

## Visual review and deviations

`V112-authored-live-montage.jpg` uses one selected stair pose and shared cameras. `V112-concept-comparison.jpg` places the exact concept beside authored and live renders. The accepted motion is intentionally subtle and most visible at the left gusset close view. The model preserves the concept's mask, hood, turquoise pocket vest and split white wrap, but uses chunkier/faceted panels, simplified grime/stitches, and a much wider authored action opening. Detailed deviations are in `V112-concept-deviations.json`.

## Reproduction commands

Run from `design/veyr-wardrobe-3d/response/live`, with `$ROOT` at the repository root and output outside the repository:

```bash
godot --headless --path "$ROOT/design/veyr-wardrobe-3d" --script V112_test_fit.gd -- "$ROOT/design/veyr-wardrobe-3d/rigged/V112.glb" "$OUT/V112-lifecycle.json"
godot --headless --path "$ROOT/design/veyr-wardrobe-3d" --script V112_shaft_doctor_stress.gd -- "$ROOT/design/veyr-wardrobe-3d/rigged/V112.glb" "$OUT/V112-gust" gust
godot --headless --path "$ROOT/design/veyr-wardrobe-3d" --script V112_shaft_doctor_stress.gd -- "$ROOT/design/veyr-wardrobe-3d/rigged/V112.glb" "$OUT/V112-reverse" reverse
godot --headless --path "$ROOT/design/veyr-wardrobe-3d" --script V112_shaft_doctor_stress.gd -- "$ROOT/design/veyr-wardrobe-3d/rigged/V112.glb" "$OUT/V112-still" still
godot --headless --path "$ROOT/design/veyr-wardrobe-3d" --script V112_shaft_doctor_stress.gd -- "$ROOT/design/veyr-wardrobe-3d/rigged/V112.glb" "$OUT/V112-unguarded" unguarded
blender --background --python V112_audit.py -- "$OUT/V112-gust.json" "$OUT/V112-gust-audit.json"
blender --background --python V112_measure_action.py -- "$OUT/V112-gust.json" "$ROOT/design/veyr-wardrobe-3d/production/poses/V112.json" "$OUT/V112-action.json"
blender --background --python V112_visual.py -- "$OUT/V112-gust.json" "$OUT/V112-visual"
```

The capture `.json`/`.f32` pairs are reproducible transient inputs and are not retained in the package. Final audit reports, action evidence, lifecycle results, visual evidence, deviations and rejected-fit summary are retained.

## Honest limitations and defects

- No hardware-render, GPU, performance, continuous-collision or physical-cloth claim is made.
- The accepted live displacement is small (1.125060 mm peak), by design; stronger broad-root motion failed collision review.
- Point guards are conservative sampled separation checks, not a substitute for the full BVH audit. Their generic angular/translation perturbations did not force rejection; only the explicit threshold-corruption negative control proved the rejection code path.
- Proxy renders do not reproduce Godot transparency sorting. Source alpha values and strict zero-delta ownership are the relevant material evidence.
- The source model's rear skirt is bound to `head`, which is unusual but preserved exactly and not changed here.
