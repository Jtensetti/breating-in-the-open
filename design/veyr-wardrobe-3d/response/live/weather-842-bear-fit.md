# 842 · Lyrhaven Lock Keeper · isolated live-response trial

This checkpoint preserves the accepted close rig and adds a bounded Godot 4.8
secondary-motion layer for plate 842. It is an isolated review trial, not a
production-wide live-collision approval and not a client integration.

## Plate and source decision

The Merefolk concept shows a white Bearfolk lock keeper in a navy crossover
jacket, short ochre right-shoulder mantle, broad woven sash, loose pale
trousers and dark boots. The left side is deliberately open for a long lever
pull. The imported GLB keeps that asymmetric silhouette in 32 named meshes and
five clips, including `action_842_lever`.

The GLB contains no lever mesh. The action measurement therefore treats the
left hand as a trajectory proxy. It does not claim hand/lever contact, grip,
load transfer or lever clearance.

## Owned response

Six secondary controls are registered without changing the source rig:

- `panel.L` and `panel.R` for the jacket skirts and their open gussets;
- `sash` and `fringe` for the two woven belt ends;
- `mantle`, anchored to `upper_arm.R`, for the short right mantle;
- `tail` for the pale rear brush.

This moves eight actual mesh sections. Paws, arms, cuffs, trousers, boots,
torso, toggles, head and face remain wholly authored. Dry, wet and frozen
response use the shared material profiles; frost holds the prior relative bend
and thaw permits reversal.

## Sampled collision evidence

All 809 poses per scenario cover every frame of the five imported clips plus a
360-frame crossfade sequence at 60 Hz. The Blender BVH audit compares 220
complete named pairs involving every moved section: **177,980 pair-poses per
scenario**.

Accepted `gust`, `reverse` and `still` traces each have:

- zero unsafe authored baselines;
- zero newly intersecting named pairs;
- movement on every controlled mesh in active air;
- exact authored/live comparison at identical poses.

The first reverse-air candidate introduced six intersections between one
triangle on `Long sash fall` and a small cluster on `Short sash fall`, at three
idle frames and three crossfade frames. That rejected trace is retained. An
exact local triangle guard covers the observed triangle and its one-ring
neighbours (4 × 12 triangles). The accepted reverse trace backs off four
candidate steps and introduces zero contacts. Gust and still require no
backoff. Point-only gust also introduces zero contacts; the retained rejected
reverse proves why the additional local patch is needed for reversed flow.

Authored contacts already present between joined garment pieces are not counted
as defects. The audit records them and rejects only new candidate contacts.
This is discrete 60 Hz evidence, not continuous collision detection or soft
cloth simulation.

## Lever action measurement

`action_842_lever` has 129 samples. The left hand reaches its overhead point at
frame 63 and its lowest point at frame 0. Its sampled excursion is
165.240 × 1097.803 × 487.983 mm, with a 487.983 mm vertical drop.

Using `Left rolled sleeve` as the visible elbow envelope:

- live sleeve-to-long-sash range: 217.830–418.223 mm;
- live sleeve-to-short-sash range: 215.629–409.954 mm;
- live sleeve-to-right-mantle range: 73.972–106.271 mm.

Thus the exported action preserves more than 215 mm sampled clearance from the
left elbow envelope to both belt ends. The full triangle audit independently
covers these meshes. Nearest vertices do not establish continuous seam tension.

## Lifecycle and negative controls

The Godot lifecycle test executes 21,138 checks with zero failures. It rejects
all 19 weighted vertex-collapse controls. Eighty of 648 deliberately extreme
angular cases hit a fitted guard. Wet response settles below dry response;
frost relative drift remains 0.069 degrees and thaw changes the response by
0.206 degrees. The exact local patch runs 806,400 candidate checks without a
false rejection in the lifecycle pose.

## Visual review and concept deviation

`matched.jpg` presents authored/live front-quarter, rear-quarter, side and
belt/elbow close views at the same mid-action pose. The white Bearfolk anatomy,
navy crossover, ochre asymmetric mantle, striped sash, side gussets, tail slit
and boots remain readable. The live offsets are deliberately sub-millimetre and
do not distort the silhouette. The render was manually checked for gross gaps,
detached sections and clipping.

The concept has richer woven texture, floral embroidery, fur grooming and worn
leather than the low-poly close rig. The missing lever prevents full validation
of the action's central prop interaction. No geometry, material registry,
portrait, source script, GLB or game-client file is changed here.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout at the recorded source
head, with scratch output outside the checkout:

```sh
godot --headless --script response/live/weather_stress_842_bear.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 842
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_842_bear.py -- \
  "$SCRATCH/gust/842.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_842_bear.gd -- \
  "$PWD/rigged/842.glb"
python3 response/live/measure_lever_842_action.py -- \
  "$SCRATCH/gust/842.json" "$SCRATCH/action-measurements.json"
```

Repeat capture and audit with `reverse`, `still` and `point-only`. Visual review
uses `visual_weather_842_bear.py`. `source-proof.json` pins every read-only input.
