# 921 · Forest-guardian live response trial

This isolated trial adds bounded secondary response to the existing verified
ID 921 rig without changing the GLB, authored animations, source model,
materials, portrait, or client. It targets the plate's `action_921_lookback`
motion check and keeps all evidence local to the design response layer.

## Ownership decision

The live layer owns exactly four single-bone sections:

- `side.L` → `Left shoulder plait`
- `side.R` → `Right shoulder plait`
- `plait` → `Rear plait and woven tendril`
- `knot` → `Gathered side knot and tails`

The living antlers, green shoots and seasonal leaves remain authored together.
An initial calibration that drove `spray.L` and `spray.R` separately introduced
86 left and 43 right leaf/antler pair-poses. That trial is retained as
`weather-921-guardian-evidence/rejected-leaf-ownership.json`; it is not the shipped
controller. Restricting ownership to plaits and knot removed those contacts
without an exact triangle patch, so the final probe file contains no patches.

## Runtime behavior

`weather_fit_921_guardian.gd` applies a bounded additive response after authored
animation evaluation. Fifty-one skin-weighted point-pair guards were fitted
from every authored pose in the captured clip set. Hair and linen use the
shared material-response profiles; wet state attenuates the response, frozen
state holds it, and thaw resumes it.

The controller rejects a stale GLB hash. It restores the authored local pose
before every animation evaluation and owns no bone outside the four listed
above.

## Verified scope

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_921_lookback`, idle, walk, run, turn) plus a 360-frame crossfade
sequence. Blender audited every moving named mesh against every other named
mesh: 130 named pairs and 105,170 pair-poses per scenario.

| Scenario | New sampled triangle contacts | Unsafe authored bases | Peak movement |
|---|---:|---:|---:|
| Gust | 0 | 0 | 4.822 mm |
| Reverse gust | 0 | 0 | 4.845 mm |
| Still air | 0 | 0 | 0.000255 mm numerical maximum |
| Unguarded calibration | 0 | 0 | 4.822 mm |

The reverse trace made one normal probe backoff; no unsafe baseline was kept.
The Godot lifecycle test completed 22,094 checks with zero failures, including
stale-hash rejection, exact pose restoration, ownership, wet attenuation,
freeze, thaw, 61/432 forced angular guard rejections, and 32/32 weighted
coincident-probe rejections.

## Action-specific result

At frame 50, the authored horizontal head-to-chest look-back angle reaches
69.420°. Across all 129 action frames, the smallest live nearest-vertex gap
between any driven plait and the living branch/leaf system is 20.052 mm. The
smallest live knot-to-named-riding-patch gap is 29.731 mm.

There is **no saddle mesh** in the GLB. The model contains meshes named
`Left suede thigh and saddle patch` and `Right suede thigh and saddle patch`;
they are clothing/riding-patch proxies. This trial does not claim saddle
clearance.

## Evidence boundary

- Triangle results are discrete 60 Hz Blender BVH checks, not continuous cloth
  collision proof.
- Nearest-vertex action measurements are diagnostics, not pressure or contact
  simulation.
- The montage is a Blender CPU-skinned comparison using approximated source
  albedo/metallic/roughness. It is not a Godot GPU or weather-shader capture.
- No GPU performance or global 213-model result is claimed.

Run the controller lifecycle test:

```bash
godot --headless --path design/veyr-wardrobe-3d \
  --script response/live/test_weather_fit_921_guardian.gd -- \
  design/veyr-wardrobe-3d/rigged/921.glb
```

The full capture, Blender audit, action measurement and visual commands are
recorded in `weather-921-guardian-evidence/verification.md`.
