# 812 · Skeld Watch Runoff Guide

Plate 812 is an adult male Bearfolk Skeld Watch guide in a waxed olive cape, ochre load harness, layered storm sleeves, rope coil, paired rust map cases and strapped boots. The plate-specific action asks for runoff from both shoulders while walking, with the two pointed hem paths passing between rather than through the map cases. [Source proof](weather-812-bear-evidence/source-proof.json) binds this isolated trial to branch commit `9993dc2a7111359f4dab8a23996d6f4043ce8ada`, rig blob `dd3d4b866c5c599a8c63840c12dcaef5db676dd1` and close GLB SHA-256 `2f9b205858b9342c91e85c780a10ca82574a729b3ec6748b844bfe9921038e1e`.

The [controller](weather_fit_812_bear.gd) owns eight single-bone response chains: left/right cape panels, left/right vents, the short brush, both round ears and the rope coil. Its limits are 2.2–2.3° for the four waxed-canvas controls, 2.2° for the brush, 2.5° per ear and 2° for the coil. `Cross stitches and belt loops` moves with the cape because that mesh is skinned to the same panel and vent bones. Both map cases, layered sleeves and the remaining 21 named sections retain their imported transforms.

## Walking runoff action

[Action measurements](weather-812-bear-evidence/action-measurements.json) cover all 129 samples of `action_812_runoff` at 60 Hz. At every sample, independently for authored and live geometry, the test selects the actual lowest vertex among cape vertices carrying more than 50% combined skin weight on that side's panel and vent. It casts a gravity ray down the imported -Y axis against every actual triangle of both CPU-skinned map-case meshes. It also applies a conservative XZ map-case AABB-footprint test.

Across 1,032 point/case/state/frame combinations, there are zero vertical ray/triangle intersections and zero projected AABB overlaps. The worst live horizontal AABB clearance is 149.285 mm from the left point to the left case; the mirrored right-point/right-case minimum is 149.326 mm. The authored minima are 150.101 mm left and 150.127 mm right. The lowest-vertex sets change as the walking cape deforms, so the result follows the actual lowest point at each sample rather than a fixed marker.

[Matched views](weather-812-bear-evidence/matched.jpg) show authored geometry on the left and guarded gust response on the right at [action frame 128](weather-812-bear-evidence/pose.json), the measured worst clearance frame. Blue and orange spheres mark the actual lowest vertices and the vertical lines show their derived gravity rays. Those annotations are not model geometry or simulated water. The close row makes the central runoff channels and laterally separated map cases directly reviewable.

Relative to the atlas, the approved model preserves the bear silhouette, double hood, broad waxed cape, layered sleeves, ochre V-harness, rope coil, paired rust cases, loose trousers and strapped boots. Its approved production style is deliberately more compact and faceted: the fur is represented by modeled clumps rather than strands, the cape reads lighter and cleaner than the distressed near-black waxed reference, and the face, paws, cases and buckles are simplified. This trial does not revise those source-level differences.

## Full-clip collision audit

The five imported clips, `action_812_runoff` and a six-second crossfade are sampled at 60 Hz. Gust and reverse traces carry dry, wet, freeze and thaw flags; reverse inverts and strengthens the signed flow. Blender independently re-skins the captured poses and evaluates 153 named moving/moving and moving/rigid triangle-BVH pairs per pose. The named checks include the waxed cape against the rope coil, hood, both forearms, both layered sleeves, both map cases, trousers, harness and ruff; stitches against both cases and harness; brush against seat; each ear against ruff; and coil against harness.

| Trace | Poses | Pair/pose comparisons | Unsafe bases | New named-pair contacts | Peak cape | Peak brush | Backoffs |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gust](weather-812-bear-evidence/gust.json) | 809 | 123,777 | 0 | 0 | 0.982 mm | 0.856 mm | 0 |
| [Reverse](weather-812-bear-evidence/reverse.json) | 809 | 123,777 | 0 | 0 | 0.973 mm | 0.865 mm | 0 |
| [Still](weather-812-bear-evidence/still.json) | 809 | 123,777 | 0 | 0 | <0.001 mm | <0.001 mm | 0 |

All six moving sections exceed 0.1 mm in both weather traces. The still trace remains below 0.001 mm. Fourteen named pairs have persistent authored contact in all three accepted traces. These are attached seams and close construction regions already present in the authored pose; acceptance means the response introduced no previously absent named-pair contact, not that the asset is a zero-intersection mesh.

The point-only [preflight](weather-812-bear-evidence/preflight-point-only-gust.json) also passed. A deliberately premature reverse audit attempted to read its capture before the producer had finished and was rejected by the JSON parser; the [diagnostic](weather-812-bear-evidence/rejected-point-reverse-audit.log) is retained and is not counted as evidence of geometry failure or acceptance.

[Lifecycle testing](weather-812-bear-evidence/lifecycle.json) passes 19,218 checks. Wetness lowers summed settled offsets from 1.411° to 0.749°. Freeze holds with 0° relative drift, and thaw permits 0.678° of reversed change. All 22 deliberate weighted vertex-coincidence controls are rejected; 51 of 864 exaggerated angular controls trigger the fitted guard. Stale source hashes, duplicate lifecycle calls and a one-second hitch are also rejected.

## Scope and limits

This is an isolated Godot 4.8 and Blender 5.3.1 CPU-skinned trial. It does not change the approved rig, material registry, portraits, distance assets, production status, global queue or game client. It samples poses at 60 Hz rather than performing continuous collision detection. The runoff test is a gravity-ray geometry proxy, not a fluid, wetting or water-particle simulation. The visual review uses Blender approximations of source vertex colors and material parameters; it is not a Godot weather-shader or hardware-performance measurement. The result is review evidence for one approved close asset, not final live acceptance.

## Reproduction

Run from the 3D wardrobe directory with Godot 4.8, Blender 5.3.1, Python/NumPy and ImageMagick:

```bash
set -euo pipefail
L="$PWD/response/live"
D="$(mktemp -d)"

godot --headless --path "$PWD" --script "$L/weather_stress_812_bear.gd" -- "$PWD/rigged" "$D/control" unguarded 812
python3 "$L/fit_weather_probes_812_bear.py" "$D/control/812.json" "$D/probes.json"
cmp "$L/weather_probes_812_bear.json" "$D/probes.json"
godot --headless --path "$PWD" --script "$L/test_weather_fit_812_bear.gd" -- "$PWD/rigged/812.glb"

for trace in gust reverse still
do
  godot --headless --path "$PWD" --script "$L/weather_stress_812_bear.gd" -- "$PWD/rigged" "$D/$trace" "$trace" 812
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/audit_weather_812_bear.py" -- "$D/$trace/812.json" "$D/$trace.json"
done

python3 "$L/measure_runoff_812_action.py" -- "$D/gust/812.json" "$D/action-measurements.json"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$L/visual_weather_812_bear.py" -- "$D/gust/812.json" "$D/visual"
montage "$D"/visual/{front-quarter,rear-quarter,side,runoff-close}-{Authored,Live}.jpg -tile 2x4 -geometry +8+8 -background '#2f3133' "$D/matched.jpg"
```
