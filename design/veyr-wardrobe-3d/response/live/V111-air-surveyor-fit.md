# V111 isolated live response — The Air Surveyor

This package is bound to rigged `V111.glb` SHA-256 `483d73deb0cad7b3a7d4e265bbc348ca31462706d1e954dbf2400cfa2afb7c5d` at source head `ec781b6cf148a1a5f0625707515ba97013403bf9`. It adds bounded wind response to `crest`, `feel.L` and `feel.R` only. All four transparent wing chains, wing roots, back sockets, collar, brow instrument, hair base, jacket, sleeves, pouch and the whole ascent action remain animator-owned.

The response uses signed world wind minus carrier velocity, including a vertical updraft component. It does not write source geometry, materials, LODs, portraits, models or animation. The fitted guard contains 147 topology-derived point pairs. Those pairs explicitly cover the live sections against the altimeter, hair, crown, vented stock, wing sockets and all four wing surfaces. A separate complete named-section BVH audit tests all three moving sections against all 28 named sections.

## Reproducible checks

Run from `design/veyr-wardrobe-3d/response/live`:

```sh
godot --headless --path . --script V111_weather_stress_air_surveyor.gd -- ../../rigged/V111.glb V111-air-surveyor-evidence/V111-gust gust
godot --headless --path . --script V111_weather_stress_air_surveyor.gd -- ../../rigged/V111.glb V111-air-surveyor-evidence/V111-reverse reverse
godot --headless --path . --script V111_weather_stress_air_surveyor.gd -- ../../rigged/V111.glb V111-air-surveyor-evidence/V111-still still
godot --headless --path . --script V111_weather_stress_air_surveyor.gd -- ../../rigged/V111.glb V111-air-surveyor-evidence/V111-unguarded unguarded
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V111_audit_air_surveyor.py -- V111-air-surveyor-evidence/V111-gust.json V111-air-surveyor-evidence/V111-gust-audit.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V111_audit_air_surveyor.py -- V111-air-surveyor-evidence/V111-reverse.json V111-air-surveyor-evidence/V111-reverse-audit.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V111_audit_air_surveyor.py -- V111-air-surveyor-evidence/V111-still.json V111-air-surveyor-evidence/V111-still-audit.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V111_audit_air_surveyor.py -- V111-air-surveyor-evidence/V111-unguarded.json V111-air-surveyor-evidence/V111-unguarded-audit.json
godot --headless --path . --script V111_test_air_surveyor.gd -- ../../rigged/V111.glb V111-air-surveyor-evidence/V111-lifecycle.json
python V111_measure_action.py -- V111-air-surveyor-evidence/V111-gust.json ../../production/poses/V111.json V111-air-surveyor-evidence/V111-action-check.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V111_visual_air_surveyor.py -- V111-air-surveyor-evidence/V111-gust.json V111-air-surveyor-evidence/V111-visual
python V111_make_comparison.py -- V111-air-surveyor-evidence/V111-visual ../../../veyr-wardrobe/images/skeld-watch/V111.png V111-air-surveyor-evidence
```

## Measured result

- Five exact clips plus a 360-frame crossfade produce 809 authored/live pose pairs at 60 Hz. Each scenario audits 78 moving-versus-all named-section pairs, or 63,102 pair-poses.
- Gust, reverse, still and unguarded controls introduce zero collision frames relative to the authored poses. Gust has 3,497 changed triangle-contact pair-poses and reverse 3,404, all within contacts already present in the authored base. Still has zero changed pairs.
- Gust peak vertex offsets are 0.909 mm for the topknot, 2.667 mm for the left feelers and 2.707 mm for the right feelers. Reverse peaks are 0.913, 2.678 and 2.716 mm. Still numerical noise stays below 0.000239 mm.
- The action wing span is exactly unchanged by the live layer: 596.015–1,535.041 mm in both authored and live captures, with the maximum at 60 Hz frame 84. The source 30 Hz report is 596.024–1,535.041 mm.
- The nearest left-feeler/brow-instrument surface gap in the captured action is 5.023 mm authored and 4.851 mm live. Topknot/left-long-wing minimum is 259.376 mm in both states; left-feeler/left-long-wing minimum changes from 269.131 to 270.788 mm. Right-feeler/right-long-wing minimum changes from 316.818 to 316.915 mm.
- Animator-owned wing, socket, collar, instrument, jacket, sleeve and pouch vertices move by exactly 0.0 mm between authored and live pairs.
- The exact action root has a measured vertical range of -2.761 to +2.761 mm around its starting value; this is the baked action, not simulated lift.
- Godot lifecycle: 27,877 assertions, zero failures; dry summed peak 2.1721 degrees, wet 1.9998 degrees, frozen relative drift 0.0 degrees, thaw change 0.8070 degrees. Stale hash, duplicate begin/end, one-second hitch and strict unowned-bone checks pass. Ninety-six of 144 deliberately excessive angular candidates are rejected by the fitted guard and retained in the lifecycle report.

## Visual review and source defects

The exact concept plus neutral front/rear GLB proxy is in `V111-air-surveyor-evidence/V111-concept-comparison.jpg`; the same-pose authored/live action sheet is `V111-air-surveyor-evidence/V111-authored-live-montage.jpg`.

This response-only package does **not** visually approve or repair the source model. The source GLB is markedly shorter, broader and more stylized than the tall, narrow concept figure. Its jacket, collar, face, moustache, brow instrument, cloth wear and piping are substantially simplified. The offline Blender proxy renders the wing membranes opaque white rather than the concept's amber translucency and visible vein network, so it cannot validate Godot alpha ordering. The model correctly retains the orange cropped jacket, dark anatomical-left sleeve and pouch, four-wing silhouette, vented collar, topknot and feelers, but those anchors do not erase the large proportion and surface-quality gap.

The live offset is intentionally subtle and is most legible in the close feeler view. The wing-root view confirms that the sockets and collar are visually unchanged by the additive layer. The full-wing action remains animator-authored because every wing root/mid/tip is keyed in all five clips and the plate action already opens the span by about 939 mm.

## Limits

These are discrete CPU-skinned Godot poses and offline Blender BVH/render checks. They are not continuous collision detection, cloth or membrane physics, aerodynamic force, Godot GPU transparency validation, hardware performance, client integration or global live-response acceptance. Existing authored contacts are not repaired. The unguarded control happens to remain non-introducing at this bounded amplitude; the guard's rejection behavior is demonstrated by the 144 forced angular negatives, not by inventing an unsafe production wind.
