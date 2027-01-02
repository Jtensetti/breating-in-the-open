# V110 — The Lift Mechanic: bounded tail response and landing action audit

## Decision

V110 receives one opt-in additive response chain: `tail`, `curl`, `curl_02` … `curl_08`. It is a small environmental offset over the evaluated authored pose. The landing, both return springs, their pistons and stops, both boots, satchel/straps, natural hand, articulated metal arm and all locomotion remain animator-owned.

The exact close asset is SHA-256 `10dd2c987f918c8d8a709041153a8eea226fc5bc86f2b5efafff8498411cb30b`. Installation rejects any other hash. The current material binding classifies `Prehensile tail / Dyed surfaces` as `scale`; the layer therefore uses the registry's normalized scale coefficients (`flexibility 0.05`, `absorbency 0.08`, `damping 0.62`). These are artistic calibration values, not measured tissue properties.

The registered geometric limit is 12 degrees summed across nine links. The scale coefficient makes the actual response much smaller: 0.689645 mm peak in gust and 0.700325 mm in reverse. Still air remains at floating-point noise (0.000189 mm).

## Exact sampled coverage

Each scenario evaluates the five real clips plus a six-second crossfade sequence at 60 Hz:

| Take | Paired poses |
| --- | ---: |
| `action_V110_land` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfade | 360 |
| **Total per scenario** | **809** |

For every authored/live pair, Blender CPU-skins the exact imported close topology. `Prehensile tail` is tested against all other 32 named sections: 32 pairs × 809 poses = 25,888 pair-poses per scenario. The accepted gust, reverse and still captures each report zero introduced overlap states, zero unsafe authored baselines and zero guard backoffs. The unguarded calibration capture is retained as a control and also happened to remain clear at this final narrow amplitude; this does not remove the production guard.

The tail has an intentional authored root junction with `Vent` and `Overalls and brass zip` in all poses. Acceptance forbids a new section overlap state, rather than pretending that designed root attachment is air-gapped. Triangle-pair changes inside those already attached root junctions are reported in the BVH JSON.

## Landing action measurements

`action-check.json` measures all 129 60 Hz action frames on both authored and live topology.

- First sole contact within the 1 mm floor band: frame 29.
- Minimum spring spans: 155.581741 mm left and 155.497986 mm right at frame 48, 19 samples after contact.
- Source 30 Hz minimum axial turn margins: 13.3434 mm left and 13.3326 mm right at source frame 24.
- Capture/source minimum-span maximum disagreement: 0.0000414 mm.
- Non-adjacent coil self-intersection frames: 0 authored / 0 live on both sides.
- Spring intersection with corresponding trouser, boot, piston, upper stop or lower stop: 0 authored / 0 live for every pair.
- Source fingertip/buckle control-point reach: 2.2984–2.5876 mm. Exact captured mesh-surface closest approach is 5.165415 mm at 60 Hz frame 92. Both are unchanged by live response.
- Minimum action tail clearance is 26.572526 mm to the right trouser leg, 29.113340 mm to the left trouser leg, more than 207 mm to either boot, and 283.347919 mm to the satchel. Tail floor clearance remains at least 274.225464 mm authored and 274.442841 mm live.
- Maximum live vertex delta for every action-owned measured section is exactly 0.0 mm.

The source reach metric is a bespoke fingertip/buckle control point and the capture metric is literal imported mesh-to-mesh distance; they answer slightly different questions and are intentionally reported separately.

## Lifecycle and ownership

Godot 4.8 executed 16,836 assertions with zero failures:

- stale hash, end-without-begin, duplicate begin/end and one-second hitch are rejected;
- `begin_pose()` restores the authored pose before every evaluation;
- all 23 explicitly checked action bones remain unchanged;
- dry and wet scale-profile responses are bounded;
- freeze holds exactly in the test (`0.0°` drift) and thaw changes by `0.055953°`;
- reset restores the exact authored landing pose.

The rejected overdrive control tried 324 independent ±90° axis rotations outside the production budget; three violated the fitted clearance envelope. It is preserved in `rejected-tail-overdrive.json` and was never accepted as production motion.

## Visual review

`authored-live-montage.jpg` uses shared orthographic framing for authored/live front, quarter, rear, tail, mechanism and reach views. `concept-comparison.jpg` places the exact concept beside authored front/rear proxy renders. The proxy uses captured source vertex colours and source metallic/roughness only; it is not Godot shader or hardware evidence.

The model preserves the concept's green knobbly head, amber eyes/goggles, navy coverall, red satchel, single metal arm, exposed knee shocks, red-toe boots and spiral tail. Recorded deviations include the cleaner low-poly surface treatment, broader game proportions, larger angular pale back/shoulder plate, more outboard spring assemblies, and a paler/thicker tail spiral.

## Reproduction

From `design/veyr-wardrobe-3d/response/live` with Godot 4.8 and Blender 4.3.2:

```sh
godot --headless --script weather_stress_V110_lift_mechanic.gd -- \
  ../../rigged/V110.glb /tmp/V110-gust gust
blender -b --python audit_weather_V110_lift_mechanic.py -- \
  /tmp/V110-gust.json /tmp/V110-gust-audit.json
godot --headless --script test_weather_fit_V110_lift_mechanic.gd -- \
  ../../rigged/V110.glb /tmp/V110-lifecycle.json
blender -b --python measure_V110_lift_action.py -- \
  /tmp/V110-gust.json ../../production/poses/V110.json /tmp/V110-action.json
```

Repeat capture/audit with `reverse`, `still` and `unguarded`. `fit_weather_probes_V110_lift_mechanic.py` rebuilds the conservative point guard from an unguarded authored capture; `visual_weather_V110_lift_mechanic.py` rebuilds the same-pose proxy views.

## Claim boundary

This package proves discrete 60 Hz CPU-skinned pose samples, exact restoration, bounded ownership and named-section BVH results. It does **not** claim continuous collision detection, physical spring forces, a lift-car payload, a physical grasp, Godot GPU rendering, or hardware performance. No source model, rig, production status, registry, game client, branch, or other ID is modified.
