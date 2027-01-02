# 712 · The Cliff Climber: active fox weather trial

[Original concept and motion task](../../../veyr-wardrobe/plates/712.md). [Exact source proof](weather-712-fox-evidence/source-proof.json). This uses the approved close mesh, all approved skeleton joints and clips, and the existing Godot active additive layer; no client or rig change. The profile is a sampled secondary-motion proxy, not independently simulated individual hairs or fabric.

The short canvas climbing jacket clears the elevated thigh; the pale brush counterbalances, and the hip coil needs a much smaller cordage-response arc than the fur. Separately fit ears, brush, panel/hem, vents and coil, keeping the authored climb pose untouched. The matched render still has polygonal fur locks, overly smooth knee shields and blockier boots than the painted concept. Coil-thigh proximity is explicitly measured at every ledge-action sample; there is no claim of rope swing or friction simulation.

The initial low-amplitude calibration produced about 2 mm brush motion and was too subtle. Increased only the bounded additions, to a 3° total brush budget, 2° ears and lower garment/gear limits; the fitted skin-weighted clearance probes and actual Godot CPU-skinned meshes were then tested again. These are engineering limits selected by tests, not measured biomechanical coefficients.

| Actual 60 Hz scenario | Sampled poses | Named pair-poses | New named pair contact frames | Maximum added movement |
|---|---:|---:|---:|---:|
| [gust](weather-712-fox-evidence/gust.json) | 809 | 104,361 | 0 | 20.952 mm |
| [reverse](weather-712-fox-evidence/reverse.json) | 809 | 104,361 | 0 | 22.190 mm |
| [still](weather-712-fox-evidence/still.json) | 809 | 104,361 | 0 | 0.000 mm |

Five authored clips plus mixed crossfade. Gust and reverse include signed wind, vertical flow, carrier velocity, dry, wet, freeze and thaw. Still is a numerical control. Every named moving component moved in gust/reverse. Existing overlapping seams can change triangle pairs while a named contact remains: 104,361 named pair-poses are not a claim of continuous collision-free originals. See the detailed per-pair results. [Matched orthographic render](weather-712-fox-evidence/matched.jpg) comes from actual Godot skin transforms and is rendered in Blender with approximate authored color, not a Godot GPU material render.

## Specific plate task

[Nearest-vertex distances](weather-712-fox-evidence/action-clearances.json) are supplemental, not signed surface penetration distances.

- Left climbing coil / Joined seat and folded trousers: minimum authored 15.64 mm; minimum with gust 16.42 mm.
- White tipped brush / Left jacket point: minimum authored 19.04 mm; minimum with gust 18.99 mm.
- White tipped brush / Right jacket point: minimum authored 18.08 mm; minimum with gust 17.80 mm.

[Lifecycle](weather-712-fox-evidence/lifecycle.json): 15,378 checks, 0 failures; wet/dry summed local offset 4.702/7.467°, frozen relative drift 0.0560°, thaw delta 1.275°, 10/10 deterministic collapsed-probe rejections. [Lower-amplitude check](weather-712-fox-evidence/low-amplitude-gust.json) retained for comparison.

Rebuild using weather_stress_712_fox.gd with Godot 4.8 headless and the approved rigged folder, capture directory, scenario and ID. Use fit_weather_probes_712_fox.py on the unguarded capture to regenerate the hash-bound probes. Audit with Blender background and audit_weather_712_fox.py; render the matched pose with visual_weather_712_fox.py; measure action clearances with measure_fox_action_clearances.py and run test_weather_fit_712_fox.gd on the approved individual GLB.

This remains an isolated live-response trial: continuous cloth/skin contact, fur grooming, active GPU weather shading and actual rendered hardware performance remain unapproved. No production/live release record is asserted.
