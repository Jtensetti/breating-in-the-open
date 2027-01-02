# V115 · The Snowdrift Driver

A standalone, rigged study based on the [Skeld Watch turnaround](../../../../veyr-wardrobe/images/skeld-watch/V115.png). The stills show the existing close rig on the left and the painted study in front and profile views. Both use the same camera scale, light and idle phase.

![Existing close rig and two views of the painted study](preview.jpg)

## Design decisions

The bridge, cheek and lower jaw form one continuous surface. A separate nose, eye panels, lids, lips and whiskers define the expression. Short strokes run up the bridge, turn across the cheek and fall down the throat. Bent, tapering patches share the surface normals. They give the outer contour a broken edge without adding a solid tube for each tuft. The long tail has a continuous core and 314 cutout tufts sampled from 16 shared variations. Its seven existing joints still drive the brush.

The four embedded colour maps are drawn procedurally. The head and tail use alpha masking at 0.45. No image of the face is projected onto a flat plane. The lens reflection is painted. The fitting pass seats the right thigh pocket, corrects the binding of two jacket studs previously following a wrist and blends the knee rivets to the shields.

The reusable pieces are the stroke and cutout generators, the colour ramps and the silhouette patch method. Crown shape, muzzle length, ears, growth directions and transitions under the garments must follow each species and outfit. Do not copy the V115 landmarks or indices across different rigs.

## Reproduce

Run from the root of design/veyr-wardrobe-3d. Use Python 3.12 with NumPy and Pillow. The evidence build used NumPy 2.3.5 and Pillow 13.0.0. The input hash is pinned. Keep generated files outside the production rig folder.

```sh
export PYTHONPATH="$PWD/portrait/hero"
study="$PWD/portrait/studies/v115"
out="$(mktemp -d)"
python3 "$study/snowdrift.py" rigged/V115.glb "$out/V115.glb"
python3 "$study/motion.py" verify "$out/V115.glb" rigged/V115.glb
godot --headless --script "$PWD/rig_smoke.gd" -- "$out"
python3 "$study/viewer.py" "$out/V115.glb" "$out/V115.html"
node "$study/check_viewer.js" "$out/V115.html"
```

Open V115.html in a WebGL 2 browser. Drag to orbit, pinch or scroll to zoom, and press 1, 2 or 3 for the head, body or tail. The file embeds one evaluated idle pose and all four maps. The GLB contains the actual skeleton and five animation clips.

The following commands use the EGL and GLES 3 setup from portrait/hero on Linux. Video also requires FFmpeg with libx264.

```sh
python3 "$study/sheets.py" portrait rigged/V115.glb "$out/V115.glb" "$out/portrait.png" 2
python3 "$study/sheets.py" turn rigged/V115.glb "$out/V115.glb" "$out/turn.png" 2
python3 "$study/motion.py" video "$out/V115.glb" "$out/orbit.mp4"
```

## Verification and release limits

[Measured results](verified.json) cover 25 poses per clip, normalized weights, finite positions and normals, nonzero triangle area, preserved scene nodes, identical inverse bind matrices and unchanged animation samples. Godot 4.8 headless generated 26 meshes, one 45-bone skeleton and one animation player. All five clips moved the skeleton. The WebGL controls were checked with a simulated DOM and the shaders rendered through Mesa GLES 3. Physical mobile browser layout has not been tested.

The study uses 17,924 triangles under the 18,000 close limit. The source used 15,668. There are 35 primitives. The viewer uses its own studio shader. The GLB carries standard glTF materials and final colour depends on scene lighting. This is separate from the live roster, production material registry and client.

The inherited garment rig still compresses and stretches around the knees, hips and sleeves. The area extrema in the measurements show why these require another fitting pass. Review the collar against the seat and the rear hem under the bandolier before release. The mesh checks do not certify collision, physical wind, cloth, wetness, crowd frame time, distance transitions or gameplay lighting. Validate those in a playable build before promoting this design.
