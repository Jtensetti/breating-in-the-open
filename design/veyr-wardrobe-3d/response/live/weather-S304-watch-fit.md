# S304 Night Watch live-response trial

This isolated trial adds bounded, collision-aware secondary response to the
existing verified S304 rig without changing its GLB, authored animations,
source model, materials, portrait, LODs, production status, or client. It is
pinned to branch head `5217ce733f12dd80a421790fb7a99e2f304d996c` and source
GLB SHA-256 `5e06b2121c26f47518008c26deeb71e2555cc7bd49fadbcfac439b1593624ed5`.

## Ownership decision

The live layer owns only the existing `chain` and `coin` joint chain beneath
the chest. It moves the named `Chains` and `Bell pendant` sections. The
rosette remains rigidly weighted to `hips`; the skirt, cape, sash tails, cap,
arms, mask, and all other garment sections remain animator-owned. A linked
metal chain is flexible as an assembly even though each link is rigid, so its
suspension uses the shared `cordage` response coefficients. This does not
change the meshes' metal material binding.

Twenty-eight topology-derived, skin-weighted point guards cover the pendant
and chains against one another, the dress, piping, cape embroidery, shoulder
cape, standing cowl, and right chevrons. The unguarded preflight introduced no
sampled intersection, so no local triangle patch was needed and the fitted
guards were not weakened.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_S304_listen`, idle, walk, run, and turn) plus a 360-frame
crossfade sequence. Blender checked the two moving named sections against one
another and all 37 other named sections: 75 named pairs and 60,675 pair-poses
per scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Largest additive displacement |
|---|---:|---:|---:|---:|
| Unguarded calibration | 0 | 0 | 0 | 3.347 mm |
| Gust | 0 | 0 | 0 | 3.347 mm |
| Reverse gust | 0 | 0 | 0 | 3.371 mm |
| Still air | 0 | 0 | 0 | 0.000240 mm numerical residual |

The pendant and chain are intentionally connected in the authored asset. The
audit compares the exact authored overlap set with the live candidate and
reports only newly introduced triangle contacts as failures.

Godot completed 24,509 lifecycle assertions with zero failures. It checked the
exact GLB hash, begin/end discipline, restoration of every unowned joint, wet
attenuation, frozen hold, thaw response, hitch rejection, all eleven explicitly
unowned rosette/garment/sash/cap joints, 44/216 exaggerated angular guard
rejections, and 28/28 deliberately collapsed weighted-probe rejections.

## Rosette and listening-action measurements

The 129-frame listening action keeps the rosette exactly animator-owned:
maximum authored/live vertex displacement is 0.0 mm. Its centre remains
109.4580–109.4582 mm along positive pelvis-local X, the wearer's left in the
source-facing rig, with 0.000209 mm sampled axis range.

The authored pendant begins its post-stop extrema at 31.897 mm, then falls to
14.492, 6.470, 2.884, 1.285, and 0.573 mm. Every successive amplitude is
smaller. Under the accepted gust response, extrema are 31.278, 14.491, 6.748,
2.613, 1.592, and 0.312 mm. The bounded live layer shifts the coin origin by at
most 2.142 mm and leaves a final local offset of -0.792 mm, compared with
-0.205 mm authored. No live chain or pendant triangle creates a new contact
with the rosette or striped sash in any action frame.

## Visual review

`weather-S304-watch-evidence/authored-live-montage.jpg` uses one listening
frame and shared orthographic cameras for authored/live quarter, both profiles,
and a rosette/pendant close view. Manual review found the striped rosette fixed
on her left, the pale mask and pointed cap unchanged, and the pendant still
clear and readable against the pinstriped dress. The additive chain response
is subtle; it does not pull the cape, sash, or skirt. This is a Blender
CPU-skinned material approximation, not a Godot GPU image.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH samples, not continuous
  collision or a force simulation.
- Rosette side and pendant extrema are transparent geometry/rig proxies, not
  semantic image-classifier or physical-chain measurements.
- The action's decay is authored; the bounded live layer preserves it while
  allowing small weather-driven displacement.
- No GPU, hardware-performance, crowd, global-system, or game-client claim is
  made. This isolated trial does not change the global quality-gate counts.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, with scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_S304_watch.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust S304
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_S304_watch.py -- \
  "$SCRATCH/gust/S304.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_S304_watch.gd -- \
  "$PWD/rigged/S304.glb"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_watch_S304_action.py -- \
  "$SCRATCH/gust/S304.json" "$SCRATCH/action-listen.json"
```

Repeat capture and audit for reverse, still, and unguarded scenarios. Source
proof, exact outputs, and the visual comparison are in the linked evidence
directory.
