# 841 · Envoy of the Bellfounders · isolated live-response trial

This checkpoint exercises the accepted close rig for plate 841 without changing
the GLB, source model, shared material registry, portraits, distance assets or
game client.  It follows the plate-specific requirement: the left paw reaches
across the chest while the presentation bell and clapper retain clearance from
the throat and coat.

## Design and ownership

The source rig exposes editable joints for `train`, `sash`, `mantle`, `bell`,
`clapper`, both ears and the tail.  Only those eight joints receive bounded
additive rotation.  The bell and clapper form one rigid two-joint pendulum.  The
shared metal material profile correctly has zero flexibility, so this trial
uses the response driver's bounded default coefficients for joint rotation; it
does **not** bend the metal mesh or rewrite its material.  Wool, silk and bear
fur use their recorded shared response profiles.

Nine named surfaces are affected by those joints: mantle, magnolia relief,
coat, hem, bell, clapper, ears, tail and sash falls.  The remaining 24 named
surfaces are required to remain byte-identical between each paired authored and
live CPU-skinned pose.

## Sampled collision evidence

Godot 4.8 captured all five exported clips and a six-stage crossfade at 60 Hz.
That yields 809 paired authored/live poses.  Blender 4.3.2 rebuilt the actual
skinned triangles and tested every combination among the nine moving surfaces,
plus every moving-to-static named pair: 252 complete named pairs, or 203,868
pair-poses per scenario.

| Trace | Introduced intersecting pair-poses | Unsafe authored baselines | Guard backoffs |
| --- | ---: | ---: | ---: |
| Gust | 0 | 0 | 5 |
| Reverse | 0 | 0 | 7 |
| Still | 0 | 0 | 0 |
| Point-only diagnostic | 0 | 0 | 0 |

The first reverse candidate produced one new coat/tail intersection at
`run-loop` frame 20.  That rejected report is retained.  A local exact-triangle
guard covers four coat triangles and ten tail triangles, including the observed
faces and their one-ring neighbours.  The complete reverse trace was then
captured and audited again; it contains no newly intersecting pair-pose.  Gust
and still were also recaptured after the patch.  Existing authored contacts,
including the fitted clapper/bell and bell/ring assembly, remain baseline
contacts and are not misreported as new separation.

The fitted point guard contains 58 weighted vertex pairs.  The Godot lifecycle
test performed 20,178 checks with zero failures.  It rejected all 21 deliberate
weighted-point collapses.  The broader angular stress produced 62 guard
rejections from 864 deliberately exaggerated cases.  Freeze held its relative
pose at 0.0 degrees measured drift; thaw changed it by 0.398 degrees.  Wet
response settled below dry response (0.268 versus 0.770 summed degrees).

## Plate-specific action measurement

`action_841_address` contains 129 samples at 60 Hz.  The left hand crosses
453.55 mm in model X; the right hand moves only 22.01 mm in X.  The left hand is
closest to the centre line at frame 71.

Across the action, the accepted live trace records these discrete minimum
nearest-vertex gaps:

- bell to head/ruff: 156.17 mm;
- bell to front/chest: 28.83 mm;
- bell to left collar: 125.76 mm;
- clapper to head/ruff: 177.26 mm;
- reaching paw to bell: 44.68 mm.

The maximum live displacement from the authored pose is 0.226 mm on the bell
and 0.378 mm on the clapper.  These values demonstrate a restrained secondary
response rather than a second authored gesture.  The full triangle audit, not
nearest-vertex distance, is the collision authority.

The pose-matched review sheet compares authored and live geometry from the same
action frame in front, rear, side and bell close-up views.  It was manually
checked for silhouette jumps, throat contact, coat cuts and displaced fittings.

## Reproduce the isolated trial

Run from `design/veyr-wardrobe-3d` in a complete checkout at the recorded source
head, with scratch output outside the checkout:

```sh
godot --headless --script response/live/weather_stress_841_bear.gd -- \
  "$PWD/rigged" "$SCRATCH/gust" gust 841
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/audit_weather_841_bear.py -- \
  "$SCRATCH/gust/841.json" "$SCRATCH/gust-audit.json"
godot --headless --script response/live/test_weather_fit_841_bear.gd -- \
  "$PWD/rigged/841.glb"
OPENBLAS_NUM_THREADS=1 python3 response/live/measure_address_841_action.py -- \
  "$SCRATCH/gust/841.json" "$SCRATCH/action-measurements.json"
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P response/live/visual_weather_841_bear.py -- \
  "$SCRATCH/gust/841.json" "$SCRATCH/visual"
```

Repeat capture and audit with `reverse`, `still` and `point-only`.  Point-only
retains the fitted vertex guard but disables exact triangle patches.

## Limits

- This is an isolated close-rig trial, not production-wide live-collision approval.
- Sampling at 60 Hz does not establish clearance between samples.
- Nearest-vertex measurements are descriptive and do not measure pressure,
  cloth strain, force or acoustic response.
- Authored assembly intersections are retained; the trial only forbids new
  intersections introduced by the additive response.
- No renderer, GPU, crowd, hardware-performance or game-client claim is made.
