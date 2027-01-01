# 843 · waterside cub live-response trial

This isolated trial keeps the accepted `843.glb` byte-for-byte unchanged and
adds a guarded secondary layer around the age-appropriate Merefolk Bearfolk
outfit. It is not a replacement rig, a client integration or production-wide
live-collision acceptance.

## Plate decision

The plate asks the cub to squat, skim a stone and stand while preserving the
rear tail opening and keeping both broad sleeves clear of the paws. The
existing action is `action_843_skim`. The controller owns only exported
secondary joints already present in the accepted rig:

- `tail`, `ear.L` and `ear.R` for the short brush and cup ears;
- `panel.L`, `panel.R`, `vent.L` and `vent.R` for the two jacket skirts and
  pale side inserts;
- `mantle` for the short right leaf mantle;
- `tie` and `fringe` for the two sash ends.

The jacket body, sleeves, paws, cuffs, trousers, boots, knot, toggles, collar
and child anatomy remain authored. No adult proportion, body edit, garment
opening change or source-model change is introduced.

## Actual sampled result

Godot 4.8 imported the exact registered close rig with SHA-256
`04471867216d20547b91bd53f4d455bd90f209495b63fe2173f3d4aff48ba91d`.
Each scenario contains 809 paired authored/live poses: all five exported clips
and a six-stage crossfade trace at 60 Hz.

The complete controlled matrix is 285 named mesh pairs: every one of ten
moving sections against the other nine moving sections and all 24
authored-only sections. That is 230,565 pair-poses per scenario. Blender 4.3.2
found zero newly intersecting pairs and zero unsafe baselines in gust,
reverse-air, still and point-only traces. Guard backoffs were 2, 3 and 0 in
the three accepted scenarios. The point-only trace also introduced no contact,
so this ID requires no local triangle patches; the explicit empty patch set is
retained rather than inventing a repair.

The action-specific geometry measurement records:

- 129 sampled action frames and 221.507 mm of head-centroid vertical travel,
  with the deepest squat at frame 50;
- a minimum live Water-tail to Rear-opening vertex gap of 10.371 mm at frame
  100, changing by at most 0.019 mm from the authored action;
- minimum live tail gaps of 22.776 mm to the left jacket skirt and 24.491 mm
  to the right skirt;
- minimum sleeve-to-paw vertex gaps of 43.930 mm on both sides, unchanged by
  the secondary layer because sleeves and paws remain authored.

The 19,218-check Godot lifecycle test has zero failures. It rejects a stale
digest, duplicate lifecycle calls and all 45 weighted vertex-collapse
controls. The exaggerated angular sweep contains 1,080 cases and the fitted
guards reject 202. Wet response settles below dry response; frozen relative
drift stays below 0.069 degrees and thaw permits 0.676 degrees of reversed
movement.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout. Capture directories
are scratch output and are not shipped.

```bash
godot --headless --path "$PWD" --script response/live/weather_stress_843_bear.gd -- "$PWD/rigged" /tmp/843-gust gust 843
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P response/live/audit_weather_843_bear.py -- /tmp/843-gust/843.json /tmp/843-gust-audit.json
python3 response/live/measure_skim_843_action.py -- /tmp/843-gust/843.json /tmp/843-action.json
godot --headless --path "$PWD" --script response/live/test_weather_fit_843_bear.gd -- "$PWD/rigged/843.glb"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P response/live/visual_weather_843_bear.py -- /tmp/843-gust/843.json /tmp/843-visual
```

Repeat capture and audit with `reverse`, `still` and `point-only`.

## Evidence boundary

- The GLB contains no stone or water geometry. Stone release, water contact,
  splash and hand-to-stone clearance are not tested.
- `Rear opening` and sleeve section names are exported, but there are no
  semantic cuff-rim or notch-rim vertex tags. The reported distances are
  nearest-vertex proxies.
- The complete matrix is discrete 60 Hz sampling, not continuous collision.
- The offline Blender image is a pose-matched inspection proxy, not a Godot
  GPU capture or hardware-performance result.
- Baseline contacts already authored into seams are retained; the guard and
  audit concern newly introduced sampled contacts.
- No material binding, portrait, distance mesh, close GLB, global quality
  count or game-client file changes in this trial.

The matched proxy was manually inspected against the 843 plate. The small
Bearfolk silhouette, teal crossover jacket, ochre leaf mantle and sash,
rolled trousers, short sleeves, tail notch and boots remain readable. The
authored/live pair has no missing section or gross clipping at the selected
minimum tail-to-opening pose.
