# 833 · market-pocket live-response trial

This isolated trial keeps the accepted `833.glb` byte-for-byte unchanged and adds a guarded secondary layer around the child Bearfolk market outfit. It is not a replacement rig, a client integration or production-wide live-collision acceptance.

## Plate decision

The plate asks each paw to reach the opposite square pocket without stretching the stitched border. The existing action is `action_833_pockets`. The controller owns only the exported secondary chains already present in the accepted rig:

- `tail` for the cream brush;
- `ear.L` and `ear.R` for the cup ears;
- `panel.L`, `panel.R`, `vent.L` and `vent.R` for both coin pockets and the front/rear apron panels;
- `tie` and `fringe` for the two sash ends.

The paws, sleeves, linen cuffs, apple jacket, shirt, trousers, side knot and child anatomy remain authored. No adult proportion, body edit, new garment, pocket enlargement or source-model change is introduced.

## Actual sampled result

Godot 4.8 imported the exact registered close rig with SHA-256 `e8dac18dd680d8d2e3e4923c8d1ad902433112517d405779909c9591ee315114`. Each scenario contains 809 paired authored/live poses: all five exported clips and a six-stage crossfade trace at 60 Hz.

The complete controlled matrix is 243 named mesh pairs: every one of nine moving sections against the other eight moving sections and all 23 authored-only sections. That is 196,587 pair-poses per scenario. Blender 4.3.2 found zero newly intersecting pairs and zero unsafe baselines in the accepted gust, reverse-air and still traces. Guard backoffs were 19, 22 and 0 respectively. The largest accepted vertex response was 1.481 mm on the market apron.

The first point-only trace deliberately omitted the local triangle guards and reproduced two new pocket/trouser contacts. A first reverse-air candidate still introduced one right-pocket/right-trouser contact. Those rejected traces are retained. The final fit adds only the observed local triangles and one-ring neighbours: three patches covering left pocket/left trousers and two separately observed right pocket/right trousers cases. The final gust and reverse traces show the patch rejecting candidate steps before intersection.

The action measurement uses the upper connected boundary band of each actual pocket mesh as a mouth proxy:

- left and right openings stay about 163.96 mm and 163.99 mm wide;
- the opposite-paw knuckle proxy spans 115.03–118.04 mm, leaving at least 45.96 mm of geometric width allowance;
- stitched boundary edge lengths change by at most 0.000134 mm under the guarded layer;
- left-to-right and right-to-left closest approaches occur 44 frames, or 0.733 s, apart;
- sampled live paw-to-opposite-rim minima are 8.371 mm and 9.294 mm at frames 69 and 113.

The 19,218-check Godot lifecycle test has zero failures. It rejects a stale digest, duplicate lifecycle calls, a one-second hitch, 108 deliberately extreme angular cases and all 70 weighted vertex-collapse controls. Wet response settles below dry response; frozen drift is 0.0396 degrees and thaw permits 0.6761 degrees of reversed movement.

## Reproduce

Run from `design/veyr-wardrobe-3d` in a complete checkout. Capture directories are scratch output and are not shipped.

```bash
godot --headless --path "$PWD" --script response/live/weather_stress_833_bear.gd -- "$PWD/rigged" /tmp/833-gust gust 833
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P response/live/audit_weather_833_bear.py -- /tmp/833-gust/833.json /tmp/833-gust-audit.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P response/live/measure_pockets_833_action.py -- /tmp/833-gust/833.json /tmp/833-action.json
godot --headless --path "$PWD" --script response/live/test_weather_fit_833_bear.gd -- "$PWD/rigged/833.glb"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P response/live/visual_weather_833_bear.py -- /tmp/833-gust/833.json /tmp/833-visual
```

Repeat capture and audit with `reverse` and `still`. The accepted evidence files in this directory are the results of those exact scenario classes.

## Evidence boundary

- The accepted matrix is discrete 60 Hz sampling, not continuous collision detection.
- The mouth is a mesh-boundary proxy because the export has no semantic stitch/rim tags. Positive principal-span allowance does not prove a soft paw can enter the full pocket volume.
- The offline Blender image is a pose-matched inspection proxy, not a Godot GPU capture or hardware performance result.
- Baseline contacts already authored into a seam are retained; the guard rejects only newly introduced sampled contacts.
- No material binding, portrait, distance mesh, close GLB, global quality count or game-client file changes in this trial.

The matched proxy was manually inspected against the 833 plate. The child silhouette, apple jacket, paired pockets, striped apron, sash, trousers and tail remain readable, with no missing section or gross clipping at the selected cross-pocket pose.
