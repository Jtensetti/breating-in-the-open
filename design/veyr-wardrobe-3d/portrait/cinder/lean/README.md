# V417 · 17,949 triangles

This review candidate keeps every Cinder leaf and enamel surface intact. It drops 1,754 triangles from 19 index buffers. Vertex streams, including unused vertices, weights, morph targets, material assignments, skeleton and animations stay identical. File size and vertex throughput therefore change very little.

![Cinder on the left and reduced candidate on the right, with matching front, rear and spine views.](comparison.jpg)

Only triangles with all three corners fixed to the same joint and no morph displacement qualify. Visibility is computed against other rigid geometry on that joint alone. The three orthographic sweeps sample 293, 467 and 151 directions on distinct grids. A triangle survives if it wins any depth test. The cut is tied to the exact source hash. Keep the full Cinder file for editing, part swaps and detached hair. Finite samples cannot prove coverage from every possible angle.

In the matched 512 × 512 Blender renders, 15 pixels changed in front, 33 at the rear and none on the spine. The largest normalized RGB RMSE was 0.000066. Godot sampled ten clips and the motion inspector reported no review flags. This result applies to the dressed figure in isolation.

Run from the wardrobe 3D directory with C++17, Python 3, NumPy, SciPy, Blender 4.3.2 and Godot 4.8. Build the [full Cinder candidate](../README.md) first if needed.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
p=portrait/cinder/lean
src=portrait/cinder/candidate/V417.glb
o="$(mktemp -d)"
c++ -std=c++17 -O3 -shared -fPIC "$p/coverage.cpp" -o "$o/coverage.so"
python3 "$p/verify_cut.py" "$PWD" "$src" "$o/coverage.so"
python3 "$p/trim.py" "$PWD" "$src" "$o/candidate/V417.glb"
godot --headless --script "$PWD/portrait/motion/probe.gd" -- "$o/candidate" "$o/godot.json"
python3 portrait/motion/inspect_cast.py "$o/candidate" "$o/check.json"
blender -t 3 -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$p/review_trim.py" -- "$src" "$o/candidate/V417.glb" "$o/proof"
```

The render script labels input images `motion` and reduced images `cinder` for compatibility with the earlier proof script. Compare the original PNGs with ImageMagick `compare -metric AE` and `compare -metric RMSE`.
