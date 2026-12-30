# Rain leather · offline matched render

[Before/after close views](material-review.jpg) · [render source](../../../src/review_material_512.py) · [source-reviewed palette records](official-material-review.json) · [512 close review and live evidence](README.md).

The same old approved GLB, authored idle frame 18, same camera/light and 39 bound surfaces are rendered with the old linen assignments and the corrected leather families. Blender 5.3.1 Cycles CPU approximates the runtime map/dye/roughness/normal treatment using the actual shared microstructure PNGs. The cape reads as uneven oiled hide instead of finely woven cloth; the contrasting unbleached linen shirt, red breeches and brass buckles retain their ordinary bindings. Fine illustrated leather stitching, weathering and organic body detail remain simplified. No geometry, palette, UVs or rig bytes were changed for this material correction. This is a matching offline proxy, not a Godot GPU image or performance claim. The actual Godot registry separately verifies that the approved hashes bind and the shared shaders receive the corrected profile.

Run from the 3D wardrobe root with Blender 5.3.1, the exact approved 512 GLB, the prior and revised materials directories, and a fresh output directory:

`blender -b -P src/review_material_512.py -- "$PWD/rigged/512.glb" /path/to/old/materials "$PWD/materials" /path/to/review`
