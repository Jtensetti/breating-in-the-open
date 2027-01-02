# S401 Pearl Merchant live-response trial

This isolated trial adds bounded secondary response to the existing verified
S401 rig without changing its GLB, authored animations, source model, materials,
portrait, LODs, production status or client. It is pinned to source branch head
`5217ce733f12dd80a421790fb7a99e2f304d996c` and rigged GLB SHA-256
`e8caafdcd2c58caa686c06cfaa01f6bf20a7a31ae7f1aa4d3bdf49b93a2d8efb`.

## Ownership decision

The live layer owns the seven existing `pearl_1`–`pearl_7` joints and the
single existing `shawl` joint. They move five named sections: `Long pearls`,
`String`, `Jewel mantle`, `Mantle pearls` and `Mantle vines`. The slit skirt,
train, shoes, body, hair, ears and authored turn remain animator-owned. Seventy-one
topology-derived, skin-weighted point guards cover the moving surfaces against
one another and all nearby named body, shoe, skirt, piping, belt and clasp
surfaces.

Two larger pearl-response settings were rejected rather than hidden. The first
introduced nine sampled string/belt and three string/piping pose contacts; the
second reduced these to one each but did not eliminate them. Both full reports
are retained in the evidence directory. The accepted 0.04-degree pearl-chain
limit is intentionally subtle; it has no introduced contact in the full audit.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_S401_pearl_turn`, idle, walk, run and turn) plus a 360-frame
crossfade sequence. Blender checked the five moving named sections against one
another and all 32 other named sections: 170 pairs and 137,530 pair-poses per
scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Largest additive displacement |
|---|---:|---:|---:|---:|
| Unguarded accepted calibration | 0 | 0 | 0 | 3.443 mm |
| Gust | 0 | 0 | 0 | 3.443 mm |
| Reverse gust | 0 | 0 | 0 | 3.451 mm |
| Still air | 0 | 0 | 0 | 0.000382 mm numerical residual |

Pearl rims and strings intentionally intersect their own authored mantle or
each other where attached. The audit compares the exact authored overlap set
with the live candidate and fails only newly introduced triangle contacts.

Godot completed 24,509 lifecycle assertions with zero failures. It checked the
exact GLB hash, begin/end discipline, restoration of every unowned joint, wet
attenuation, frozen hold, thaw response, hitch rejection, all eleven explicitly
unowned skirt/train/shoe joints, 44/864 exaggerated angular guard rejections and
31/31 deliberately collapsed weighted-probe rejections.

## Motion-check measurements

The 129-frame turn settles the live mantle inside the 4 mm terminal envelope at
frame 117 and the live long pearl strand at frame 119: a measured two-frame lag.
The strand centroid follows a 988.742 mm skirt-relative path. Its minimum sampled
vertex gap from either shoe is 188.141 mm, its diagnostic outside-shoe X margin
is 156.046 mm, and no pearl/shoe triangle contact occurs in any action frame.

Accepted peak authored-to-live displacement is 3.351 mm on the pale mantle,
3.443 mm on its pearl edging, 0.188 mm on the long pearls and 0.185 mm on their
string. The smaller long-strand range is a deliberate safety choice supported by
the retained failed trials, not a random reduction.

## Visual review

`weather-S401-pearls-evidence/authored-live-montage.jpg` uses one matched action
frame and shared orthographic cameras for authored/live quarter, both profiles
and a long-strand close view. Manual review found the open-back teal gown, pale
mantle, long ears, bun, blue clasp and single strand readable with no seam
opening, shoe contact or obvious live-only silhouette discontinuity. This is a
Blender CPU-skinned material approximation, not a Godot GPU image.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH samples, not continuous
  collision or a force simulation.
- The 4 mm settling envelope, centroid path and outside-shoe margin are
  transparent geometry proxies, not jewel tension or semantic measurements.
- The response is a bounded joint layer, not panel-level cloth simulation.
- No GPU, hardware-performance, crowd, global-system or game-client claim is
  made. This isolated trial does not change global quality-gate counts.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_S401_pearls.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust S401
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_S401_pearls.py -- \
  "$SCRATCH/gust/S401.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_S401_pearls.gd -- \
  "$PWD/rigged/S401.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_pearls_S401_action.py -- \
  "$SCRATCH/gust/S401.json" "$SCRATCH/action-pearls.json"
```

Repeat capture and audit for reverse, still and unguarded scenarios. Source
proof, exact outputs, rejected configurations and the visual comparison are in
the linked evidence directory.
