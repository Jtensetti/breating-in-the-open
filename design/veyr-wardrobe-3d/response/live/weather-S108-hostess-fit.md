# S108 · The Ice Hotel Hostess

S108 is the adult Bearfolk Skeld Watch hostess in a red chevron-quilted coat, pale forearm and hem plates, platform boots, yellow spectacles, cyan rear Y and segmented amber guide line. The plate asks that the light strips remain separate from the quilted surface and continuous while she shortens her stride and turns into blowing snow. [Source proof](weather-S108-hostess-evidence/source-proof.json) binds this isolated trial to close GLB SHA-256 `b2ef14d2d88323b1a02150f7dbce3017808f0508bf7bd52ddfb7dd921af990d7` and the exact atlas page and image.

## Ownership correction

The first point-only controller gave the two imported skirt controls a 0.45° canvas response. A full Blender triangle audit found 11 newly intersecting left/right dress-panel poses among 315,510 pair/pose comparisons. Reducing the shell budget to 0.08° still produced the same 11 centre-seam contacts. Both rejected traces are retained as [point-only evidence](weather-S108-hostess-evidence/rejected-point-only-shell.json) and [reduced-shell evidence](weather-S108-hostess-evidence/rejected-reduced-shell-gust.json).

The accepted controller therefore owns only `ear.L`, `ear.R` and `tail`. The quilted shell, both light meshes, collar, spectacles, sleeves, plates, harness and boots retain their imported animation. This is a deliberate plate-specific design choice: a small additive shell motion is less valuable than keeping the guide line and centre seam intact. It also avoids pretending that a rigid two-bone skirt is cloth simulation.

## Snow-turn action

[Action measurements](weather-S108-hostess-evidence/action-turning.json) cover all 129 frames of `action_S108_snow` at 60 Hz. `Amber strips` and `Cyan guidance` are distinct named meshes with 694 and 270 vertices. Both import with emission enabled and energy 1.0. Across the complete action their guarded authored-to-live displacement is exactly 0 mm. The minimum amber-to-shell nearest-vertex gap remains exactly 3.205054 mm and the maximum change in that discrete gap is 0 mm. This establishes continuity of the approved geometry under this additive layer; it does not establish GPU brightness or bloom.

The authored short-turn proxy records 908.695 mm of left-boot centroid travel, 677.399 mm on the right and a 47.213 mm stance-width range. These are geometric action measurements, not foot-planting or gameplay displacement claims.

## Collision and environment checks

The five imported clips plus a six-second crossfade are sampled at 60 Hz. Blender re-skins actual captured geometry and compares all three moving named sections against each other and all 36 animator-owned named sections: 111 pairs and 89,799 pair/pose comparisons per accepted trace.

| Trace | Poses | Pair/pose comparisons | Unsafe bases | New named-pair contacts | Left ear peak | Right ear peak | Tail peak |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-S108-hostess-evidence/gust.json) | 809 | 89,799 | 0 | 0 | 0.606 mm | 0.613 mm | 1.382 mm |
| [Reverse](weather-S108-hostess-evidence/reverse.json) | 809 | 89,799 | 0 | 0 | 0.608 mm | 0.614 mm | 1.388 mm |
| [Still](weather-S108-hostess-evidence/still.json) | 809 | 89,799 | 0 | 0 | <0.001 mm | <0.001 mm | <0.001 mm |

[Godot lifecycle testing](weather-S108-hostess-evidence/lifecycle.json) passes 20,178 checks with zero failures. Wet response lowers the settled sum from 1.232° to 0.723°. Freeze holds with 0° relative drift and thaw permits 0.794° of reversed change. All 35 weighted coincident-vertex controls are rejected; 38 of 324 exaggerated angular cases trigger the fitted guard. Stale source hashes, duplicate begin/end calls, ownership of every non-ear/tail bone and a one-second hitch are checked.

## Visual review and scope

[Matched views](weather-S108-hostess-evidence/matched.jpg) show authored geometry on the left and accepted gust response on the right at the measured peak tail frame. The [manual review](weather-S108-hostess-evidence/visual-review.json) confirms an unbroken rear guide line and unchanged quilted centre seam. The approved model preserves the bear silhouette and faction language, but its faceted fur, smooth red shell, foil inserts and small hardware remain simpler than the painted concept.

This is an isolated Blender 4.3.2 and Godot 4.8 CPU-skinned trial. It samples at 60 Hz rather than continuously. It does not change the approved model, rig, materials, distance assets, portrait, production register, global quality count or game client. It contains no rendered hardware-performance measurement and is not global live-response acceptance.

## Reproduction

Run from `design/veyr-wardrobe-3d` with Python/NumPy/SciPy, Blender and Godot:

```bash
L="$PWD/response/live"
D="$(mktemp -d)"
godot --headless --path "$PWD" --script "$L/weather_stress_S108_hostess.gd" -- "$PWD/rigged" "$D/control" unguarded S108
python3 "$L/fit_weather_probes_S108_hostess.py" "$D/control/S108.json" "$D/probes.json"
cmp "$L/weather_probes_S108_hostess.json" "$D/probes.json"
godot --headless --path "$PWD" --script "$L/test_weather_fit_S108_hostess.gd" -- "$PWD/rigged/S108.glb"
for trace in gust reverse still; do
  godot --headless --path "$PWD" --script "$L/weather_stress_S108_hostess.gd" -- "$PWD/rigged" "$D/$trace" "$trace" S108
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_S108_hostess.py" -- "$D/$trace/S108.json" "$D/$trace.json"
done
python3 "$L/measure_turning_S108_action.py" "$D/gust/S108.json" "$D/action.json"
```
