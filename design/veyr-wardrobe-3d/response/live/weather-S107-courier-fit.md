# S107 Night Courier live-response trial

This isolated trial adds bounded, collision-aware secondary response to the
existing verified S107 rig without changing its GLB, authored animations,
source model, materials, portrait, LODs, production status or client. It is
pinned to branch head `ac26b724b61ffb29261350ba96c1fb2b86c93ede` and source
GLB SHA-256 `5b2d30dbdd70117aa53dd58ba69ce1ed43845485ee76d471ea237b89ec72f926`.

## Ownership decision

The cutback action already keys all seven `brush_00` through `brush_06` tail
bones. The six yellow cases are rigidly attached to `hips`, `latch.L` or
`latch.R`. The live layer therefore leaves the complete tail and every case
animator-owned. It owns only the two existing ear chains:

- `ear.L -> ear_tip.L` under `head`; and
- `ear.R -> ear_tip.R` under `head`.

This moves the Left cupped ear, its rigid receiver and the Right cupped ear.
It cannot invent a tail swing or move a belt case. Fifteen topology-derived,
skin-weighted guards cover ear-to-ear, ear-to-receiver, ear-to-hair/throat and
ear-to-muzzle clearances. The unguarded preflight introduced no sampled
contact, so no exact local triangle patch was needed.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_S107_cutback`, idle, walk, run and turn) plus a 360-frame
crossfade sequence. Blender checked the three moving named sections against
one another and all 31 other named sections. That is 96 named pairs and 77,664
pair-poses per scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Largest additive displacement |
|---|---:|---:|---:|---:|
| Unguarded calibration | 0 | 0 | 0 | 2.261 mm |
| Gust | 0 | 0 | 0 | 2.261 mm |
| Reverse gust | 0 | 0 | 0 | 2.261 mm |
| Still air | 0 | 0 | 0 | 0.000239 mm numerical residual |

Godot completed 23,068 lifecycle assertions with zero failures. It checked the
exact GLB hash, begin/end discipline, restoration of every unowned joint, wet
attenuation, frozen hold, thaw response, hitch rejection, all seven unowned
tail bones, the three unowned case/belt bones, 39/432 exaggerated angular
guard rejections and 15/15 deliberately collapsed weighted-probe rejections.

## Cutback and pouch measurements

The 129-frame action gives the `brush_06`-majority tail-tip proxy a 703.345 mm
lateral excursion relative to the midpoint of the two rear cases. It lies
between their centroids in 43 sampled frames. No sampled tail triangle
intersects any of the six case meshes.

The closest sampled tail-to-case gaps are 68.185 mm at the left rear case and
69.926 mm at the right rear case. The four hips-owned rear and side cases keep
their distance to the belt centroid within 0.0017 mm across the cutback. The
two front latch cases use their authored latch joints and vary by 7.8 mm; they
are still outside live-layer ownership. Authored and live tail/case vertices
match exactly, with 0.0 mm maximum displacement. The bounded ear response
peaks at 2.261 mm.

The cyan Y is retained and visible in the matched rear view, but this trial
does not test low-light emission or renderer visibility.

## Visual review

`weather-S107-courier-evidence/authored-live-montage.jpg` uses the same action
frame and shared orthographic cameras for authored/live quarter, rear-quarter,
side and ear close views. Manual review found no ear discontinuity, receiver
separation, case drift or tail change. It is a Blender CPU-skinned material
approximation, not a Godot GPU image.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH samples, not continuous
  collision or a force simulation.
- Tail-tip lateral motion, nearest-vertex gaps and centroid distances are
  transparent geometry proxies, not semantic contact, inertia or fasteners.
- Ear motion is a bounded joint response, not strand-level fur simulation.
- No low-light renderer, emissive visibility, GPU, hardware-performance,
  crowd, global-system or game-client claim is made.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_S107_courier.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust S107
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_S107_courier.py -- \
  "$SCRATCH/gust/S107.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_S107_courier.gd -- \
  "$PWD/rigged/S107.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_cutback_S107_action.py -- \
  "$SCRATCH/gust/S107.json" "$SCRATCH/action-cutback.json"
```

Repeat capture and audit for reverse, still and unguarded scenarios. Source
proof, exact outputs and the visual comparison are in the linked evidence
directory.
