---
name: veyr-cloth-simulation
description: >-
  Use for Veyr jackets, hems, capes, straps or secondary motion, including rig attachment, wind response, water uptake, damping, stiffness and the boundary between offline bakes and live physics.
---

# Give fabric weight

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

Read `MECHANICS.md`, `materials/profiles.json` and the actor's entry under `materials/bindings/close-*.json`. Use `portrait/living/cloth.py` for the reproducible offline response.

1. Trace the garment primitive to weighted vertices and a garment joint. Measure the lever and radius from the anchor. Exclude anatomy, hard fittings and shared animation samplers. A name match alone cannot authorize a bake. Protect tails and wings near a coat.
2. Run the signed gust and its reverse at 120 Hz. Exercise dry, wet and frozen controls. The material profile drives flexibility, absorbency and damping. Check convergence, response direction, bounded travel and reduced wet response. Profile values are artistic coefficients.
3. Add the dry response only to an existing, exclusive idle rotation with sufficient attachment. Keep the endpoints continuous. Preserve the per-anchor caps of 3.2 degrees and 2.8 mm of estimated travel. Preserve `probe-only` for an unsuitable anchor and `no-textile-binding` for a missing binding. Repair weights on the correct source before expanding coverage.
4. Inspect the cuffs against hands, thighs against coat panels, and tail against vents through idle and locomotion. Account for the baked offset before layering any live controller. Validate terrain, gusts, soaked fabric and collisions in a separate runtime test.

## Compare three attachment cases

```sh
python3 portrait/living/cloth.py --root . --report "$target/cloth.json" 111 V115 V108
python3 portrait/living/actors.py build "$target" 111 V115 V108
python3 portrait/living/actors.py check "$target" 111 V115 V108
```

Read per-joint measurements alongside `build.json`. Report probe and bake counts, peak angles, exclusions and observed intersections. The driver has a lightly weighted vent. Keep it as a probe until the binding supports visible motion. A wet probe cannot establish live water, chemistry or collision behaviour.
