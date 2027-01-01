# Veyr • Winter Guest and Orrek

Open [V417](assets/V417/V417.gltf) or [Orrek](assets/Orrek/Orrek.gltf) with the adjacent binary buffers and textures in place. These are high-detail review models. Each lives in its own directory so the existing wardrobe, encounter and client references stay intact.

![Earlier, TRELLIS.2 with UniRig, and rebuilt models in the same studio](proof/Stages.jpg)

The same Blender studio frames each row by the height of the visible mesh. The first column uses the previous [Cinder](../veyr-wardrobe-3d/portrait/cinder/candidate/V417.glb) and [animated foundry](../veyr-kit/fauna/animated/Orrek.glb) assets. The middle column shows the [GPU studies](lab/README.md) with their predicted skins at rest. The last column shows the new geometry and authored rigs.

| Candidate | Triangles | Joints | Clips | Embedded maps in GLB |
| --- | ---: | ---: | ---: | ---: |
| Winter Guest | 399,028 | 66 | 10 | 3 |
| Orrek | 144,186 | 24 | 3 | 5 |

## Winter Guest from the Cinderweald

![Front and back from the V417 concept next to the Blender imports](proof/V417.jpg)

The [wardrobe drawing](../veyr-wardrobe/plates/V417.md) gives four angles. We used only the front for image conditioning. The generated back replaced the raised hair with a braid and omitted the tree. The recut uses the illustrated reverse view to build the gold trunk, branching roots and upswept hair. The projected depth of the TRELLIS study guided the turned edges over the right shoulder and hip.

The Cinder hierarchy and motion timing drive new surfaces. Each of the fourteen leaves pivots at a new stalk. The 48 enamel drops take their weights from the hem. During the breeze, the live leaves reach approximately 25–29 degrees of local excursion and the hem joints about 2–3 degrees. The wind here is a recorded clip.

A [GarmentCode pattern](pattern/skirt.json) estimates the twenty underlying panels from the new skirt. Its side lengths match at all twenty joins. The ungathered top is about 71 cm, the fitted waist 62.56 cm and the folded hem approximately 4.15 m. The outer mantle and seam allowances are outside that draft. It has no cloth solver.

## Orrek the Ever-Burning

![Original foundry painting and actual posed Orrek geometry, with full, face and back views](proof/Orrek.jpg)

The view above uses a crop from [L2](../../docs/plates/L2.webp) and the Draw clip at 1.004 seconds. [L1](../../docs/plates/L1.webp), [L3](../../docs/plates/L3.webp) and [L4](../../docs/plates/L4.webp) inform the jaw, shoulder mass, tether angle and extracted collar. The concept does not show the legs and feet. Their proportions come from a supplemental interpretation.

The rebuild stands 5.9992 m tall and keeps Idle, Draw and Pour. Resolve LockL, LockR, GripL and GripR by name because bind positions and joint order changed. The new atlas includes stone colour, emissive fissures and normal relief. Each six-link chain moves as one assembly. Free links, room anchors and a release event still require encounter integration.

## Rebuild and verify

Run from this directory. The checked build used Python 3.12 with NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Godot 4.8 and Blender 4.3.2. The motion source and skin helper are included elsewhere on this branch. Choose an unused build directory.

```sh
here="$PWD"
sh rebuild.sh /tmp/veyr-review
python3 qa/compare.py /tmp/veyr-review
python3 src/external.py /tmp/veyr-review/assets /tmp/veyr-review/*.glb
cd /tmp/veyr-review
blender -b --factory-startup --python-exit-code 1 -P "$here/src/pack.py" -- V417.glb .
SIZE=1122 SPP=48 SAVE_BLEND=1 blender -b --factory-startup --python-exit-code 1 -P "$here/src/orrek_camera.py" -- match
```

[Godot](qa/check.gd) samples 33 times per clip. The [single-file](qa/godot.json) and [external-buffer](qa/external.json) versions have identical measured behaviour across 24,156 sampled bone transforms. See the [attachment test](qa/v417.json), [foundry audit](qa/orrek.json) and [mesh counts](qa/geometry.json). Contact under extreme poses, cloth collisions, live physics, distance meshes and the performance of crowds remain unverified.

To render a four-second studio comparison with FFmpeg, continue from the same directory.

```sh
for model in V417 Orrek
do
  blender -b --factory-startup --python-exit-code 1 -P "$here/motion.py" -- "$model.glb"
done
sh "$here/encode.sh"
```
