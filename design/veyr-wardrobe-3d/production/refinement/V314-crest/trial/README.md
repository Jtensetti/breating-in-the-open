# V314 · The Chimney Sweep on His Way Home

Optional close model study. The upper row shows the approved rig. The lower row shows this study in identical cameras and poses. From left to right the views show profile, three-quarter, front (idle frame 18), and the lining hitch (action frame 20). The profile faces right as in the final view on the Hearthbound V314 plate. The coat, collar and wing materials are unchanged.

![V314 close comparison](comparison.jpg)

The crest has a steeper sweep at the crown, with 55 individually lifted feathers and soot-dark tips. The narrower hooked bill takes a charcoal gradient. The paired brow feathers now follow the head more closely. The eyes have a warmer lower iris, a darker upper iris, an angled rim, enlarged pupils and raised catchlights.

| Bind mesh span | Source | Study |
| --- | ---: | ---: |
| Crest depth | 393.24 mm | 350.48 mm |
| Crest height | 211.06 mm | 235.25 mm |
| Brow width | 269.55 mm | 204.18 mm |
| Bill width | 70.13 mm | 60.31 mm |
| Bill depth | 265.26 mm | 253.85 mm |

Only the three named sections changed. The builder checks binary and JSON equality outside their positions, normals, vertex colours and position bounds. Both versions use 17,506 triangles, 54 joints and five clips. Validation and the Godot smoke test passed.

Blender evaluated 227 frames per version over all five clips. All three sections meet the head in every sample, with no triangle intersections against the collar or either wing covert section. The contact test samples integer frames and selected pairs. It cannot certify subframes, feather self-contact or exact visual correspondence to the painted plate.

## Reproduce

Run from this directory. Set ROOT to the absolute path of the wardrobe project containing rigged, src and rig_smoke.gd. Use a fresh output directory with Python 3 and NumPy, Blender 5.3, Godot 4.8 and ImageMagick.

```bash
OUT="$(mktemp -d)"
python refit_v314.py "$ROOT" "$OUT"
python "$ROOT/src/validate_rig.py" "$OUT/V314.glb" --json "$OUT/validation.json"
godot --headless --script "$ROOT/rig_smoke.gd" -- "$OUT" > "$OUT/godot.log"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P check_v314.py -- "$ROOT" "$OUT"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P check_eye_v314.py -- "$ROOT" "$OUT"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P review_v314.py -- "$ROOT" "$ROOT/rigged/V314.glb" "$OUT/before"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P review_v314.py -- "$ROOT" "$OUT/V314.glb" "$OUT/after"
montage "$OUT"/{before,after}/{profile,quarter,front,action}.jpg -tile 4x2 -geometry 540x444+2+2 -background '#2f3237' -quality 93 "$OUT/comparison.jpg"
```
