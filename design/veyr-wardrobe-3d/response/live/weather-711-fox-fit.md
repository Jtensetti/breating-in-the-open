# 711 · The Tracker in the Snow Pass: active fox weather trial

[Original concept and motion task](../../../veyr-wardrobe/plates/711.md). [Exact source proof](weather-711-fox-evidence/source-proof.json). This uses the approved close mesh, all approved skeleton joints and clips, and the existing Godot active additive layer; no client or rig change. The profile is a sampled secondary-motion proxy, not independently simulated individual hairs or fabric.

The snowy tracker’s thick brush and tufted ears need a softer response than her quilted wool split skirt; the flap and two vents need bounded movement so they do not strike the brush while she balances across the slope. A separate diamond flap bone was kept distinct from the tail. Fit panel/hem, vent, diamond and brush chains, with a fur response on ears and brush. The atlas wants the flap to ride over the brush: the source has a visible clearance and does not simulate direct flap-on-fur contact. The source coat still lacks the fine quilt relief, boot forms are angular and fur is composed of coarse directional leaf-like tufts. The matched render shows the existing coat and white tail tip at the identical balance pose.

The initial low-amplitude calibration produced about 2 mm brush motion and was too subtle. Increased only the bounded additions, to a 3° total brush budget, 2° ears and lower garment/gear limits; the fitted skin-weighted clearance probes and actual Godot CPU-skinned meshes were then tested again. These are engineering limits selected by tests, not measured biomechanical coefficients.

| Actual 60 Hz scenario | Sampled poses | Named pair-poses | New named pair contact frames | Maximum added movement |
|---|---:|---:|---:|---:|
| [gust](weather-711-fox-evidence/gust.json) | 809 | 145,620 | 0 | 20.238 mm |
| [reverse](weather-711-fox-evidence/reverse.json) | 809 | 145,620 | 0 | 21.222 mm |
| [still](weather-711-fox-evidence/still.json) | 809 | 145,620 | 0 | 0.000 mm |

Five authored clips plus mixed crossfade. Gust and reverse include signed wind, vertical flow, carrier velocity, dry, wet, freeze and thaw. Still is a numerical control. Every named moving component moved in gust/reverse. Existing overlapping seams can change triangle pairs while a named contact remains: 145,620 named pair-poses are not a claim of continuous collision-free originals. See the detailed per-pair results. [Matched orthographic render](weather-711-fox-evidence/matched.jpg) comes from actual Godot skin transforms and is rendered in Blender with approximate authored color, not a Godot GPU material render.

## Specific plate task

[Nearest-vertex distances](weather-711-fox-evidence/action-clearances.json) are supplemental, not signed surface penetration distances.

- Winter brush / Diamond tail flap: minimum authored 26.22 mm; minimum with gust 26.19 mm.
- Winter brush / Left channel quilt and split skirt: minimum authored 26.41 mm; minimum with gust 26.32 mm.
- Winter brush / Right channel quilt and split skirt: minimum authored 28.54 mm; minimum with gust 28.48 mm.

[Lifecycle](weather-711-fox-evidence/lifecycle.json): 15,378 checks, 0 failures; wet/dry summed local offset 5.716/9.451°, frozen relative drift 0.0000°, thaw delta 1.397°, 4/4 deterministic collapsed-probe rejections. [Lower-amplitude check](weather-711-fox-evidence/low-amplitude-gust.json) retained for comparison.

Rebuild using weather_stress_711_fox.gd with Godot 4.8 headless and the approved rigged folder, capture directory, scenario and ID. Use fit_weather_probes_711_fox.py on the unguarded capture to regenerate the hash-bound probes. Audit with Blender background and audit_weather_711_fox.py; render the matched pose with visual_weather_711_fox.py; measure action clearances with measure_fox_action_clearances.py and run test_weather_fit_711_fox.gd on the approved individual GLB.

This remains an isolated live-response trial: continuous cloth/skin contact, fur grooming, active GPU weather shading and actual rendered hardware performance remain unapproved. No production/live release record is asserted.
