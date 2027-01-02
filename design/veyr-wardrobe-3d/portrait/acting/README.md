# Veyr · Character acting 02

Open the [Snowdrift Driver](examples/V115.glb) and play **idle-loop**. Watch the eyes find a point before the head follows. The driver rests one shoulder, bends one arm and lets the opposite wrist hang. A viewer showing the bind pose hides this work.

![Previous idle on the left, the new shoulder and arm line in the middle and the driver's gaze on the right](preview.jpg)

## Four checks before reviewing the cast

| Model | What to watch |
| --- | --- |
| [V115](examples/V115.glb) | Compare the hands and shoulders through a full turn of the head. |
| [212](examples/212.glb) | The blink stays within the eye ridges. |
| [422](examples/422.glb) | The gaze moves independently of the ivory mask. |
| [V108](examples/V108.glb) | Curved upper and lower lids close over the eyes on a shared body mesh. |

In the extracted review archive, open `index.html`. Choose **Face animation → New this pass** for the 57 additions. Each entry has a silent film with synchronised face and body, front and rear stills and the GLB. The films use the exported animation in studio lighting. The [Living study](../living/README.md) provides the previous performance.

## Direction

Edit the entry for the plate in [roles.json](roles.json). Check the cue against the plate and its action. Choose a support side, turn and gaze, then direct each hand independently. Keep the action name and ID aligned with the source rig. [Pose](pose.py) translates that direction into shifts of weight, counter-rotation, reach and timing. Review sleeve clearance in profile before increasing the left or right ease. Recheck the feet after changes.

The 213 cues use 15 stance families. 101 favour the left side and 112 the right. 145 include sleeve clearance adjustments. The audit checks distinct direction tuples without names or random seeds, checks motion fingerprints and compares actual joint rotations with the close sources. The other four clips keep their source joint motion and reset the facial weights on entry.

The 57 faces preserved in the previous study now have blink and gaze tracks.

- [26 masked characters](masks.py) use fitted eye inlays. The mask stays rigid. Keep V204's forehead ornament separate.
- [30 faces](eyes.py) use selected eye regions to avoid moving adjacent details. [V409 and V424](relief.py) have a 4.6 mm depth correction. V424 also has a separately fitted brow.
- [V108](harbour.py) uses 576 new lid triangles and retains the original atlas.

## Rebuild and review

Use the full design checkout and an empty external folder. The source rig digests must match [the manifest](build.json). The evidence run used Python 3.12.16 with assertions enabled, NumPy 2.3.5, Pillow 13.0.0, SciPy 1.17.0 and Godot 4.8. For the gallery use Mesa EGL and GLES 3 on Linux, FFmpeg with libx264 and ffprobe.

```sh
set -e
cd design/veyr-wardrobe-3d
export OPENBLAS_NUM_THREADS=1
target="$(mktemp -d)"
echo "$target"
python3 portrait/acting/ensemble.py build "$target"
python3 portrait/acting/ensemble.py check "$target"
PYTHONPATH="$PWD/portrait/hero" python3 portrait/living/feet.py rigged "$target/rigged" --report "$target/feet.json"
PYTHONPATH="$PWD/portrait/hero" python3 portrait/living/cloth.py --root . --report "$target/cloth.json"
godot --headless --script "$PWD/portrait/living/check_godot.gd" -- "$target/rigged" "$target/godot.json"
godot --headless --script "$PWD/portrait/acting/check_attention.gd" -- "$target/rigged" "$target/attention.json"
python3 portrait/acting/screen.py "$target" views
python3 portrait/acting/screen.py "$target" clips
python3 portrait/acting/gallery.py "$target"
python3 portrait/acting/audit_cast.py "$target" --media
```

For a quick check, append the same IDs to the first two Python commands in a fresh folder, for example `V108 V115 212 422`. The final audit requires the full cast. The optional [comparison film](film.py) takes the new output directory, the previous Living output directory and a destination MP4. Supply `--fontdir` with `inter/Inter_400Regular.ttf`, `inter/Inter_700Bold.ttf` and `playfair-display/PlayfairDisplay_400Regular.ttf` under that directory. It verifies both takes by digest.

## Optional Godot attention layer

[attention.gd](attention.gd) runs on the skeleton of a single actor during the four non-idle actions. It leaves the baked idle in control of the face. Copy the script and roles.json to a test project's runtime directory. Parse roles.json once and give each spawn its own index. The actor must contain one animation player and one skeleton.

```gdscript
var layer = preload("res://runtime/attention.gd").new()
if layer.attach(actor, code, roles[code], spawn_index):
    layer.look_at_side(-0.7) # Character's right. Use release_gaze() for automatic gaze.
else:
    layer.free()
```

For manual playback advance the player, then the skeleton, by the same delta. When removing a live modifier, call `layer.detach()` and `layer.free()`. See the [two-instance test](check_attention.gd).

## Acceptance boundary

[Evidence](evidence.json) covers 213 close builds with 12,276–18,000 triangles, 1,065 clips, 26,625 sampled poses and 1,704 transitions out of blink or gaze. The largest sampled foot difference from the source was 0.00649 mm. The runtime test ran two copies of each character in batches. All 213 pairs showed distinct blink timing in motion. All 10,256 gallery frames decoded.

176 characters have dry garment motion in the idle, 36 have response probes only and V108 has no textile binding. The close builds remain separate from the source rigs and [production register](../../production/quality-status.json). Review hand contact, prop fit, wind, wet cloth and collisions in the world. Check the distance transitions against the new hashes and profile a crowd on target hardware before promotion. This pass leaves the game client unchanged.
