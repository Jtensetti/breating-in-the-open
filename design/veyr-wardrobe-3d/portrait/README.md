# Wardrobe portraits · design build

The 213 standalone GLBs are generated products. Rebuild them below or verify the four faction archives against [the delivery index](evidence/bundles.json). Their individual SHA-256 values, source fingerprints, triangle costs and section decisions are in [portrait.json](evidence/portrait.json). The original rigged files, LODs, client and release gates are unchanged. This branch stores the reproducible tools and evidence rather than a second 1.18 GB copy of the wardrobe.

## Where to use them

The proposed 0–3 m band is for inspecting one character at a time. Use the regular close rigs for gameplay until a real device test establishes a transition budget. The maximum here is **262,918 triangles on 941**, which needs a separate cost review. The collection totals 15,794,990 triangles compared with 3,511,166 in the close source. Portrait costs include alpha-tested, double-sided geometry. Do not preload every portrait or assume an automatic switch. Measure face, silhouette and cloth alignment at the transition before enabling a swap.

- **Source detail.** 33 figures recover 703 upper-body sections using the original fitting and rig scripts. This includes the tracker on 711, whose eye assemblies are narrower, whose ear tips are darker and whose red coat retains stitched channels and toggles. The builder checks source material order, layout, rest-space extents and skeleton identity. Further rigid recovery uses 28 sections on 20 figures, requiring one unchanged joint, a matching master and compatible translation. One figure uses both paths. Across the two paths 52 distinct figures recover or regenerate source geometry. Other figures receive the shared refinement pass.
- **Surface.** The 36-view visibility bake adds local cavity colour without baked scene light. Curved subdivision preserves initial vertices and limits displacement to 1.8 mm. It rejects split-edge, boundary and winding conflicts. Newly interpolated vertices retain up to four influences. Original and morph data are checked independently. Profiles supply embedded normal textures, roughness and metallic coefficients. The existing V108 PBR atlas stays embedded.
- **Hair, fur and feathers.** 440,781 tapered, bent, alpha-tested cards on 153 figures follow the joint weights of their sampled surface roots. Each actor uses one extra skinned mesh and one fibre material where applicable. These are grouped fibres, not individually simulated strands. V108 uses the authored fur channel. The other 60 figures receive no cards. Inspect grooming direction, dark patches, alpha aliasing, eye clearance and clothing contact individually. Fine clumping on 711 still differs from the original drawing.
- **Motion.** All five original animation clips on every rig are retained. The [binary audit](evidence/audit.json) compares all 154,275 channels and their sampler data, 10,285 joints and inverse binds, morph data, tailored source hashes, index bounds, weight normalization and triangle orientation. Godot 4.8 [loaded and played](evidence/godot-final.log) all 1,065 clips. These checks do not prove animated clearance. The [elf hair fits](../response/live/elf-hair-fit.md) apply specifically to the six tested close rigs.

## Optional Godot overlay

The GLBs display independently. Use the shared library for time-varying state. Create the controller on a clean actor, after verifying the file bytes and looking up the matching entry in portrait.json. Use one library per world. Do not bind a close-only adapter or the close skin merger to a portrait.

```gdscript
const Materials = preload("../materials/library.gd")
const Portrait = preload("portrait_actor.gd")
var materials = Materials.new()
var overlay = Portrait.new()
# actor is the scene created from glb_path. Keep it alive until unbind.
if overlay.bind(actor, record, FileAccess.get_sha256(glb_path), materials):
    overlay.set_kemi_flags(flags, snow, char_amount, dirt, corrosion)
    overlay.fibres.step(delta, air_world, actor_velocity)
# Call overlay.fibres.reset_motion() on teleports or seeks.
# Call overlay.unbind() before unloading or reusing the actor.
```

[Weather and wind](FIBRES.md) are visual responses to the host simulation. They do not change heat, health, friction, mass or network logic. The overlay shares 8,079 standard assignments across this set, preserving 144 specialty and morph surfaces. [Headless tests](evidence/weather-final.log) cover digest rejection, state changes, dry and wet flow, frost and thaw, card limits, stale binding and restoration. [Software probes](evidence/egl-report.json) exercise three shader bodies using GLES on Mesa, with synthetic swatches, 324 profile cases and 374 mask comparisons. They use dedicated GLSL declarations. Target renderer compilation, streaming, overdraw, actual shader appearance and rendered frame times remain open.

## Rebuild on Linux

Run from the 3D wardrobe directory in a complete checkout. Tested with Blender 5.3.1, Godot 4.8, a C++17 compiler, Python, NumPy 2.3.5 and Pillow 13.0.0. Use a fresh scratch directory outside the checkout. The four foxes use transient Blender edits before animation export. The woodland script adjusts copies of the source modules in scratch and reads the original model studies. The numerical controls for three additional patterns are described in [EXTRA.md](EXTRA.md).

```bash
set -eu
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
render_portrait_pattern() { blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P "portrait/hero/$1.py" -- "$PWD" "${@:2}"; }
render_portrait_pattern tailor "$D"
render_portrait_pattern tailor_extra "$D" 723 733 811 821 841 V207
render_portrait_pattern tailor_extra "$D/raw" 713 743 831
render_portrait_pattern tailor_extra "$D/controls" --control 713 743 831
python3 portrait/hero/rebind_extra.py "$PWD/rigged" "$D"
render_portrait_pattern tailor_woodland "$D/woodland" 111 112 121 122 131 132 141 142 511 512 513 521 522 523 532 533 542 911 921 941
cp "$D/woodland/rigged/"*.glb "$D/rigged/"
g++ -std=c++17 -O3 -fPIC -shared portrait/hero/occlusion.cpp -o "$D/occlusion.so"
python3 portrait/hero/build.py --root . --tailored "$D/rigged" --lib "$D/occlusion.so" --out "$D/output" --jobs 4
python3 portrait/hero/audit.py --root . --out "$D/output" --masters glb --tailored "$D/rigged" --report "$D/audit.json"
godot --headless --script "$PWD/rig_smoke.gd" -- "$D/output"
godot --headless --script "$PWD/portrait/test_portrait_fibres.gd" -- "$D/output" "$PWD/materials"
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 MESA_SHADER_CACHE_DISABLE=true python3 portrait/hero/test_egl.py . "$D/output/711.glb"
python3 portrait/hero/bundle.py "$D/output" "$D/audit.json" "$D/bundles"
blender -b --python-exit-code 1 -P portrait/hero/review.py -- "$D/output" "$D/review" 711 111 611 V108
blender -b --python-exit-code 1 -P portrait/hero/group.py -- "$D/output" "$D/Skeld.png"
```

The optional GLES probe requires Mesa, libEGL.so.1 and libGLESv2.so.2. The group set uses frozen evaluated poses and a temporary cableway scene. The snapshots are offline reviews. Repeat the review with the game camera and representative motion. Archive ZIP timestamps, exporter versions and platform arithmetic may change file digests. Audit the bytes actually delivered.

## Inspection catalogue

The offline catalogue matches the GLB IDs to the original wardrobe plates. It records which portraits have rebuilt sections, restored parts and fibre cards. The concept notes and motion briefs describe intent. Compare them to the rendered assets before accepting a design.

Run in the same shell after building the portraits above. The renderer uses Mesa EGL and GLES 3. The last command requires Node.js.

```bash
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=4 python3 portrait/hero/inspect_poses.py "$D/output" "$D/views"
python3 portrait/hero/gallery.py "$D/output/portrait.json" ../veyr-wardrobe/catalog.json "$D/views" "$D/Veyr-213.html"
node portrait/hero/check_gallery.js "$D/Veyr-213.html" "$D/views"
```

The renderer checks each source digest and triangle count and evaluates the skinned mesh one third of the way through idle. It uses two orthographic angles, four colour samples per pixel and simplified studio lighting. Each character is framed independently. These views cannot establish relative height, gameplay lighting, normal-map quality, collision clearance or performance. The [view log](evidence/views.json) records the foreground fraction for each of the 426 frames. The script rejects blank views and visible content touching an edge. The Node test compares the embedded bytes against both views for each ID and exercises the controls using a DOM fixture. Check layout in a browser separately.

## Next review

Check each ID against its individual plate, including close and profile views, equipment and motion brief. The input audit reports 17,191 close triangles and 1,286 tailored input triangles with vertex normals facing away from their geometric winding. Treat these as shading warnings requiring inspection. A further 22 very small nonzero triangles occur on 713. The four patterns 531, 541, 543 and 931 use standard refinement after dense re-export exceeded the bind tolerance. Keep the two-tone mask experiment on the ordinary close rigs until the masks are independently authored for the new topology and cavity colours.
