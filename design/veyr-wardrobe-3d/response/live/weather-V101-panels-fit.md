# V101 Rooftop Cartographer live-response trial

This isolated trial adds bounded secondary response to the existing verified
V101 map and ivory crossing fold without changing its GLB, authored animations,
source model, materials, portrait, LODs, production status or client. It is
pinned to source branch head `4e9161b47ad3482ef5b44a7fe0a068203f77a9cf`,
rigged GLB SHA-256
`5afde9eddae4da71f4a435907c7e43c427da5126bc5b2956cb55468f927b9df6`
and source SHA-256
`6480f2975d0d63b3ddcc99ce056f22a1b3339559f2bee51e557193996ec96826`.

## Ownership decision

The live layer owns only the existing `map` -> `crease` chain and the separate
`cross` joint. They move two named sections: `Detachable map` and
`Ivory crossing fold`. `Back map fold`, the body, measuring rule, mechanical
forearm, hand and all five articulated fingers remain animator-owned. Forty-eight
topology-derived, skin-weighted point guards cover the two moving sections
against one another and nearby body, belt, strap, hand, finger and tool surfaces.

The first local audit classified `Back map fold` as moving and failed because
that section has exactly 0.0 mm additive displacement. The retained correction
record shows that it was reclassified as animator-owned and every accepted
scenario was recaptured and re-audited. No guard was weakened.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_V101_measure`, idle, walk, run and turn) plus a 360-frame
crossfade sequence. Blender checked the two moving named sections against each
other and all 42 animator-owned named sections: 85 pairs and 68,765 pair-poses
per scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Largest additive displacement |
|---|---:|---:|---:|---:|
| Unguarded calibration | 0 | 0 | 0 | 0.229 mm |
| Gust | 0 | 0 | 0 | 0.229 mm |
| Reverse gust | 0 | 0 | 0 | 0.230 mm |
| Still air | 0 | 0 | 0 | 0.000246 mm numerical residual |

Authored map/fold overlaps are preserved as authored. The audit compares the
exact authored triangle-contact set with the live candidate and fails only newly
introduced contacts.

Godot completed 20,192 lifecycle assertions with zero failures. It checked the
exact GLB hash, begin/end discipline, restoration of every unowned joint, wet
non-amplification at the guard-limited plateau, frozen hold, thaw response,
hitch rejection, 36/324 exaggerated angular guard rejections and 48/48
deliberately collapsed weighted-probe rejections.

## Motion-check measurements

The 129-frame authored work action rotates the detachable map's fitted normal by
73.774 degrees and moves its centroid along a 597.768 mm path. The panel comes
within 14.875 mm of the raised-trouser surface at frame 64 with no sampled
triangle contact. The articulated index and thumb approach the panel edge to
1.533 mm and 2.751 mm respectively; the closest keyed grip occurs at frame 86.

These finger measurements validate the existing authored mechanical grip. The
live layer deliberately does **not** own or synthesize the hand, fingers, wrist,
forearm or measuring tool. Accepted peak authored-to-live displacement is
0.116 mm on the detachable map and 0.228 mm on the crossing fold.

## Visual review

`weather-V101-panels-evidence/authored-live-montage.jpg` uses one matched action
frame and shared orthographic cameras for authored/live quarter, both profiles
and a map-panel close view. Manual review found the open-back ivory silhouette,
ochre folds, silver rule and articulated white forearm readable with no seam
opening, finger discontinuity or visible live-only panel jump. This is a Blender
CPU-skinned material approximation, not a Godot GPU image.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH samples, not continuous
  collision or a force simulation.
- Panel-normal change, centroid path and vertex gaps are transparent geometry
  proxies, not hinge force, friction or grasp-force measurements.
- The response is a bounded joint layer, not panel-level cloth simulation.
- No GPU, hardware-performance, crowd, global-system or game-client claim is
  made. This isolated trial does not change global quality-gate counts.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_V101_panels.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust V101
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_V101_panels.py -- \
  "$SCRATCH/gust/V101.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_V101_panels.gd -- \
  "$PWD/rigged/V101.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_panels_V101_action.py -- \
  "$SCRATCH/gust/V101.json" "$SCRATCH/action-panels.json"
```

Repeat capture and audit for reverse, still and unguarded scenarios. Source
proof, exact outputs, the ownership correction and the visual comparison are in
the linked evidence directory.
