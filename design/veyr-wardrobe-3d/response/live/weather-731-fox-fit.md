# 731 isolated live-response trial — rejected

## Scope

This trial targets only the approved close rig for **731 · The Cherry Picker**.
It does not edit the GLB, materials registry, game client, or production status.
The exact rig SHA-256 is
`9c3db448694ba5595d598d9bdd468c4821a70669c2a7ce3416ad02429ec09970`.

The fitted response addresses the seven-bone brush, two two-bone ear chains,
the independently weighted centre load, sash knot, left/right apron panels and
hems, and left/right rear vents. The Godot capture covers the five authored
clips plus a 360-frame crossfade sequence at 60 Hz.

## Plate-action measurement

The retained sampled action trace contains 129 frames. Both hand origins are
above the head origin for frames 33–96 inclusive (64 frames), with a minimum
15.446 mm margin and a peak lower-hand margin of 249.410 mm. At those frames,
the selected upper fold rims remain about 304 mm apart in both authored and
live samples. The selector uses dominant `panel.L`/`panel.R` vertices above
source-space Y 0.88 m (9 left and 17 right vertices). These are discrete,
unsigned vertex measurements, not continuous signed surface clearances.

The centre fold has 420 vertices dominated by the independent `load` bone in
the captured skin. The active traces displaced that group by several
millimetres while retaining the two-hand reach. Exact scenario values are in
`action-measurements-pre-final.json`; those measurements predate the final rejected
guard revision and therefore remain diagnostic evidence only.

## Collision iterations and final result

The first full gust BVH trace found new intersections at the open fold/sash
knot, fold/left tie, and gusset/skirt contacts. Local one-ring triangle guards
were fitted from those exact imported triangles. A later reverse trace exposed
additional fold/knot and fold/right-tie contacts, which were also added.

The final retained gust trace has zero newly introduced Blender BVH pair poses,
but it is **not a pass**: the conservative fragile-edge guard reports 702 unsafe
baselines and 2,271 chain backoffs. All eleven monitored sections still show
motion above 0.1 mm, but the unsafe-baseline count invalidates the run. Earlier
less-conservative revisions kept unsafe baselines at zero but left one or two
micron-scale fold/tie or fold/knot BVH regressions. Assertions were not relaxed.

The Godot lifecycle test exercised dry, wet, freeze and thaw behaviour,
collapsed-probe negatives, and forced guard rejection with zero lifecycle
failures in its retained run. That does not override the failed sampled BVH
gate. Reverse and still reports in this evidence directory are retained for
diagnosis but are not a coherent final set against the last guard revision.

## Genuine limitations

- No production or live-collision acceptance is claimed.
- The final gust revision fails because 702 authored baselines become unsafe.
- No coherent final gust/reverse/still triplet exists for the last guard code.
- The visual matched-pose render was not completed after the blocking audit.
- Blender BVH checks are discrete 60 Hz samples, not continuous collision.
- Godot CPU skinning and lifecycle tests do not prove GPU cost or rendering.
- The `.glb` remains byte-identical; this trial does not repair the near-tangent
  authored fold/tie seam that makes tiny secondary motion numerically fragile.

The next valid step is an authored geometry/weight correction at that seam or a
more local analytical edge constraint, followed by a fresh three-scenario
capture, all Blender BVH audits, lifecycle negatives, and matched visual review.
