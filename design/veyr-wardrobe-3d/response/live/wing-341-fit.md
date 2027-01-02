# 341 · Opening the near pair in wind — guarded close-wing response

This standalone partial-live prototype follows [At the Turn of the Tide](../../lod/341.md). It retains the verified adult Merefolk Wingfolk close GLB and all four original, independently weighted membrane chains, including the near-pair-first action. The silk shoulder fall, wrap, sash and hair remain authored animation; their actual mesh surfaces participate as obstacles, not simulated cloth.

[wing_fit_341.gd](wing_fit_341.gd) follows the existing bounded additive layer. It explicitly admits only the current close source SHA-256, matching the material roster and [25 mesh-weighted point-pair probes](wing_probes_341.json). Those probes fit the imported four separate membranes, lapped sea silk, clavicles/back and the right shoulder fall from the actual close skin. In this individual the opposed short wing tips can be near one another; the tighter provisional three-degree chain bend budget (2.2 Hz) reflects the smaller original gap. It is not a measured physical stiffness. Each chain gets its own measured chest-local rest-span direction and the existing membrane family profile. The driver preserves ordinary animation ownership, dampens wet response and holds relative wing bend during freeze. Use the same begin/evaluate/end lifecycle as [313](wing-313-fit.md), but instantiate the 341 fit per 341 actor. It rejects a mismatched model digest.

## Active imported-mesh tests

Four Godot 4.8 traces (gust, reversed flow, still air and unguarded comparison) each evaluate 809 paired authored and candidate poses of the real imported model at 60 Hz. Five clips plus the 360-frame six-state crossfade include the exact near-opening action. Each moving trace includes dry (439), wet (193), frozen-wet (177) samples and thaw, horizontal wind, updrafts, gusts and time-varying carrier velocity. The independently audited geometry uses exported inverse binds, actual skin weights and Godot bone matrices; Blender 5.3.1 BVH checks the six membrane pairs and 64 membrane/obstacle pairs in each paired pose: **56,630 pair/pose combinations per trace, 226,520 in total**. All 16 obstacle meshes remained identical between the ordinary and additive poses. No sampled candidate or control intersections, unsafe baseline or runtime backoff occurred. The separate forced-pose test does exercise guard rejection.

| Trace | Long left/right peak vertex motion | Short left/right | Intersection poses |
| --- | ---: | ---: | ---: |
| [Gust + wet/frost/thaw](wing-evidence/341/gust.json) | 23.20 / 23.18 mm | 15.66 / 15.67 mm | 0 |
| [Reverse + wet/frost/thaw](wing-evidence/341/reverse.json) | 23.06 / 23.10 mm | 15.62 / 15.64 mm | 0 |
| [Still](wing-evidence/341/still.json) | <0.001 mm | <0.001 mm | 0 |
| [Unguarded control](wing-evidence/341/initial.json) | 23.20 / 23.18 mm | 15.66 / 15.67 mm | 0 |

[Lifecycle test](wing-evidence/341/lifecycle.txt): 23,533 checks, zero failures, including restoration of all 56 original bone rotations, stale-source rejection and unchanged unowned joints. Fixed-animation dry aggregate local rotation 9.528°, wet 9.281°, frozen relative drift 0°, thaw 1.566° maximum local offset change. Three of 216 deliberate extreme joint configurations were rejected. These are aggregate local angles, not a measured single-wing tilt.

## Reproduce

From `design/veyr-wardrobe-3d`:

```sh
set -eu
base="$PWD/response/live"
out=$(mktemp -d)
godot --headless --path "$PWD" --script "$base/wing_stress_341.gd" -- "$PWD/rigged" "$out/initial" unguarded
OPENBLAS_NUM_THREADS=1 python3 "$base/fit_wing_probes_341.py" "$out/initial/341.json" "$out/probes.json"
cmp "$out/probes.json" "$base/wing_probes_341.json"
for scenario in gust reverse still; do
    godot --headless --path "$PWD" --script "$base/wing_stress_341.gd" -- "$PWD/rigged" "$out/$scenario" "$scenario"
done
for scenario in initial gust reverse still; do
    OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$base/audit_wing_341.py" -- "$out/$scenario/341.json" "$out/$scenario.json"
done
godot --headless --path "$PWD" --script "$base/test_wing_fit_341.gd" -- "$PWD/rigged/341.glb"
```

This is actual mesh-level sampled motion, not full cloth/hair/antenna/metal response, continuous collision, material deposition and render-state proof, distance-switch live integration, or crowd hardware profiling. It is not a full live-acceptance record. The game client is untouched. Next: independently author the right shoulder fall, sash and rear wrap response with signed wind/contact constraints; test combined movement against the wings and the body, plus actual renderer wet/frost appearance.
