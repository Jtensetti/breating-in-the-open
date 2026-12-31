# Weather on the painted Motion 03 cast

[Individual Motion 03](../../../portrait/motion/README.md) embeds the paint textures in the actors. This optional Godot layer keeps the pigments, UVs and vertex colors and varies their appearance under wetness, frost, snow, charring, dirt and corrosion. The owning simulation supplies all six values in the range 0–1. Meshes, collision, physics, status effects and the client stay unchanged.

[prepare.py](prepare.py) pins each GLB to the motion build manifest, checks the material structure and proves that textures with the same cache key contain identical bytes. On 211 actors it follows each painted material's existing family. The remaining two have dedicated rules.

- **V108** keeps its existing tangent normal map, roughness and metallic atlas. Only the red-brown fur with authored weight in the second UV set receives weather here. The preflight checks that all 1,409 weighted vertices are in the fur cell. Other atlas surfaces retain the original shading inputs.
- **V115** keeps the face and brush cutout threshold of 0.45, leaves both gaze assemblies and the goggles alone, and separates the boots and paw coverings, knee shields and textiles by their named sections. These choices approximate the protection and absorbency of mixed materials.

## Use

Run these commands from `design/veyr-wardrobe-3d` with Godot 4.8, Python 3, NumPy and Pillow. Use a fresh scratch directory.

```bash
set -eu
D=$(mktemp -d)
P="$PWD/production/refinement/motion-weather"
M="$PWD/portrait/motion"
python3 "$P/prepare.py" "$D/roster.json"
godot --headless --script "$P/probe.gd" -- "$M/rigged" "$D/roster.json" "$D/base.json"
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 MESA_SHADER_CACHE_DISABLE=true python3 "$P/swatches.py" "$D/roster.json" "$D/swatches.json"
```

The last command needs Mesa, EGL and GLES 3. The roster is generated. Share one library across actors. Load each scene from the exact GLB checked against the roster. Bind it once, update on state changes and detach before reusing a scene or unloading its materials. The shader reserves instance indices 2 and 3. This keeps it separate from the optional partition shaders at indices 0 and 1.

```gdscript
var roster = JSON.parse_string(FileAccess.get_file_as_string(roster_path))
var paint = preload("painted.gd").new(roster)
var binding = paint.bind(actor, code, FileAccess.get_sha256(glb_path))
if not binding.is_empty():
    paint.set_state(binding, Vector4(wet, frost, snow, char_amount), Vector2(dirt, corrosion))
# On release
paint.detach(binding)
```

To use [the reviewed source partitions](../motion-materials/README.md) as well, keep the same shell and build a second roster. Use the generated GLBs where the roster marks an actor as `mixed`. Use the original Motion 03 path for all other actors. [probe.gd](probe.gd) shows how to bind the partition library first and send the same weather to both libraries.

```bash
python3 "$P/../motion-materials/build.py" "$D/split"
python3 "$P/prepare.py" "$D/combined.json" --partitions "$D/split"
godot --headless --script "$P/probe.gd" -- "$M/rigged" "$D/combined.json" "$D/mixed.json" "$D/split"
```

## Verification

The [base run](base.json) and [combined run](mixed.json) each cover 213 actors, 7,331 painted surfaces, 2,130 clips and 10,650 weather samples. The per-actor arrays give the painted count, the count left alone by the paint layer and the clip count. In the combined run the other library also controls 159 partition surfaces. Tests check binding, rebind, rejection of stale GLB hashes and invalid state, shared materials, retention of other overrides, playback clock and head pose during weather changes. Three paired actors test independent instance state. The headless engine exercises the assignments and animation without rendering the actor.

The [software swatches](swatches.json) use the shader's fragment body with GLES declarations, a fixed vertex color and real embedded textures. They compare 25 material and paint combinations in dry, wet, snowy and worn states, then check restoration, cutout coverage, normals and mask isolation. Fixture UVs cover each texture as a square. Target GPU compilation, lighting, actual mesh sampling, overdraw and crowd timings still need rendered tests. Wet fur changes shade and roughness here. Strand clumping and garment movement require separate deformation controls.
