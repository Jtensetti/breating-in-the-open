# Working with the figure studies

[Original eight](README.md) · [Production register](production/index.md) · [Catalogue](catalog.json) · [Atlas](../veyr-wardrobe/README.md)

## Opening the files

- **One figure.** Download any file from [blend](blend/) and open it directly in Blender. The Outliner groups the pieces under the plate ID. Select the parent empty to move the whole figure. The origin lies on the ground. The studio collection stays hidden in the viewport and supplies the lights, floor and camera for F12.
- **The group.** Keep [Veyr.blend](Veyr.blend) beside the [blend](blend/) directory. This scene links the eight collections by relative path. Save changes in the individual files, then reload the scene to see the result. Moving the display instances leaves the source poses unchanged.
- **Engine inspection.** Each [GLB](glb/) contains a single dressed figure with materials. No studio objects, scripts, reference pictures or external textures are needed. Blender uses metres with Z up and the face towards negative Y. The export uses Y up and faces positive Z. Check the facing convention before connecting a controller.
- **Reproduction.** The individual Blender files and GLBs are ready to use. The scripts below are optional. Running the builds overwrites matching outputs. Use a separate working copy if you have edited a model.

## Rebuild

The original build used Blender 4.3.2 with its glTF exporter, Python 3 and Godot 4.8. Run these commands in this directory. They rebuild the original eight. For all other IDs, follow the [batch procedure](production/README.md).

```sh
for plate in V108 V110 V207 V214 V303 V304 142 V405
do
  blender -b --factory-startup --python-exit-code 1 -P src/build.py -- "$plate" final || exit 1
done
python3 src/catalogue.py V108 V110 V207 V214 V303 V304 142 V405
blender -b --factory-startup --python-exit-code 1 -P src/gallery.py -- final
```

[build.py](src/build.py) also accepts `proof` for two quick angles, `study` for four, `asset` for both model formats without a sheet and `sheet` for a sheet alone. It writes temporary measurements and proof renders to `../work/`. The catalogue combines the measurements with links to the original plates. The scripts rebuild from the model definitions and will not reproduce manual edits made after a build.

For a **single self-contained file** with all eight editable figures, generate the display directly from the definitions. It is saved to `../work/Veyr-Collection.blend`.

```sh
blender -b --factory-startup --python-exit-code 1 -P src/gallery.py -- standalone save-only
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_gallery.py -- standalone
```

## Verification

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/verify.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_gallery.py
godot --headless --script "$PWD/check.gd" -- "$PWD"
```

The Blender check reopens every individual file. It checks editable sections, dependencies, triangle counts, the ground plane, height and camera framing. The gallery check resolves all eight collections and compares their geometry counts. Godot loads each GLB with `GLTFDocument`, instantiates it and checks section names, materials, surface assignments, triangle counts, height, ground contact and absence of animation.

The original test run covered **8 figures, 165 mesh sections and 965,056 triangles**. Section and material counts are per asset. The mesh section count does not predict draw calls. The Godot check runs headless and does not measure frame rate, transparency sorting or cloth behaviour.

Geometry and material work was authored with AI assistance in Blender for this project. The scripts use the [form library](src/form.py) for surfaces and sweeps. [court.py](src/court.py) supplies portrait, hand and ornament modelling for the two Merefolk studies. Source and image credits are in [CREDITS.md](../../CREDITS.md).
