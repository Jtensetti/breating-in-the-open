# V104 “The Signal in the Fog” live-response trial

This isolated package adds a bounded secondary response trial to V104's four
existing rain-shell corner chains. It does not modify the GLB, model source,
production status, materials, portrait, distance assets, or game client. The
trial is pinned to source branch head
`17d3e3069f931eb0e1583908a080d3dc44941dd4`, rigged GLB SHA-256
`077b3750d2900c73f576044292c9f5f1fec306b83e87b9a82507725c7a9a0be3`,
model-source SHA-256
`cda957805c5e8d560ebfd360549a983ea898064848ca21200496295bf8d7bce5`,
concept SHA-256
`6032ad836744467a8cc8b3f3dbc5ccecd224a629c9068b17cdd8d1046dc4019e`,
pose-record SHA-256
`e0afff862b7de01c117074512444dd3a7e9bc5ed000942ec37dbe2866fed36ce`,
and pose-sheet SHA-256
`1e1a6bc144efd4904856330f47e9709c084f0ea458ebedcf246340ebd7a92184`.

## Ownership

The live layer owns exactly eight existing helper joints:
`panel.L -> hem.L`, `panel.R -> hem.R`, `rear.L -> edge.L`, and
`rear.R -> edge.R`. They affect the four named moving sections `Left seam`,
`Left translucent shell`, `Right seam`, and `Right translucent shell`.
The body, sleeves, hands, collar, neck, mask/head, cerise dress, and all other
named sections remain animator-owned. In particular, the work action's raised
collar and downward mask angle cannot be overwritten by this layer.

Eighty-three topology-derived, skin-weighted point guards cover shell-to-shell
and shell-to-nearby-surface clearances. The Blender audit remains authoritative
for sampled triangle overlap; the points are a conservative runtime backoff,
not continuous collision.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz per scenario. The
set contains all five real clips—`action_V104_signal` (129), `idle-loop` (145),
`walk-loop` (61), `run-loop` (41), and `turn` (73)—plus a 360-frame crossfade
sequence. Blender compared all four moving sections with each other and all 46
other named sections: 190 pairs and 153,710 pair-poses per scenario.

| Scenario | Introduced sampled intersections | Unsafe authored bases | Guard backoffs | Peak additive displacement |
|---|---:|---:|---:|---:|
| Unguarded control | 0 | 0 | 0 | 20.652 mm |
| Guarded gust | 0 | 0 | 0 | 20.652 mm |
| Guarded reverse gust | 0 | 0 | 3 | 20.741 mm |
| Guarded still air | 0 | 0 | 0 | 0.000430 mm numerical residual |

Authored overlaps between seams, overlapping shell panels, wrap, shoulder,
sleeve, hood, and fasteners are retained as authored. Acceptance concerns only
new candidate contacts relative to the exact paired authored pose. The reverse
case's three guard backoffs are useful natural rejections; no rejected candidate
was kept.

## Plate-specific checks

The pinned 65-frame authored work check raises the front collar from 0 to
90.674 mm while the head reaches 19.279 degrees downward. Both mask sightline
obstruction ranges remain `[0, 0]`; the left and right collar gaps remain
47.920–108.728 mm and 48.772–108.932 mm. The authored shell-fold proxy spans
0–2.200 degrees. The rear cerise-behind-shell geometry proxy remains
0.964602–1.0 through the overlapping panels.

At the matched live action, the four moving named sections reach
20.211–20.613 mm additive displacement. The rain shell uses the shared
leather/stiff-panel response (flexibility 0.34, damping 0.78), not the silk
reference (flexibility 0.93, damping 0.33). Thus the trial uses broad two-joint
corner folding with 8.5-degree front and 7-degree rear budgets rather than a
high-flexibility silk response. These are authored response coefficients, not
physical textile measurements.

## Godot lifecycle and negative controls

Godot completed 19,711 lifecycle assertions with zero failures. It checked the
exact GLB hash, stale-hash rejection, begin/end discipline, restoration of the
source pose, strict ownership of all unowned joints, wet response, frozen hold,
thaw toward a neutral target, one-second hitch rejection, and reset.

The deterministic weighted-coincidence control rejected 6/6 collapsed probe
cases. A broad 864-case angular sweep produced 0 rejections and is retained as
an honest non-result; it did not cross a fitted point budget. The first thaw
harness also failed because it supplied the same target before and after the
frozen stage. `fit-correction.json` preserves that failure and the test-only
correction. No guard or production asset was weakened.

## Visual review and alpha boundary

`weather-V104-shell-evidence/authored-live-montage.jpg` uses one matched action
frame and shared orthographic cameras. Each row is authored left and live right:
front, quarter, rear, and shell close. Manual review found the pale mask, both
lenses, raised collar, cerise center opening, and stiff outer silhouette
readable. The lower corners and rear hem respond without a visible live-only
seam opening, disconnected panel, mask occlusion, or gross collapse.

The montage intentionally uses an opaque Blender material approximation. It
does **not** validate Godot alpha transmission, alpha ordering, refraction,
weather shading, or the final cerise-through-translucent-shell composite. The
cerise claim is limited to the authored geometry proxy and visible center
opening. There is no GPU image, hardware-render timing, crowd, global-system,
or game-client claim.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout, using scratch output
outside the checkout:

```sh
godot --headless --script response/live/weather_stress_V104_shell.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust V104
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_V104_shell.py -- \
  "$SCRATCH/gust/V104.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_V104_shell.gd -- \
  "$PWD/rigged/V104.glb" "$SCRATCH/godot-lifecycle.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/measure_shell_V104_action.py -- \
  "$SCRATCH/gust/V104.json" "$PWD/production/poses/V104.json" \
  "$SCRATCH/action-check.json"
```

Repeat capture and audit for reverse, still, and unguarded scenarios. Exact
audit outputs, source proof, lifecycle results, correction history, action
measurements, visual proxy, and manual review are in the linked evidence folder.
