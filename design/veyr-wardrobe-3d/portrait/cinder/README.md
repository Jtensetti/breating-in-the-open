# V417 · Cinderweald

A close-range candidate for the Winter Guest. The [plate](../../../veyr-wardrobe/plates/V417.md) pairs living leaves with the enamel copies she orders each season. The [Motion 03 source](../motion/rigged/V417.glb) used six triangles per live leaf and diamond-shaped pendants. The new lofts give 14 live leaves irregular edges and folded midribs. Each of the 33 enamel leaves has a smooth outline, a gold back, a wire rim and a convex face. A pair of shared 256 × 256 textures separates the colour, metal and roughness of both treatments.

![Motion 03 on the left. Cinder on the right. Crown above, hem below.](comparison.jpg)

The same Blender lights, rest pose and camera apply to both columns. OpenCV fitted ellipses to six isolated orange contours at the top and twelve at the hem of the plate’s first view. Their median minor-to-major axis ratios were 0.523 and 0.505. On one isolated crown leaf in the matched render this changed from 0.859 to 0.548. The central enamel changed from 0.529 to 0.509. These describe two projected silhouettes. They cannot establish overall likeness.

The breeze still comes from the original animation. Over 129 phases the individual leaf joints rotate up to 24.6–28.8° relative to their initial local orientation. The eleven hem joints peak at 1.7–2.8°. The embroidered trunk, bone hierarchy, sockets, morph targets and all ten clips retain their source data. The checks cover closed enamel edges, crown pivot and tip positions, weight assignments and unchanged accessors. Godot 4.8 sampled all ten clips, three loop seams and six switches. The motion inspector raised no review flags. No live wind, collision clearance or in-game performance is certified here.

This detail pass adds 1,862 triangles to reach 19,703, with 57 primitive surfaces unchanged. For the complete dressed figure, the [17,949-triangle candidate](lean/README.md) keeps the leaf surfaces and drops occluded faces. Keep the full mesh for part swaps. The normal distance exports and production register stay unchanged.

## Reproduce

From the wardrobe 3D directory, with Python 3.12, NumPy, SciPy, Pillow, OpenCV, Blender 4.3.2 and Godot 4.8. The builder checks the Motion 03 input hash and writes to a separate directory.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
p=portrait/cinder
o="$(mktemp -d)"
python3 "$p/cinder.py" "$PWD" "$o/candidate"
godot --headless --script "$PWD/portrait/motion/probe.gd" -- "$o/candidate" "$o/godot.json"
python3 portrait/motion/inspect_cast.py "$o/candidate" "$o/check.json"
blender -t 3 -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$p/proof.py" -- "$PWD/portrait/motion/rigged/V417.glb" "$o/candidate/V417.glb" "$o/proof"
python3 "$p/inspect_cinder.py" "$PWD" "$o/candidate/V417.glb" "$o/proof" > "$o/metrics.json"
```

The optional comparison sheet uses ImageMagick with the four PNG renders. Numerical inspection reads the original PNGs.

```sh
cd "$o/proof"
montage motion-crown.png cinder-crown.png motion-hem.png cinder-hem.png -tile 2x2 -geometry +3+3 -background '#10161c' -quality 93 comparison.jpg
```
