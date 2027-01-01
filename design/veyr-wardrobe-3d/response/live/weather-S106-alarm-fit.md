# S106 · Alarm over Haldren live-response trial

This isolated trial adds bounded, collision-aware feather response to the
existing verified S106 rig. It does not change the GLB, authored animations,
source model, materials, portrait, distance cuts, production register or game
client. The trial is pinned to branch head
`ac26b724b61ffb29261350ba96c1fb2b86c93ede` and source GLB SHA-256
`01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3`.

## Ownership

The live layer owns only the existing `crest` bone under `head`. Inspection of
the actual imported weights confirms that `Crown feathers` is the only named
mesh section affected by this bone. The wing fans, coverts, three tail-fan
bones and both rigid case bones remain fully animator-owned.

This split is deliberate. The plate's braking stroke already animates all ten
wing-fan bones, `tail0`, `tail1`, `tail-1`, `case.L` and `case.R`. Adding a
second procedural owner would distort the authored braking silhouette or make
the rescue cases cease to read as a level rigid pair.

## Guards and lifecycle

Fifteen topology-derived, skin-weighted point guards were fitted from all 809
authored poses. They cover crest-weighted vertices against the bill, brow and
gaze, flared collar, nape feathers, and throat/head section. Every fitted
moving point has at least 0.1 crest weight. No local triangle patch was needed.

Godot 4.8 imported the exact GLB and completed 24,499 assertions with zero
failures. The test rejected a stale source hash, restored every authored local
pose, kept 17 wing/tail/case bones unchanged, rejected a one-second hitch,
rejected 42 of 108 deliberately exaggerated crest rotations, and rejected all
11 fitted-point coincidence controls. Dry response settled to 1.559 degrees;
wet feather response attenuated to 1.364 degrees. Frost held with 0.0 degrees
relative drift and thaw changed the held response by 2.918 degrees.

## Full sampled audit

Godot captured 809 paired authored/live poses at 60 Hz: all five exported clips
plus a 360-frame crossfade sequence. Blender compared the moving Crown feathers
with every one of the other 42 named sections, or 33,978 pair-poses per
scenario.

| Scenario | Introduced triangle contacts | Unsafe authored bases | Guard backoffs | Crest peak |
|---|---:|---:|---:|---:|
| Gust | 0 | 0 | 0 | 9.774 mm |
| Reverse gust | 0 | 0 | 0 | 9.773 mm |
| Still air | 0 | 0 | 0 | 0.000478 mm numerical residual |

The zero backoff count means the bounded response stayed within all fitted
guards in these accepted traces. It does not weaken the guards or replace the
full named-pair BVH audit.

## Plate motion check

The 129-frame `action_S106_braking_stroke` expands the authored left-to-right
wing span from 1,358.543 mm to 2,186.016 mm, an 827.473 mm excursion. Both
rescue cases remain level to within 0.146 mm at their worst sampled frame. The
minimum nearest-vertex gap from either case to the combined three-section tail
fan is 177.068 mm.

All wing, covert, case and tail-fan meshes match authored geometry exactly in
the live capture: their maximum authored-to-live displacement is 0.0 mm. The
crest alone reaches 9.774 mm in the gust trace.

The three named cyan light sections retain enabled imported emission with RGB
approximately `(0.172, 0.931, 1.0)`. Rear and top views in the matched montage
show where those sections sit during maximum wing spread. This is geometry and
material evidence, not a Godot GPU brightness, bloom or exposure measurement.

## Evidence boundary

- Audits are discrete 60 Hz CPU-skinned Blender BVH checks, not continuous
  collision.
- Wing span, case-level difference and nearest-vertex gaps are transparent
  geometric proxies, not aerodynamic lift, force, balance or volumetric
  clearance.
- The montage approximates imported colour, metallic, roughness and emission
  in Blender; it is not a Godot GPU capture.
- No renderer, crowd, hardware-performance, global-system or client claim is
  made.

Reproduction tools and the exact action, lifecycle, audit, pose and source
evidence are stored beside this document in `response/live`.
