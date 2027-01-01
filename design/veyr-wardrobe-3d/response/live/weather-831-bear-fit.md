# 831 · The Baker of Old Kettle · isolated live-response trial

This checkpoint adds an isolated, collision-aware additive response trial for the already verified `831.glb`. It does not replace the rig, animations, base model, material registry, portrait, production status or game client. All measurements use close-rig SHA-256 `11288dc92ebf04577f1aeff61745201935308ab1df99e1b64b9bb8a31f38611d` from branch head `64a15854c0725d5a00418d28a62ad9b2b6f39c78`.

## Plate reading and authored design

The plate identifies an adult Hearthbound Bearfolk baker in Kharoven. Round ears clear the blue floral kerchief, whose nape tie sits behind the head. A claret waistcoat with three loaf clasps contains the torso, cream sleeves billow over gathered cuffs, a mustard sash crosses the striped apron, and a short brown tail interrupts the full rear skirt. The functional brief is specific: both paws press onto a low worktop while the generous sleeves compress above their cuffs and remain out of the dough.

The close source preserves that hierarchy but is deliberately more faceted than the painting. Fur locks, cloth weave, linen creases, apron wear and floral stitching are simplified. Wheat and kerchief flowers read as raised ornaments or vertex-colour motifs instead of dense thread. The source contains no worktop or dough mesh, so this trial cannot fabricate or verify either contact surface.

The imported asset has 30 named mesh parts, one 45-joint skin and five clips: `action_831_press`, `idle-loop`, `run-loop`, `turn` and `walk-loop`. The stress capture adds a 360-frame crossfade sequence spanning the imported clips.

## Plate-specific response

Seven actual secondary bones are registered as bounded chains:

| Root | Secondary bone | Limit | Frequency | Profile |
| --- | --- | ---: | ---: | --- |
| `forearm.L` | `gather.L` | 0.82° | 2.10 Hz | linen |
| `forearm.R` | `gather.R` | 0.82° | 2.10 Hz | linen |
| `head` | `ear.L` | 0.30° | 1.45 Hz | bear fur |
| `head` | `ear.R` | 0.30° | 1.45 Hz | bear fur |
| `head` | `knot` | 0.44° | 2.10 Hz | linen |
| `front` | `sash` | 0.52° | 1.85 Hz | cordage |
| `hips` | `tail` | 0.42° | 1.55 Hz | bear fur |

Actual skin weights make seven named parts respond: the left and right baker sleeves, both rounded ears, the nape knot, sash ends and short tail. All 23 remaining named parts are byte-identical between authored and candidate captures. In particular, both paws, both gathered cuffs, the kerchief body, waistcoat, loaf clasps, skirt and apron stay authored.

The guard contains 84 fitted weighted point pairs. Three exact local triangle patches cover only contacts demonstrated by a rejected full trace: right sleeve against right paw, nape knot against waistcoat, and nape knot against gathered neckline. No point threshold was weakened and no named pair was removed.

## Measured bakery press

The 129-frame, 60 Hz action reaches the shared maximum-forward paw press at frame 55. Left and right paw centroids advance 453.049 mm and 455.419 mm from their release positions. Their press heights differ by 1.126 mm. The lower 10% of paw vertices span only 0.375 mm left and 0.438 mm right vertically at that frame, but this descriptive sample is not a fitted palm plane.

| Side | Authored sleeve vertical reduction | Live sleeve vertical reduction | Maximum live sleeve delta | Paw/cuff live delta |
| --- | ---: | ---: | ---: | ---: |
| Left | 48.367 mm | 48.102 mm | 1.858 mm | 0.000 / 0.000 mm |
| Right | 55.362 mm | 55.383 mm | 1.984 mm | 0.000 / 0.000 mm |

The reduction is the change in each sleeve's world-Y extent between release and maximum-forward press in the Y-up Godot import. It is a geometric proxy for the authored compression above the cuff, not pressure or fabric strain. Without worktop and dough geometry, the test does not claim worktop contact or dough clearance.

The matched visual uses frame 55. Columns are authored then live; rows are front-quarter, rear-quarter, side and sleeve/paw close-up. Every pair shares pose, camera and the source vertex-colour/metallic/roughness approximation. The image was manually reviewed: the expected Hearthbound colours, loaf clasps, gathered sleeves, kerchief/ear clearance, apron, skirt and tail remain readable; no new visible tear or gross intersection appears. Blender 4.3.2 renders actual captured CPU-skinned vertices. This is a geometry review proxy, not a Godot shader or gameplay capture.

![Matched authored and live geometry](weather-831-bear-evidence/matched.jpg)

## Full named-pair audit

The complete controlled matrix is `C(7,2) + 7×23 = 182` unordered named pairs. Each accepted scenario covers all 182 pairs at all 809 paired poses, or 147,238 pair-poses per scenario. The pose set includes every sampled frame of all five imported clips plus crossfade. Gust and reverse include dry (`0`), wet (`2`) and frozen-wet (`6`) phases. Still uses zero air, zero carrier velocity and dry state.

| Scenario | Pair-poses | Unsafe authored baselines | Newly introduced contacts | Guard backoffs | Largest moving-section delta |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gust | 147,238 | 0 | 0 | 54 | 2.086 mm, sash ends |
| Reverse | 147,238 | 0 | 0 | 44 | 2.088 mm, sash ends |
| Still | 147,238 | 0 | 0 | 0 | 0.000240 mm, nape knot |

The audit compares each candidate against the corresponding authored pose. It does not claim that intentional seam contacts disappear. It establishes that no previously separated named triangle pair became intersecting at the sampled poses.

### Rejected diagnostic retained

The first gust trace and the point-only rerun each introduced 15 contact poses: one right-sleeve/right-paw contact, twelve knot/waistcoat contacts and two knot/neckline contacts. Exact offending triangle neighborhoods plus their one-ring neighbours became local runtime guards. Complete gust and reverse captures were then regenerated and the full 182-pair matrix passed without weakening coverage. The failing reports are diagnostics, not accepted evidence.

## Lifecycle and weather state

Godot 4.8 executed 20,658 lifecycle assertions with zero failures. It rejected stale source identity, duplicate begin/end calls, end-without-begin and a one-second hitch; restored every authored local rotation; held the relative frozen pose with 0.0° drift; and resumed with 1.052° maximum relative change after thaw into reversed air. Wet settled response was 1.401° total versus 2.028° dry.

All 47 solvable weighted coincident-probe controls were rejected. An exaggerated sweep rejected 87 of 756 out-of-budget rotations. The local patches evaluated 4,554,538 candidate triangle relationships in the lifecycle run with zero unexpected patch rejection. These controls demonstrate rejection paths; they are not representative animation poses.

## Reproduce the isolated trial

Run from `design/veyr-wardrobe-3d` in a complete checkout at the recorded source head, with scratch output outside the checkout:

```sh
godot --headless --script response/live/weather_stress_831_bear.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 831
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_831_bear.py -- \
  "$SCRATCH/gust/831.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_831_bear.gd -- \
  "$PWD/rigged/831.glb"
OPENBLAS_NUM_THREADS=1 python3 response/live/measure_press_831_action.py -- \
  "$SCRATCH/gust/831.json" "$SCRATCH/action-measurements.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/visual_weather_831_bear.py -- \
  "$SCRATCH/gust/831.json" "$SCRATCH/visual"
```

Repeat capture and audit with `reverse`, `still` and `point-only`. The point-only scenario deliberately disables the local triangle patches while retaining fitted point guards.

## Scope and limitations

- This is an isolated close-rig trial for ID 831, not production-wide acceptance.
- No base, rigged asset, animation, material binding, portrait, global status or client file is changed.
- GLB does not carry a Blender cloth simulation; this trial uses bounded additive bones and a Godot-side guard.
- The 60 Hz samples and named-pair BVH checks do not prove safety between samples, continuous seam attachment, arbitrary gameplay impulses, worktop contact, dough clearance, pressure or strain.
- The software render is not a hardware performance measurement. No frame-time, draw-call, GPU-memory, target-renderer or shipping claim is made.
