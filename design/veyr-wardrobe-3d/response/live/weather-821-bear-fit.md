# 821 · Well Keeper of Oruun · isolated live-response trial

This checkpoint adds an isolated, collision-aware additive response trial for the already verified `821.glb`. It does not replace the rig, animations, base model, material registry, portrait, production status or game client. All measurements below use the exact close rig SHA-256 `f70f2488b7323f4542d1169ccd0cbad4f271402a219b6919580a96d90e7268ac` from branch head `dd2e19a140734f122178138918f9d2a7090f9e11`.

## Plate reading and authored design

The plate identifies an adult Stormkin Bearfolk well keeper in Tavara. Its functional statement is specific: dense fur makes midday hauling hot, so thin underarm gussets open during the hand-over-hand reach while their brass sleeve fastenings stay anchored. The broad woven brim shades the muzzle, the belt holds the curved cream coat during bending, and blue floral work distinguishes the split coat around the short tail.

The source rig retains the plate's readable hierarchy: wide straw hat and indigo band, round ears, cream fitted coat, four brass front clasps, broad belt, brown breeches, red leather boots, blue-bound underarm vents, rear split, raised cornflowers and short tail. Compared with the atlas, the close source is deliberately more faceted and economical. Fur locks, straw weave, linen creasing, boot wear and embroidery are materially and geometrically simpler; the generated flowers read as raised ornaments rather than the atlas's dense stitched surface. The action's “upward” reach is relative within a chest-level hauling cycle, not an overhead reach. This trial preserves those authored choices rather than silently redesigning the base.

The imported asset has 34 named mesh parts, one 43-joint skin and five clips: `action_821_haul`, `idle-loop`, `run-loop`, `turn` and `walk-loop`. The stress capture also includes a 360-frame crossfade sequence spanning the imported clips.

## Plate-specific response

Eight actual secondary bones are registered in seven bounded chains:

| Root | Secondary bone(s) | Limit | Frequency | Profile |
| --- | --- | ---: | ---: | --- |
| `upper_arm.L` | `vent.L` | 1.25° | 2.6 Hz | linen |
| `upper_arm.R` | `vent.R` | 1.25° | 2.6 Hz | linen |
| `head` | `ear.L` | 0.65° | 2.5 Hz | bear fur |
| `head` | `ear.R` | 0.65° | 2.5 Hz | bear fur |
| `hips` | `tail` | 0.90° | 2.2 Hz | bear fur |
| `hips` | `front` | 0.45° | 1.9 Hz | linen |
| `hips` | `rear`, `train` | 0.55° | 1.8 Hz | linen |

Actual skin weights make 11 named mesh parts respond: both pleated gussets, both ears, the tail, both flaring coat skirts, front lining, both raised cornflower groups and the two skirt clasps. The other 23 named parts remain authored-only. In particular, both gusset studs, both work sleeves, the hat, front coat, belt and four curved brass clasps are not registered as secondary sections.

The guard contains 106 fitted weighted point pairs. Three local triangle patches cover only failures demonstrated by rejected full traces: front lining against the two skirt clasps, left riding breeches and right riding breeches. Point probes were not loosened and no named pair was removed from the final audit.

## Measured haul

The 129-frame, 60 Hz action alternates the paw-height peaks by 63 frames (1.05 s). The left paw peaks at frame 95 and the right at frame 32. Their centroid-height excursions are 93.850 mm and 93.923 mm.

| Side | Authored gusset gain, lowered → raised | Live gusset gain, lowered → raised | Stud-to-sleeve sampled range | Max authored/live stud delta |
| --- | ---: | ---: | ---: | ---: |
| Left | 12.594 mm | 10.536 mm | 1.007–1.937 mm | 0.000 mm |
| Right | 15.181 mm | 12.872 mm | 2.256–3.696 mm | 0.000 mm |

The opening measure is the world-X span of sampled gusset vertices, not airflow or thermal relief. The anchor measure combines exact authored/live preservation of every stud vertex with nearest sampled sleeve-vertex proximity. It is not a continuous seam-pressure test.

The matched visual uses action frame 32, the measured right-paw peak. Columns are authored then live; rows are front-quarter, rear, side and right-underarm close-up. Every pair shares pose, camera and the source albedo/metallic/roughness approximation. Blender 4.3.2 rendered the actual captured CPU-skinned vertices at eight Cycles samples. It is a geometry review proxy, not a Godot shader or gameplay capture.

![Matched authored and live geometry](weather-821-bear-evidence/matched.jpg)

## Full named-pair audit

Each accepted scenario covers all 308 unordered named mesh pairs at all 809 paired poses: 249,172 pair-poses per scenario. The pose set contains every sampled frame of all five imported clips plus the crossfade sequence. The signed gust and signed reverse runs include dry (`0`), wet (`2`) and frozen-wet (`6`) phases. Still uses zero air, zero carrier velocity and dry state.

| Scenario | Pair-poses | Unsafe authored baselines | Newly introduced pair contacts | Guard backoffs | Largest moving-section delta |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gust | 249,172 | 0 | 0 | 67 | 4.904 mm, left coat skirt |
| Reverse | 249,172 | 0 | 0 | 63 | 4.851 mm, left coat skirt |
| Still | 249,172 | 0 | 0 | 0 | 0.000304 mm, left coat skirt |

The final BVH evidence does not claim that the character has no authored contacts. It establishes that no previously separated named triangle pair became intersecting in the sampled candidate poses. Changed triangle-pair counts can include movement within contacts that already existed in the authored pose.

### Rejected diagnostics retained

The first full gust candidate introduced seven contacts: five between front lining and skirt clasps, and two between front lining and left breeches. A later reverse diagnostic introduced five between front lining and right breeches. Both reports remain in evidence with their failing samples. The exact offending triangle neighborhoods were added as local patches, the captures were rerun, and the complete 308-pair audits then passed without changing the coverage or acceptance rule. The rejected reports are diagnostics, not accepted evidence.

## Lifecycle and weather state

Godot 4.8 executed 19,218 lifecycle assertions with zero failures on the imported rig. It rejected stale source identity, duplicate begin/end calls, end-without-begin and a one-second hitch; restored every authored local rotation; held the relative frozen pose with 0.0° measured drift; and resumed with 1.607° maximum relative change after thaw into reversed air. Wet settled response was 2.468° total versus 3.953° dry. All 45 solvable weighted coincident-probe controls were rejected, and 117 of 864 intentionally exaggerated rotations crossed a fitted guard. The controls prove rejection paths; they are not representative animation poses.

The per-pose local patch check accumulated 3,367 authored baseline hits and 2,375,520 candidate triangle checks with zero unexpected patch rejection during the lifecycle run.

## Reproduce the isolated trial

Run from `design/veyr-wardrobe-3d` in a complete checkout at the recorded source head. Use a scratch output directory outside the checkout.

```sh
godot --headless --script response/live/weather_stress_821_bear.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 821
python3 response/live/audit_weather_821_bear.py -- \
  "$SCRATCH/gust/821.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_821_bear.gd -- \
  "$PWD/rigged/821.glb"
OPENBLAS_NUM_THREADS=1 python3 response/live/measure_haul_821_action.py -- \
  "$SCRATCH/gust/821.json" "$SCRATCH/action-measurements.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/visual_weather_821_bear.py -- \
  "$SCRATCH/gust/821.json" "$SCRATCH/visual"
```

Repeat capture and audit with `reverse` and `still`. The committed audit JSON is the merged result of disjoint moving-mesh partitions; `merge_weather_audits_821_bear.py` rejects incomplete, duplicated or mismatched partitions.

## Scope and limitations

- This is an isolated close-rig trial for ID 821, not production-wide acceptance.
- No base, rigged asset, animation, material binding, portrait, global status or client file is changed.
- GLB does not carry a Blender cloth simulation; this trial uses bounded additive bones and a Godot-side guard.
- The 60 Hz samples and named-pair BVH checks do not prove safety between samples, continuous seam attachment, rope contact, pressure, airflow, thermal comfort or arbitrary gameplay impulses.
- The software render is not a hardware performance measurement. No frame-time, draw-call, GPU-memory, target-renderer or shipping claim is made.
