---
name: veyr-fur-grooming
description: >-
  Use for Veyr fur, hair, tails, manes or feather silhouettes, especially when thick cylindrical locks, repetitive spikes, noisy edges or floating tufts spoil the painted look.
---

# Shape a painted coat

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

Read `portrait/studies/v115/fox.py`, `paint.py` and `tail.py` for the driver. Work in `portrait/living/finish.py` for the shared pass. Identify actual anatomy and material bindings before adding fibres. Compare a short coat, a long brush and an unfurred control.

## Build from the inside out

1. Establish one continuous mass at gameplay size. Draw separate flow directions for the bridge, cheek, jaw, crown, throat and tail. Keep the muzzle short-haired and group longer locks at the cheek break. Reserve bare clearance for the eye rim and whisker roots.
2. Paint broad value groups first. Follow the surface tangent with tapering strokes. Change hue, length and edge density by region. Preserve the white tail tip as a coherent shape as the camera recedes.
3. Break selected contours with thin curved, narrowing patches. Seat each root in the surface and transfer local skin weights and normals. Vary reach and spacing without widening the underlying head. Replace round cheek tubes at their source. Avoid uniform halos and layers of disconnected spikes.
4. For the driver, inspect the seven tail joints, masked tips and texture gutters during a turn. In the shared path, keep existing maps and morph targets intact. Give an unfurred control zero coat additions. Budget new geometry against the actual remaining 18,000-triangle close allowance.

## Inspect the result

```sh
python3 portrait/living/actors.py build "$target" V115 711 811 411
python3 portrait/living/review.py all "$target/rigged" "$target/views"
python3 portrait/living/review.py gallery "$target/rigged" "$target/edges.png" V115 711 811 411 --scale 2
```

Review front and rear, then orbit under both light and dark backgrounds before release. Check for holes at grazing angles, visible card seams, disappearing tips, tail root separation and shimmer at distance. Record the affected IDs, changed zones, triangle delta, `finish.swept` and `finish.tufts` where present. The driver's `tail_cutouts` are counted separately.
