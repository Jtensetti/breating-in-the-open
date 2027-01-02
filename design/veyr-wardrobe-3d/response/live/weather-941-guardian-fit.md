# 941 forest-guardian live response trial

This isolated trial adds bounded, collision-aware secondary response to plate
941, Guardian at the Water's Edge. It preserves the authored
`action_941_wade` knee lift and the source meshes. The live layer owns only
existing hair, autumn-shoot and mantle controls.

The trial is pinned to branch head
`7b3e86ad7f0a9d3330e9bf38c764eaf2d9715c97` and source GLB SHA-256
`5e6cdb5823fae9cb5c62a8cb1640a6fa01cbfe9eac1c870cb777fb47443904d5`.
`weather-941-guardian-evidence/source-proof.json` records byte hashes for the
plate, image, model source, GLB and shared runtime/material inputs.

## Ownership

The ownership split follows the exported rig rather than visual proximity:

- `locks -> ends` drives Nape ropes, Rope fall and Shoulder ropes;
- `spray.L` and `spray.R` independently drive the two autumn-shoot meshes; and
- `mantle -> mantle_tip` drives the Navy mantle and its Mycelium ornament.

The foliage controls are siblings of `locks` under the authored head, not hair
descendants. The mantle is a separate chest chain. Hair response therefore
cannot propagate into antler foliage or shoulder cloth through chain ancestry.
All three groups may still respond independently to the same wind input.
Anatomy, antlers, wreath, reed skirt and all other garment controls remain
authored and unowned.

## Action-specific measurements

The action report uses a fixed knee proxy: vertices between 0.48 m and 0.65 m
vertical at action frame 0. The left-leg proxy contains 131 vertices and moves
164.873 mm vertically; its highest sampled position is frame 52. The right-leg
proxy moves 4.946 mm. This establishes that the authored clip lifts the left
knee. The minimum sampled left-knee-proxy to Reed-skirt nearest-vertex distance
is 54.037 mm at frame 29.

During the same 129 action frames, maximum authored-to-live vertex displacement
is 4.695 mm for hair, 1.995 mm for shoulder cloth and 0.948 mm for antler
foliage. Minimum live nearest-vertex distance is 37.131 mm from hair to shoulder
cloth and 110.431 mm from hair to antler foliage. Hair/foliage relative centroid
change reaches 1.268 mm. These measurements show separate additive motion; the
full triangle audit below supplies sampled intersection evidence.

See `weather-941-guardian-evidence/action-wade-measurements.json` for frames,
definitions and limitations.

## Fitted guards and exact patches

The fitter derived 75 weighted point guards from the actual imported topology.
It sampled every eighth authored pose, retained up to three spatially separated
nearby pairs per named-section pair, and set each threshold to 75% of the
minimum measured authored distance. Pairs farther than 40 mm were excluded from
the point guard but remained in the full Blender audit.

The initial gust audit found two new intersections between Mycelium and
fruiting bodies and Cross grain overskirt: turn frames 13 and 67, involving
Mycelium triangles 434/986/987 and overskirt triangle 404. Reverse flow found
one at crossfade frame 192, involving Mycelium triangles 986/987 and overskirt
triangle 404. Those rejected full-BVH reports are retained.

Two trace-specific local patch entries cover those exact triangles and their
one-ring neighbours: six Mycelium triangles against three overskirt triangles.
The same local region appears twice because gust and reverse provide separate
trace provenance. Runtime comparison records the authored baseline and rejects
only a newly intersecting additive candidate. The point-only negative control
disables the exact patches while retaining all 75 point guards and reproduces
the two gust contacts.

## Full 60 Hz Blender audit

Seven moving named sections were checked against one another and every one of
the 25 other named sections: 21 moving/moving plus 175 moving/other pairs, or
196 pairs per pose. Each accepted scenario includes all five source clips and
a 360-frame crossfade sequence:

| trace | frames |
| --- | ---: |
| `action_941_wade` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfades | 360 |

That is 809 paired authored/live poses, 158,564 named pair-poses per scenario,
and 475,692 pair-poses across accepted gust, reverse and still traces. Endpoints
are included. The crossfade sequence changes clips every 60 frames with a 0.2 s
blend.

| accepted trace | new intersections | unsafe baselines | guarded backoffs | largest additive displacement |
| --- | ---: | ---: | ---: | ---: |
| gust | 0 | 0 | 28 | 4.856 mm, Rope fall |
| reverse | 0 | 0 | 22 | 4.822 mm, Rope fall |
| still | 0 | 0 | 0 | 0.000553 mm numerical residual |

The exact patches rejected two gust candidates and one reverse candidate before
the prior safe response was committed. Still flow produced no rejection.
Existing authored intersections are baseline conditions and are not counted as
new live collisions.

## Godot lifecycle trial

Godot 4.8 imported the actual GLB and completed 21,141 assertions with zero
failures. The test rejects a stale source hash, verifies the disjoint bone
hierarchy, enforces begin/end ownership, restores every unowned joint, rejects
a one-second hitch and restores the authored pose on reset.

Dry response settled to 0.864 degrees summed across the six controlled joints;
wet response attenuated to 0.716 degrees. Frost held with 0.0 degrees relative
drift during reversed flow, and thaw changed the held response by 0.525 degrees.
Negative controls rejected 82 of 648 exaggerated joint configurations and all
24 deliberately collapsed weighted-probe cases. These controls are not
representative animation poses.

## Visual review

`weather-941-guardian-evidence/authored-live-montage.jpg` compares authored and
live geometry at left-knee maximum frame 52 using shared orthographic cameras.
Front, rear, side and hair/shoulder close views were manually inspected. No
obvious discontinuity, mantle inversion, hair jump or foliage pull was visible.
The close view is a Blender approximation of imported colour and surface
parameters, not a Godot weather-shader capture.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout and put scratch
captures outside the checkout.

```sh
godot --headless --script response/live/weather_stress_941_guardian.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 941
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_941_guardian.py -- \
  "$SCRATCH/gust/941.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_941_guardian.gd -- \
  "$PWD/rigged/941.glb"
OPENBLAS_NUM_THREADS=1 python3 response/live/measure_wade_941_action.py -- \
  "$SCRATCH/gust/941.json" "$SCRATCH/action-wade-measurements.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/visual_weather_941_guardian.py -- \
  "$SCRATCH/gust/941.json" "$SCRATCH/visual"
```

Repeat capture and audit with `reverse`, `still` and `point-only`. The fit and
patch helper scripts reproduce the topology-derived point and local triangle
guards from retained rejected reports.

## Limits

- This is one isolated close-rig trial, not approval of any other ID or the
  production-wide response system.
- The knee band and nearest-vertex distances are documented geometry proxies,
  not semantic joint angles, reed collision volumes or volumetric clearance.
- The audit samples at 60 Hz and does not prove between-sample clearance.
- Disjoint ownership proves hair does not drive foliage controls; it does not
  mean foliage remains motionless under a shared environmental input.
- Response is joint-driven and bounded, not strand, leaf or cloth-force
  simulation.
- No renderer, GPU, crowd, hardware-performance, global-system or game-client
  claim is made.
