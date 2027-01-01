# V106 tail-and-crest live-response fit

## Scope and pinned inputs

This package is isolated to V106, **The Thermal Camera**, on `design/veyr-kit-1.5.1` at source head `724c9772723189a466bb1cdb9726a0e726bea6d2`. It does not modify the GLB, model source, concept, production pose, existing chain patch, material library, game client, production status, registry, or another atlas ID.

Pinned source hashes:

- rigged GLB: `cc26a23eaff10f9eb0844c7f64937ca78ebc4167e4d2ecd94a5c796c8f267db6`
- model source: `df58835abcd9ac7cc2ab8b41e72d562c6c26f2c5cf15af20e886ce210c92c4df`
- concept plate: `1ca6a9cb3cde0591457da070c8b889ef9da6082de025c0d90f771f1e0ee7bf6d`
- production pose JSON: `fbdaaa6262181102754a8d36ad31a984614fced878b18024969d9bf2d8a0cd84`
- production pose PNG: `cdccf046a0196eae1d4418d0727530181c0fd9c8f09acb9365722bcc74bec1b9`
- existing hash-bound chain patch: `02eade3c7c1c9bec14366791bd4504e649fd31bddb62921301b511c5ab941e72`

The existing `response/live/chain-patches/V106.json` baseline is validated and consumed unchanged. The importer carries its exact two fitted `fan4.L`/`fan2.L` triangle pairs into the local guard document. In the accepted fit those wing bones are animator-owned, so the baseline serves as fitted provenance and an exact negative control, not as evidence of live wing ownership. The original path is neither overwritten nor duplicated by this package.

## Ownership decision

The actual skeleton exposes ten one-bone wing primaries, three one-bone tail feathers and one swept-crest bone. A broad 14-chain fit was tested rather than assumed. Even at a 0.1-degree limit, the 809-pose full BVH audit found 29 introduced section-contact states under gust and seven under reverse flow, all between neighboring wing primaries. Those rejected traces are retained. The final fit therefore owns only:

- `tail-1`
- `tail0`
- `tail1`
- `crest`

Each is registered as an independent one-bone chain against its actual parent (`hips` for the tail, `head` for the crest), with the shared `feather` material-response profile, a one-degree additive limit and 2.45 Hz presentation frequency. All ten wing primaries, wing coverts, shoulders, hands, head, neck, camera, bill, collar, locomotion and authored thermal-scan action remain animator-owned.

The local guard contains 46 fitted skin-weighted point probes across 16 nearby named-section pairs, plus the two exact existing triangle pairs. Point thresholds are 98% of the minimum distance measured over all 809 authored samples. All 150 moving-section pairs still receive authoritative sampled Blender BVH coverage; absent point probes are not treated as clearance proof.

## Capture and Blender BVH audit

Each scenario contains 809 paired authored/live poses at 60 Hz:

| Take | Frames |
|---|---:|
| `action_V106_thermal_scan` | 129 |
| `idle-loop` | 145 |
| `run-loop` | 41 |
| `turn` | 73 |
| `walk-loop` | 61 |
| crossfade sequence | 360 |

The Blender audit compares all four live-moving named sections against each other and all 36 other named sections in the 40-section model: 150 section pairs, or 121,350 pair-poses per scenario.

| Scenario | Final introduced contacts | Unsafe authored bases | Pre-acceptance guard backoffs | Peak displacement |
|---|---:|---:|---:|---:|
| guarded gust | 0 | 0 | 86 | 6.98 mm |
| guarded reverse | 0 | 0 | 83 | 7.05 mm |
| guarded still | 0 | 0 | 0 | 0.00025 mm numerical ceiling |
| unguarded accepted-amplitude control | 0 | 0 | 0 | 7.04 mm |
| rejected unguarded 12-degree amplitude | 0 | 0 | 0 | 84.45 mm |

The guarded backoff counts are candidate rejections by the topology-derived local guard before final pose acceptance. They are not unresolved contacts: the separately reconstructed final captured geometry has zero introduced BVH contact states in all guarded scenarios. The 12-degree trace remains rejected because it exceeds the fitted production limit and produces an 84.45 mm excursion, even though its sampled four-section BVH happens to remain clear.

The rejected broad 14-chain 0.1-degree traces cover 455 section pairs and 368,095 pair-poses each. Their 29 gust and seven reverse introduced contact states are genuine failed outcomes, not accepted evidence. This is why the wing primaries are animator-owned in the final package.

## Plate-specific thermal scan

The 129-frame action was independently measured from the captured imported geometry and skeleton:

- head scan rotation relative to neck: 24.08 degrees
- camera optical axis to the Beak rim forward/normal proxy: 19.6866–19.6867 degrees; range 0.00008 degrees across the take
- camera axis to camera-side Brow and gaze topology: 2.874 mm maximum line distance
- Thermal camera to Bill minimum vertex gap: 12.88 mm
- Thermal camera to Beak rim minimum vertex gap: 26.56 mm
- Thermal camera to Plum storm collar minimum vertex gap: 38.76 mm
- Thermal camera to Brow and gaze minimum vertex gap: 1.98 mm
- authored/live camera-axis drift: 0.0 degrees
- authored/live camera, bill, beak rim, collar and brow vertex displacement: 0.0 mm

The optical axis is the positive local Y axis of the dedicated imported `camera` bone. The pinned source builds the barrel on `BORE`; the camera bone is aligned to that barrel and is excluded from live ownership. The upper-bill comparison is the least-variance principal axis of the imported brass Beak rim. This is a geometric alignment proxy, not physical lens calibration or a gameplay field-of-view claim.

## Godot 4.8 lifecycle and negative controls

The actual GLB test covers stale-hash refusal, begin/end ordering, duplicate begin/end refusal, exact pose restoration, reset, dry/wet response, freeze, reversed-flow thaw, one-second hitch rejection, strict unowned-bone equality, both imported exact triangle guards and a fitted point-pair collapse.

- assertions: 22,108
- failures: 0
- dry sum: 2.6173 degrees across four live-owned bones
- wet sum: 2.5787 degrees, lower than dry
- maximum frozen relative drift: 0.0396 degrees
- thaw relative change: 1.2169 degrees
- exact forced triangle rejection: 2/2
- collapsed fitted point rejection: true
- stale source hash: rejected
- one-second hitch: rejected and restored

The exact triangle and collapsed-point controls are intentionally impossible poses used only to prove rejection and restoration.

## Manual review and evidence boundary

The matched front, quarter, rear and camera/crest close-up montage was reviewed against both the concept plate and production pose sheet. The brass left-eye camera, hooked bill, swept crest, plum collar, cropped vest, cargo trousers, long wings and tail fan remain identifiable. No new tail/trouser, tail/wing, crest/camera, crest/bill or crest/collar clipping is visible. Camera and bill are pixel-matched between authored and live columns.

These results prove discrete CPU-skinned Godot pose capture, sampled Blender triangle BVH comparison, local Godot lifecycle behavior and a manually reviewed Blender proxy montage for this one GLB hash. They do not prove continuous collision, aerodynamic force, Blender cloth simulation, Godot GPU rendering, hardware performance, crowd behavior, global registry admission, game-client integration, or quality completion for another atlas ID.
