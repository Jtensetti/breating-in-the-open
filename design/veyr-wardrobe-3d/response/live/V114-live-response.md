# V114 isolated live response — The Lookout

This package is bound to rigged `V114.glb` SHA-256 `dbeb271880e96c82a26ee61a39ea4b2ac713aca944eb7e2c3ae4120e4d02d80d` at source head `a349a8bae863f961dd6313e99aa0a9bb261db8bf`. It gives the swept crest a bounded additive response. The battery, collar, sight, both wings, all tail fans, coat panels and corners, belt pieces, pouches, legs and locomotion remain animator-owned. All of those response candidates were rejected because they are rigid anchors or keyed in all five clips.

The response reads signed world wind minus carrier velocity, with the stress capture including vertical updrafts, reversals and zero-air controls. It reads dry, wet, frozen and thaw states but does not change them. The 32 fitted weighted-point probes provide broad-phase separation. Two exact crest/shield-collar triangle pairs, discovered by the rejected-candidate audits, provide a narrow-phase segment/triangle test. Existing authored contacts are recorded rather than hidden; only a newly introduced candidate contact is rejected. An independent Blender BVH audit remains authoritative for the sampled full named-section test.

## Reproducible checks

Run from `design/veyr-wardrobe-3d/response/live`:

```sh
godot --headless --path . --script V114_weather_stress.gd -- ../../rigged/V114.glb V114-evidence/V114-gust gust
godot --headless --path . --script V114_weather_stress.gd -- ../../rigged/V114.glb V114-evidence/V114-reverse reverse
godot --headless --path . --script V114_weather_stress.gd -- ../../rigged/V114.glb V114-evidence/V114-still still
godot --headless --path . --script V114_weather_stress.gd -- ../../rigged/V114.glb V114-evidence/V114-unguarded unguarded
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_audit_weather.py -- V114-evidence/V114-gust.json V114-evidence/V114_audit_gust.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_audit_weather.py -- V114-evidence/V114-reverse.json V114-evidence/V114_audit_reverse.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_audit_weather.py -- V114-evidence/V114-still.json V114-evidence/V114_audit_still.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_audit_weather.py -- V114-evidence/V114-unguarded.json V114-evidence/V114_audit_unguarded.json
godot --headless --path . --script V114_test_lifecycle.gd -- ../../rigged/V114.glb V114-evidence/V114_lifecycle.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_measure_action.py -- V114-evidence/V114-gust.json ../../production/poses/V114.json V114-evidence/V114_action.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V114_visual.py -- V114-evidence/V114-gust.json V114-evidence/V114-visual
python3 V114_make_montage.py ../../../veyr-wardrobe/images/skeld-watch/V114.png V114-evidence/V114-visual V114-evidence
python3 V114_verify.py
python3 V114_build_manifest.py
```

## Measured result

- Five exact clips plus a 360-frame crossfade produce 809 authored/live pose pairs at 60 Hz. Each scenario checks the moving `Swept crest` section against all 43 other named sections: 43 pairs and 34,787 pair-poses.
- Guarded gust, reverse and still runs introduce zero collision pose-pairs and report zero unsafe authored baselines. Gust rejects eight candidates and peaks at 0.376463 mm. Reverse rejects eight and peaks at 0.377161 mm. Still has no backoffs, no changed contacts and only 0.000477 mm numerical displacement.
- The deliberately unguarded control introduces two crest/shield-collar overlap pose-pairs during crossfade frames 140 and 180. This is retained as a negative control and is not an installable production configuration.
- The plate action `action_V114_lower_wings` has 129 samples at 60 Hz. The battery, vent, both coat corners, longest left/right flight feathers and all three tail fans have exactly 0.0 mm authored/live vertex delta. Eleven plate-specific coat/wing/tail/battery pairs preserve their authored intersection counts; the smallest sampled point clearance is 11.528221 mm at battery vent/tail.
- Godot lifecycle executes 26,911 checks with zero failures. Dry and wet summed crest peaks are 0.068528° and 0.055953°. Frozen relative drift is 0.0° and thaw change is 0.039565°. It rejects 29 of 36 forced angular candidates, stale hashes, duplicate begin/end calls and a one-second hitch.
- `validate_rig.py` passes 52 joints, 16,630 vertices and five measured clips. The isolated Godot 4.8 smoke import finds 52 bones, 44 meshes and the expected five clips.

## Visual review and source deviations

`V114-evidence/V114-concept-comparison.jpg` places the exact four-view plate beside exact captured-GLB proxy renders. `V114-evidence/V114-authored-live-montage.jpg` uses identical cameras for six authored/live pairs. This response package does not visually approve or modify the source model.

The source model preserves the brass monocular sight, raised purple-lined collar, central back battery, high split, blue tail fan, cobalt flight feathers and angular long-coat silhouette. It does not match the concept's finish. The concept's near-black, layered and worn coat is simplified into cleaner taupe panels with bright piping and enlarged pouches. Its finer corvid head, long narrow beak and dark scaled legs are broader, rounder and lighter in the model. The feather colour breakup is blockier and more grey/cyan than the concept's deep cobalt gradient, and the head, throat, crest and tail feather groups are visibly low-poly at close range. The collar is wider and brighter, while the battery is larger and more flush-mounted. The action comparison is not image-registered to the plate's neutral stance: it intentionally uses the plate's authored lower-wing action.

The live crest offset is intentionally sub-millimetre and nearly invisible at sheet scale. Close views confirm that the battery, collar, sight, coat, wings and tail remain visually unchanged. No source-model defect is concealed by the response layer.

## Limits

This is a hash-bound, isolated sampled trial using Godot CPU-skinned poses and offline Blender BVH/proxy renders. It is not continuous collision detection, aerodynamic force, cloth or feather simulation, Godot GPU rendering, hardware performance, client integration, material approval or global response acceptance. Existing authored contacts are not repaired. No other character or shared registry is covered.
