# 911 forest-guardian live response trial

This isolated trial adds bounded, collision-aware secondary response to the
forest guardian in plate 911. It preserves the authored `action_911_lookout`
head-and-antler scan. The response owns only existing rig controls for the
split cloak, long tabards, front and nape plaits, autumn foliage, pack and
berry stems. It neither edits the source GLB nor changes any antler control.

The trial is pinned to source GLB SHA-256
`e535b38eea05e588363b1550aed72967aa68a1854b129414cadcef0161571f42`.
`weather-911-guardian-evidence/source-proof.json` records hashes for the plate,
image, model source, GLB and shared runtime/material inputs. The execution
checkout was pinned to an earlier tip, while every consumed file was verified
byte-identical to the requested commit `963f726e3b610f8835bc9e639e448302bd0ebfb4`.

## Authored and additive responsibilities

The authored clip tilts the crown and living antlers uphill. Across its 129
sampled frames, the combined antler centroid moves 19.819 mm vertically and
142.621 mm in depth. This is authored animation, not an outcome of the live
response.

At the same 60 Hz samples, the live layer adds at most 0.259 mm to the berry
stems and 0.204 mm to the pack geometry. The minimum live sampled nearest-
vertex distances are 317.740 mm from antlers to pack and 159.551 mm from
antlers to berry stems, both at action frame 80. The action-specific report is
`weather-911-guardian-evidence/action-lookout-measurements.json`.

## Collision fitting and exact local guards

The fitter derived 147 weighted vertex-pair probes from the imported source
topology. It audits these dynamic sections:

- berry stems, canvas pack and pack flap;
- left and right autumn foliage;
- left and right long tabards;
- the pale ash-tree back ornament;
- silver front and nape plaits; and
- the split russet cloak.

The complete Blender audit uses CPU-skinned geometry, not proxy bounds. It
checks all 55 moving/moving combinations and all 275 moving/static
combinations: 330 named-mesh pairs for each sampled pose.

The first point-guard run proved that weighted vertex probes alone were not
sufficient. Gust introduced eight pair-poses: two between the front plaits and
split cloak, and six between the split cloak and left sleeve. Reverse flow
also exposed one plait/hood and one cloak/right-mantle pair-pose. Those rejected
reports are retained as evidence.

Five trace-specific exact triangle patches cover only the observed triangles
and their one-ring neighbours. Two traces independently reached the same
plait/cloak region, so that local patch appears twice with separate provenance.
The runtime compares the same triangle pairs before and after the additive
pose and rejects only a newly intersecting candidate. Point-only capture keeps
the 147 fitted probes but disables these triangle patches; it reproduces the
eight gust contacts and therefore acts as the negative control.

## Full 60 Hz audit

Each accepted scenario contains all five source clips plus a 360-frame
crossfade sequence:

| trace | frames |
| --- | ---: |
| `action_911_lookout` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfades | 360 |

That is 809 paired authored/live poses, 266,970 named pair-poses per scenario,
and 800,910 pair-poses across accepted gust, reverse and still traces. Endpoints
are included. The crossfade trace changes clips every 60 frames with a 0.2 s
blend.

| accepted trace | new intersections | unsafe baselines | guarded backoffs | largest additive displacement |
| --- | ---: | ---: | ---: | ---: |
| gust | 0 | 0 | 28 | 1.106 mm, split cloak |
| reverse | 0 | 0 | 32 | 1.110 mm, split cloak |
| still | 0 | 0 | 0 | 0.000361 mm numerical residual |

The gust trace performed 6,474,935 exact patch candidate checks and rejected
34 candidates before committing the prior safe pose. Reverse performed
6,476,993 checks and 31 rejections. Still performed 6,481,944 checks with no
rejection. Existing authored intersections remain baseline conditions; they
are not counted as new live collisions.

## Godot lifecycle trial

Godot 4.8 imported the actual GLB and completed 20,178 assertions with zero
failures. The test rejects a stale source hash, verifies begin/end ownership,
restores every unowned joint, rejects a one-second hitch and restores the
authored pose on reset. Dry response settled to 0.772 degrees summed across
the 12 controlled joints; wet response attenuated to 0.430 degrees. The frost
hold recorded 0.0 degrees relative drift under reversed flow, and thaw changed
the held response by 0.202 degrees.

The negative controls rejected 137 of 1,296 exaggerated joint configurations
and all 102 deliberately collapsed weighted-probe cases. These controls prove
that the fitted guard can reject invalid candidates; they are not representative
animation poses. The complete result is in
`weather-911-guardian-evidence/godot-lifecycle.json`.

## Visual review

`weather-911-guardian-evidence/authored-live-montage.jpg` compares authored and
live geometry at the same uphill-scan frame, shared orthographic camera and
approximate imported vertex-colour materials. Front, rear, side and crown/pack
views were inspected for discontinuity, pack inversion and obvious silhouette
breakage. None was observed. The response is intentionally subtle at this
frame; geometry reports, rather than image differencing, quantify it.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout. Put scratch captures
outside the checkout.

```sh
godot --headless --script response/live/weather_stress_911_guardian.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 911
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_911_guardian.py -- \
  "$SCRATCH/gust/911.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_911_guardian.gd -- \
  "$PWD/rigged/911.glb"
OPENBLAS_NUM_THREADS=1 python3 response/live/measure_lookout_911_action.py -- \
  "$SCRATCH/gust/911.json" "$SCRATCH/action-lookout-measurements.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/visual_weather_911_guardian.py -- \
  "$SCRATCH/gust/911.json" "$SCRATCH/visual"
```

Repeat capture and audit with `reverse`, `still` and `point-only`. The fit and
patch helper scripts reproduce the topology-derived probe and local triangle
documents from the retained rejected reports.

## Limits

- This is one isolated close-rig trial, not approval of any other ID or the
  production-wide response system.
- The audit samples at 60 Hz; it does not prove between-sample clearance.
- Nearest-vertex action distances are discrete measurements. The full BVH
  audit, not those distances, supplies sampled triangle-intersection evidence.
- The response is joint-driven and bounded. It is not cloth, hair, branch or
  botanical force simulation, and no elasticity value is claimed.
- The Blender montage approximates imported colours and surface parameters; it
  is not a Godot weather-shader comparison.
- No acoustic, renderer, GPU, crowd, hardware-performance or game-client claim
  is made.
