# Plate 823 — Bearfolk child riding-lean live response

## Scope and source lock

This is an isolated Godot 4.8 and Blender 4.3.2 response trial for the already verified `823.glb` rig at branch source `dd2e19a140734f122178138918f9d2a7090f9e11`. The rig SHA-256 is `ff093b3dcc52419c61073211da898122944eca615c1c19e0a4d49a19983ae8be`; stale hashes are rejected at installation. The work does not change the rig, source model, materials registry, portraits, base response layer, or game client.

Plate 823 depicts a fully covered, age-appropriate Stormkin Bearfolk child in a green riding coat, red cap, brown sash with a side knot, three wooden toggles, underarm wedges, red horse embroidery, and a back opening for the tail. The supplied GLB contains no physical horse, saddle, or reins. Meshes named `Left red horse` and `Right red horse` are decorative coat appliques, not mounts, so seated support, stirrup, saddle, and rein contact cannot be claimed.

## Authored action result

The imported `action_823_lean` clip has 129 samples at 60 Hz. It performs the requested seated forward lean and uses the existing `WaistFold` deformation to squash the front sash area. No new sash, knot, toggle, or mount bones were invented.

| Measured condition | Result |
|---|---:|
| `Cloth girdle` vertices with `WaistFold` weight > 0.2 | 142 |
| Weighted-band depth at frame 0 | 85.201 mm |
| Minimum weighted-band depth, frame 63 | 76.959 mm |
| Authored depth reduction | 8.241 mm |
| Maximum weighted vertex travel | 15.373 mm |
| Minimum `WaistFold` relative principal scale | 0.610 |
| Side-knot lateral centroid offset from hips | >= 120.641 mm |
| Side knot to toggle 495 | >= 29.721 mm |
| Side knot to toggle 563 | >= 41.596 mm |
| Side knot to toggle 635 | >= 83.513 mm |
| Live long/short tie to any toggle | >= 52.070 mm |
| Live tail to both skirts and both red-horse decorations | >= 21.262 mm |

The `Cloth girdle`, `Side knot`, and three oak toggles remain authored-only in the additive layer. The side knot is weighted entirely to `hips`; toggles 495, 563, and 635 are driven by `hips`, `spine`, and `chest` respectively. The sash squash is therefore an authored `WaistFold` deformation rather than pressure simulation. Measurements are discrete 60 Hz vertex samples, not continuous collision.

## Owned response and collision model

The response owns only existing rig chains:

| Anchor | Existing chain | Limit | Material profile |
|---|---|---:|---|
| `hips` | `tail` | 0.75° | `fur_bear` |
| `head` | `ear.L` | 0.60° | `fur_bear` |
| `head` | `ear.R` | 0.60° | `fur_bear` |
| `hips` | `panel.L` | 0.55° | `canvas` |
| `hips` | `panel.R` | 0.55° | `canvas` |
| `hips` | `vent.L` | 0.50° | `canvas` |
| `hips` | `vent.R` | 0.50° | `canvas` |
| `hips` | `tie`, `fringe` | 0.80° | `canvas` |

Those bones influence eleven named mesh sections: `Short tawny tail`, both cup ears, both riding skirts, both decorative red horses, both ties, `Dark coat underlap`, and `Riding pocket`. The remaining 24 named meshes are obstacles. Eighty-eight fitted weighted point guards were derived from the actual imported skin. A byte-for-byte refit reproduced `weather_probes_823_bear.json`.

The first diagnostic run was deliberately rejected: `Dark coat underlap` moved under the controlled panel/vent bones but had initially been classified as static. A complete weight inspection added it and `Riding pocket` to the controlled set. All five trace pairs were then regenerated atomically and size-checked before accepted auditing; the static-equality assertion was not weakened.

## Sampled verification

All imported clips (`action_823_lean`, `idle-loop`, `run-loop`, `turn`, `walk-loop`) plus a six-stage, 360-sample crossfade were captured. Each scenario contains 809 paired authored/live poses. Each final binary is exactly 2,873,568 bytes: `809 × 2 × 37 × 12` little-endian float32 values.

| Scenario | Weather states | Poses | Named pairs | Pair-poses | Backoffs | Unsafe authored bases | Introduced contact pair-poses |
|---|---|---:|---:|---:|---:|---:|---:|
| signed gust | dry / wet / frozen | 809 | 319 | 258,071 | 0 | 0 | 0 |
| reversed signed gust | dry / wet / frozen | 809 | 319 | 258,071 | 0 | 0 | 0 |
| still air | dry | 809 | 319 | 258,071 | 0 | 0 | 0 |
| point guards only | dry / wet / frozen | 809 | 319 | 258,071 | 0 | 0 | 0 |

The point-only result equals the guarded gust result for contacts, so no local triangle patch was fitted. The highest gust displacement was 1.342 mm on `Right riding skirt`; still-air displacement for every controlled section remained below 0.000182 mm. Every controlled section exceeded 0.1 mm at least once under both gust directions.

Lifecycle testing completed 19,698 checks with zero failures. It rejected stale source, duplicate begin/end, end-without-begin, a one-second hitch, 81 of 972 deliberately exaggerated angular guard cases, and all 39 weighted vertex-coincidence negative controls. Wet response settled below dry response (1.272° versus 2.125° summed section rotation); frozen reversed-flow drift stayed at 0.05595°, and thaw produced 0.67609° relative change.

The matched visual uses the same authored and live `action_823_lean` frame 63, camera, render settings, and orthographic framing. The selected frame is the minimum measured `WaistFold` band depth. The additive displacement at that exact live pose is 0.305 mm, hence its visible difference is intentionally subtle.

## Atlas comparison and deviations

The model preserves the atlas-readable three-toggle front, side-tied sash, wide folded collar, underarm contrast wedges, cuff tabs, front pocket, cap, tail opening, split riding skirt, and paired red horse motifs. The delivered base is much more stylized and lower-poly than the atlas: fur is represented by faceted clumps rather than directional strands, the green coat is lighter and flatter, the sash/cap read salmon-pink instead of dark brown/russet, seam and embroidery density is reduced, boots and paws are simplified, and the seated action spreads the front coat panels more strongly than the standing reference. This trial does not repaint or remodel those approved base deviations.

## Rebuild

Run from `design/veyr-wardrobe-3d/response/live` after confirming the locked 823 source:

```bash
godot --headless --path . --script weather_stress_823_bear.gd -- ../../rigged ./capture/control unguarded 823
godot --headless --path . --script weather_stress_823_bear.gd -- ../../rigged ./capture/gust gust 823
godot --headless --path . --script weather_stress_823_bear.gd -- ../../rigged ./capture/reverse reverse 823
godot --headless --path . --script weather_stress_823_bear.gd -- ../../rigged ./capture/still still 823
godot --headless --path . --script weather_stress_823_bear.gd -- ../../rigged ./capture/point-only point-only 823
godot --headless --path . --script test_weather_fit_823_bear.gd -- ../../rigged/823.glb
python3 fit_weather_probes_823_bear.py capture/control/823.json /tmp/823-probes.json
blender --background --python audit_weather_823_bear.py -- capture/gust/823.json weather-823-bear-evidence/gust.json
blender --background --python measure_riding_823_action.py -- capture/gust/823.json weather-823-bear-evidence/action-measurements.json
blender --background --python visual_weather_823_bear.py -- capture/gust/823.json /tmp/823-visual
```

The collision audit is a full named-pair BVH comparison of the captured, CPU-skinned geometry, but only at discrete samples. The test is isolated evidence: it is not continuous-collision proof, cloth-pressure simulation, horse-contact proof, GPU or hardware performance evidence, crowd testing, client integration, or production-wide acceptance.

## Evidence

- `weather-823-bear-evidence/source-proof.json` — immutable input identities and tool versions
- `weather-823-bear-evidence/action-measurements.json` — authored squash and measured clearances
- `weather-823-bear-evidence/gust.json`, `reverse.json`, `still.json`, `point-only.json` — complete named-pair audits
- `weather-823-bear-evidence/lifecycle.json` — state and negative-control measurements
- `weather-823-bear-evidence/matched.jpg`, `pose.json` — matched authored/live visual and exact selection
- `weather-823-bear-evidence/rejected-classification.json` — rejected first classification and correction
