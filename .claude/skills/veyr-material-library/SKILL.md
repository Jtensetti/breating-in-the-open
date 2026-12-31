---
name: veyr-material-library
description: >-
  Use for Veyr shared material profiles, colour recipes, hand-painted stroke scale, cloth and fur reuse, surface bindings, response masks, material overrides or texture cost across character families.
---

# Reuse material behaviour while preserving identity

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

Read `materials/README.md`, `materials/profiles.json`, `materials/overrides.json` and the selected actor's `materials/bindings/close-*.json` entry. The shared finishing code is in `portrait/living/finish.py`.

1. Resolve the ID, source SHA-256, mesh and slot. Trace the profile through its binding. When the digest changes, identify the corresponding rig revision before reassigning anything. Preserve authored albedo maps, alpha modes, membranes, glass and response channels.
2. Reuse an existing physical profile when two garments have the same fibre and finish. Keep colour, markings, weathering and direction on the local surface. A dye change alone does not require a separate wind or moisture model.
3. Set the physical stroke scale in `RECIPES`. Align the UV projection to the local flow. Embed one copy of each active shared tile per GLB. Keep values legible in shade, avoid baking directional light and check the boundary at seams. Special cases include V115's painted maps and V108's authored atlas.
4. If changing a physical property, recheck dependent textile probes and document the intended behaviour for wetness, heat and contact. Separate preview pigment, simulated response and any live integration in the evidence.

## Exercise reuse

```sh
python3 portrait/living/actors.py build "$target" V115 V108 711 811 111
python3 portrait/living/actors.py check "$target" V115 V108 711 811 111
python3 portrait/living/review.py gallery "$target/rigged" "$target/surfaces.png" V115 V108 711 811 111
```

Inspect the same fabric on different bodies and two coats with different growth directions. Record `finish.painted`, `finish.tiles`, `finish.paint_bytes` when present, total GLB bytes, changed profiles and exceptions. Measure draw calls, overdraw and resident memory on the target device before drawing performance conclusions.
