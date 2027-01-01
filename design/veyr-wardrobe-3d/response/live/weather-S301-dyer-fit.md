# S301 Blue Dyer live-response trial

This isolated trial adds bounded, collision-aware secondary response to the
existing verified S301 rig without changing its GLB, authored animations,
source model, materials, portrait, LODs, production status or client. It is
pinned to branch head `7e3b88939a0febde4c5de042de67b0edfeca389a` and source
GLB SHA-256 `501507e3de80976ab08ee93201a878e54b88146ba3ea18c6e3b9c6e80e115838`.

## Ownership decision

The rosette is rigidly weighted to `hips`; the slit skirt, sash tails and braid
already have authored joints. Moving any of them in a second system would
weaken the plate's explicit anchor requirement. The live layer therefore owns
only the existing `bell.L` and `bell.R` joints beneath the forearms. These
joints move the four named flared-sleeve sections `Left bell`, `Left flowers`,
`Right bell` and `Right flowers`. The rosette, striped sash, slit skirt, ears,
braid and blue-stained hands remain animator-owned.

Forty-two topology-derived, skin-weighted point guards cover the two bells
against each other, their embroidery, bodice, facing, gold braid, hands and
upper sleeves. The unguarded preflight introduced no sampled intersection, so
no local triangle patch was needed and the point guards were not weakened.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_S301_bell_swing`, idle, walk, run and turn) plus a 360-frame
crossfade sequence. Blender checked the four moving named sections against one
another and all 32 other named sections. That is 134 named pairs and 108,406
pair-poses per scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Largest additive displacement |
|---|---:|---:|---:|---:|
| Unguarded calibration | 0 | 0 | 0 | 6.317 mm |
| Gust | 0 | 0 | 0 | 6.317 mm |
| Reverse gust | 0 | 0 | 0 | 6.303 mm |
| Still air | 0 | 0 | 0 | 0.000239 mm numerical residual |

Some sleeve, flower, bodice and facing surfaces are intentionally joined in
the authored garment. The audit compares the exact authored overlap set with
the live candidate and reports only newly introduced contacts as failures.

Godot completed 25,949 lifecycle assertions with zero failures. It checked the
exact GLB hash, begin/end discipline, restoration of every unowned joint, wet
attenuation, frozen hold, thaw response, hitch rejection, all eleven explicitly
unowned rosette/skirt/sash/braid joints, 44/216 exaggerated angular guard
rejections and 10/10 deliberately collapsed weighted-probe rejections.

## Rosette and sleeve measurements

The 129-frame work action keeps the rosette exactly animator-owned: maximum
authored/live rosette and sash vertex displacement is 0.0 mm. Its centroid is
114.246–114.284 mm to the left of the striped sash centroid, while the X-axis
range relative to the animated slit skirt is only 0.000031 mm. The skirt's
vertical articulation changes the centroid-to-skirt relationship by 20.871 mm;
this is authored skirt movement, not rosette drift.

From either side profile, the rosette remains 56.073 mm in front of the sash's
front envelope throughout the sampled action. This is a geometric profile
readability proxy, not an image-classifier score.

Authored centroid travel is 154.217 mm for the Left bell, 193.692 mm for its
flowers, 163.474 mm for the Right bell and 210.358 mm for its flowers. The
bounded live peaks are 6.277, 5.085, 6.317 and 4.968 mm respectively. No live
bell or flower triangle intersects the rosette in any of the 129 action frames.

## Visual review

`weather-S301-dyer-evidence/authored-live-montage.jpg` uses the same action
frame and shared orthographic cameras for authored/live quarter, both profiles
and a rosette/sleeve close view. Manual review found the rosette still anchored
over the left opening, visible in both profiles, with the slit, long ears,
braid, dyed fingertips and sleeve embroidery unchanged. The additive bell
response is subtle and continuous at the upper-sleeve seam. This is a Blender
CPU-skinned material approximation, not a Godot GPU image.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH samples, not continuous
  collision or a force simulation.
- Centroid offsets, front-envelope margin and nearest-vertex gaps are
  transparent geometry proxies, not fastener, tension or semantic measurements.
- The bell response is a bounded joint layer, not panel-level cloth simulation.
- No GPU, hardware-performance, crowd, global-system or game-client claim is
  made. This isolated trial does not change the global quality-gate counts.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_S301_dyer.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust S301
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_S301_dyer.py -- \
  "$SCRATCH/gust/S301.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_S301_dyer.gd -- \
  "$PWD/rigged/S301.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_dyer_S301_action.py -- \
  "$SCRATCH/gust/S301.json" "$SCRATCH/action-dyer.json"
```

Repeat capture and audit for reverse, still and unguarded scenarios. Source
proof, exact outputs and the visual comparison are in the linked evidence
directory.
