# 931 forest-guardian live response trial

This isolated trial adds a bounded, collision-aware secondary-motion layer to
the existing `931.glb`. It does not alter the source model, authored animation,
materials, portraits, or client.

## Authored intent

Plate 931 is the Hearthbound Seed Bearer. The sow action must keep pale, dark,
and amber seed lots separate while each pocket tilts with its independently
weighted part of the front saffron apron. The guarded layer therefore owns the
exported `seed0`, `seed1`, and `seed2` controls separately. It also owns the
left falling lock, woven roots, and both leaf sprays. The pocket and matching
seed meshes already share their respective authored control, so no duplicated
or colour-swapped geometry is introduced.

The right falling lock remains on its authored pose. Its source surface rests
against the chest closely enough that any tested `curl.R` additive offset
created the same Blender BVH contact at sow frame 74. Holding it authored is a
specific source-topology limitation, not a missing audit: it remains one of the
44 named sections and is checked as an obstacle against every moving section.

## Guard and tests

- 178 fitted point-pair guards use 75% of the measured minimum authored gap.
- Seven exact local triangle patches came only from the retained rejected
  point-only/gust traces; they do not waive pre-existing contact.
- Gust, reversed gust, and still controls each contain 809 paired authored/live
  poses: all five clips at 60 Hz plus a 360-frame crossfade sequence.
- Every final trace covers 418 moving/other named-section pairs, or 338,162
  pair-poses per trace. Blender 4.3.2 found zero introduced intersections and
  zero unsafe authored baselines in all three final traces.
- Godot 4.8 lifecycle testing passed 21,618 checks. It exercised stale-source
  rejection, begin/end discipline, reset, dry/wet attenuation, frozen hold,
  thaw reversal, forced rotations, exact triangle primitives, coincident-probe
  controls, and hitch rejection.

Final gust peak displacement ranges from 0.313 mm for a seed group to 3.501 mm
for the left falling hair. The three pockets peak at 0.376, 0.538, and 0.375 mm;
the front apron peaks at 1.186 mm. Wet settled response is 1.412 degrees versus
1.958 degrees dry. Frozen relative drift is 0.0 degrees in the lifecycle test,
and thaw changes the held pose by 0.586 degrees.

## Sow-action measurements

The 129-frame action measurement records 162.826 mm of vertical portrait
centroid travel. Pale, dark, and amber pocket plane proxies tilt by 0.122,
0.137, and 0.122 degrees. Their live centroid responses diverge pairwise by up
to 0.036–0.139 mm, demonstrating separate controls rather than one rigid apron
offset. Each seed-group centroid remains within its own pocket AABB expanded by
2 mm for 129/129 frames. Minimum live separation is 44.318 mm (pale/dark),
150.213 mm (pale/amber), and 42.014 mm (dark/amber).

These are discrete CPU-skinned measurements at 60 Hz. Pocket plane tilt is an
unsigned PCA proxy; pocket AABBs and nearest-vertex gaps are not volumetric
containment. Seeds are three rigid exported groups, not loose particles. The
Blender renders approximate source colour and roughness and are not Godot GPU
or material-performance evidence. No continuous-physics, hardware-performance,
or global collision claim is made.
