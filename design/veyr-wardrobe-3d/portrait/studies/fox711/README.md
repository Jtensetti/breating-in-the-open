# Foxfolk 711 · coat and expression studies

These alternatives are isolated from the published rigs and the client. The design decision is open. The original source SHA-256 values are pinned in the builders. The studies do not include any third-party image, model or texture.

## Design

The old silhouette contained 201 solid locks at the crown, cheeks and throat, plus 14 on the ears. A finer alpha atlas still left these shapes visible. The studio treatment replaces those locks with one flowing scalp, graded copper and cream, a shorter muzzle coat and fine ear lining. The separate neck wrap is fabric. The gaze, brow, nose and smile are rebuilt, so this comparison includes art direction beyond fur alone.

The two GLBs use the same implicit head surface as the strand study. Both simplify the muzzle and replace the studio eyes with layered amber geometry. The outline at 10 m comes from the head shape and selected short ribbons. The near version adds a denser coat and keeps the original tail groom. The intermediate meshes made by wintercoat.py and close711.py supply equipment, ear panels, texture and skin data. Only the final low and high outputs are delivery candidates.

| Study | Cost | Use |
|---|---:|---|
| Studio | 382,000 scalp and 72,580 ear curves | Single-pose Blender look target |
| Cel | Fixed three-step light and rim | Separate Blender art direction |
| High | 192,610 triangles and 19,605 cards | Single-actor close inspection |
| Low | 17,998 triangles and 530 cards | 10 m gameplay candidate |

The locked views share a 72 mm lens, pose and framing. The cel version has its own palette, normals, light response and backdrop. The 107 mm studio portrait is a separate, tighter camera. The 10 m image is a magnified three-up inspection from a 93 mm lens. All images are offline Blender 5.3.1 renders.

## Rebuild

Start in design/veyr-wardrobe-3d. Use the original 711.glb from the Skeld Watch portrait archive or the output of the [portrait build](../../README.md). Provide its directory in PORTRAITS. Use Blender 5.3.1, Godot 4.8 and the Python environment of the portrait build. The gallery assets and the reference files are never overwritten by these commands.

```bash
set -eu
S="$PWD/portrait/studies/fox711"
D=$(mktemp -d)
bash "$S/build_711.sh" "$PORTRAITS" "$D"
for tier in low high; do
    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/review_711.py" -- "$D/$tier" "$D/$tier/locked" 711
done
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/camera_test.py" -- "$PWD/rigged/711.glb" "$D/low/711.glb" "$D/high/711.glb" "$D/10m.png"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/cel.py" -- "$PORTRAITS/711.glb" "$D/cel.png" 1200 --save
STUDIO=1 TIGHT=1 SIZE=1450 SPP=21 HAIRS=382000 SAVE=1 blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/review_711.py" -- "$PORTRAITS" "$D/studio" 711
blender -b "$D/studio/Veyr-711-Studio.blend" --disable-autoexec --python-exit-code 1 -P "$S/check_blend.py" -- "$D/studio/wide.png"
```

## Verification and limitations

Both GLBs were rebuilt twice and compared byte for byte. The original five clips, 675 channels, 45 joints and inverse binds are preserved. Both passed headless Godot clip playback and 107 overlay checks per asset. Use each experimental portrait.json with its matching GLB and the optional portrait adapter. The ordinary close binding still targets the unmodified original. See the [low](evidence/low/audit.json) and [high](evidence/high/audit.json) records. The low audit's portrait value denotes its intermediate source mesh.

The studio scene is a pose study. Its curves follow the head rigidly and have no dynamic strand solver. The ear lining is fitted at the captured frame. The GLBs use skin weights and the optional bounded card shader, with no facial expression rig. Inspect seams at the collar, brow edge, chin, cheek transition and ear bases during movement. The real-time versions simplify the scarf and whiskers. Test wind, self-contact, transparency, silhouette at transitions, GPU cost and representative crowds before production use. The 10 m target is a geometry budget only.
