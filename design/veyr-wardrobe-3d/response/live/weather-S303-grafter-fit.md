# S303 Pear Grafter live-response trial

This isolated close-mesh trial adds bounded secondary response to S303's four
translucent wings without changing the model, rig, authored clips, materials,
portrait, LODs, production status or game client. It is pinned to branch head
`5217ce733f12dd80a421790fb7a99e2f304d996c` and rigged GLB SHA-256
`5fdbdb19474369e5a4e686e68cac64345d2d7a473534ad33e0c99723373e0082`.

## Ownership and concept decision

The concept places four membranes through red-edged sockets between the raised
orchard sleeves. The live layer therefore owns the existing three-bone fore and
hind wing chains on each side. Sleeves, cuffs, hands, antennae, rosette, ribbon
falls and the wing-socket mesh remain animation-owned. This preserves the
plate's narrow-cuff design and keeps weather response out of the grafting hand
pose. Eighteen fitted skin-weighted point guards cover the nearby long/lesser
membrane and socket relationships.

## Failure found and corrected

The first full gust candidate was rejected. Point guards alone allowed a new
left long/lesser contact at action frame 126 and a new right long/lesser contact
at frame 124. `initial-point-only-failure.json` retains the exact triangle pairs.
The correction adds two local runtime patches containing only the observed
triangles and their one-ring neighbours: 6 × 9 triangles on the left and
9 × 12 on the right. It records the authored contact baseline before every
candidate step and rejects newly intersecting pairs; no guard or audit rule was
weakened. The complete captures and audits were then rerun from scratch.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five clips
(`action_S303_reach_trunk`, idle, walk, run and turn) plus a 360-frame crossfade.
Blender checked all six wing/wing relationships and each wing against all 24
other named sections: 102 pairs and 82,518 pair-poses per final scenario.

| Scenario | Introduced contacts | Unsafe bases | Point backoffs | Patch rejections | Wing peak |
|---|---:|---:|---:|---:|---:|
| Gust | 0 | 0 | 64 | 30 | 37.443 mm |
| Reverse gust | 0 | 0 | 137 | 145 | 37.295 mm |
| Still air | 0 | 0 | 0 | 0 | 0.000482 mm |

The wing/socket seams intersect in the authored asset by design. Acceptance is
relative to that exact authored baseline; no new sampled contact is permitted.

Godot completed 24,027 lifecycle assertions with zero failures. It checked the
exact source hash, stale-source rejection, begin/end discipline, restoration of
all unowned joints, wet attenuation, frozen hold, thaw response, hitch rejection,
30/1,296 exaggerated rotation rejections and 18/18 weighted coincident-probe
rejections. The lifecycle also evaluated 2,177,280 local patch candidate pairs
without an unexpected rejection.

## Plate motion check

The 129-frame reach action keeps all sleeve and cuff vertices exactly
animation-owned (0.0 mm authored/live drift). The left and right hand-centroid
excursions are 730.762 and 729.935 mm. The minimum sampled nearest-vertex gaps
from live wings to the continuous sleeve are 50.507 mm (left long), 50.560 mm
(right long), 69.158 mm (left lesser) and 69.257 mm (right lesser), with no
new wing/sleeve triangle contact. Action-frame live peaks are 33.601–34.857 mm
for the long wings and 22.099–22.641 mm for the lesser wings.

The character GLB does not contain a ladder, trunk, bark or rung mesh. Therefore
the requested cuff-against-bark part is explicitly **not accepted** by this
character-only package; it requires the gameplay ladder/trunk fixture. The
package measures the reach and verifies wing-root/sleeve clearance but does not
invent an environmental collider.

## Visual review

`weather-S303-grafter-evidence/authored-live-montage.jpg` uses one action frame
with shared orthographic cameras. Manual review found all four membranes still
seated in their red-edged sockets, the raised sleeves and narrow cuffs unchanged,
and the live deflection visible without changing the pear embroidery, rosette,
antennae or hands. This is a Blender CPU-skinned material approximation, not a
Godot GPU render.

## Evidence boundary

- BVH evidence is discrete 60 Hz CPU skinning, not continuous collision.
- Nearest-vertex gaps are transparent proxies, not exact swept distances.
- The bounded joint layer is not panel-level membrane or cloth simulation.
- The existing one-chain S303 calibration is provenance only; this package
  independently captures and audits all four wing chains.
- No hardware, crowd, global live-system, client or material-registry claim is made.
  This isolated trial does not change the global quality-gate counts.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_S303_grafter.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust S303
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_S303_grafter.py -- \
  "$SCRATCH/gust/S303.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_S303_grafter.gd -- \
  "$PWD/rigged/S303.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_reach_S303_action.py -- \
  "$SCRATCH/gust/S303.json" "$SCRATCH/action-reach.json"
```

Repeat capture and audit for reverse, still and unguarded scenarios. The failed
pre-correction report, final reports, exact source hashes and visual comparison
are retained beside this document.

