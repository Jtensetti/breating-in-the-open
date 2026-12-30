# Rimewake men · variation motion review

[Static references and cut decisions](bear-variations.md) · [Rig builder](../src/finish_bear_variations.py) · [Export review](../src/review_bear_variations.py)

The exports use the adult Bearfolk skeleton, upper arm and forearm twist bones, a short brush joint and the existing planted-foot solver. Close clothing follows the body. Rigid hardware uses one joint per continuous piece. Bindings and adjustments to the underlayers are made while the static source is loaded, without saving over that source.

The sheets show idle, walk, run, turn and the work action. The last three figures are front, profile and rear views at frame 32 of the work action. Locomotion is in place. The controller supplies travel. Garments and ornaments use baked keys, so a runtime cloth or spring solver must not drive these same joints during playback.

## Plate checks

### V116 · The Gatekeeper at the Pass

[Poses](poses/V116.png) · [Measurements](poses/V116.json) · [Animated GLB](../rigged/V116.glb)

The right knee drops while the heel lifts and the left boot braces ahead. Each thigh has three separately hinged rows. The rear sections of the lower two rows open over the calf as the knee bends. The front sections on the braced leg swivel outward to clear the breastplate. In the first render the knee hovered, even though the boots reached the floor. The revised knee pole and telescoping rows bring the lowest trouser point to 0.17 mm above the floor, with the lowest point on the right bottom row at least 38 mm high. Across all 65 kneel frames the smallest sampled bottom-row vertex distances were 77 mm to a trouser surface and 108 mm to a boot. These are nearest-surface probes from plate vertices, distinct from the separate triangle intersection tests.

### V216 · The Golden Hoof

[Poses](poses/V216.png) · [Measurements](poses/V216.json) · [Animated GLB](../rigged/V216.glb)

The rider starts with raised feet, shifts across the saddle position and releases each stirrup in sequence. The action requires a mount in the scene. The rig carries a seat attachment but no mount. Separate pivots on the outer edges of the moon halves let the central seam open to 52 mm before settling back to 12 mm. The first dismount exposed the red coat through the gilded panel. The adjusted backing and chest panel share the same stiff support. The lowest horse-finial vertex stayed 429 mm above a 2 m horizontal rail proxy. This tests height alone. A sloping crowd sightline, an actual rail and the mounted transition still need a scene test.

### V316 · The Master Pleater

[Poses](poses/V316.png) · [Measurements](poses/V316.json) · [Animated GLB](../rigged/V316.glb)

The green pleats open on the left step and close on the right. Both sides of the dark skirt seam use the same spatial weighting as the fan. Through two complete strides the chord between the two outer hem landmarks measured 924 mm at frames 0, 32 and 64 and 592 mm at frames 16 and 48. The diagonal apron and its fringe trail the moving waist. The profile view shows the apron lifting and the back view keeps the dark folds uninterrupted. The nine tested pairs include the fan and dark pleats against boots and trousers and the apron against both parts of the skirt.

### V416 · Grain King on the Quay

[Poses](poses/V416.png) · [Measurements](poses/V416.json) · [Animated GLB](../rigged/V416.glb)

The mantle responds in three regions. The upper fold follows the shoulder, the middle drifts aft and the lower hem turns above a flat floor. In the first render the mantle border and breeches braid followed rigid hardware weights and separated from the cloth. Both woven trims now share the fabric deformation. During the procession, the lowest hem stayed at 15 mm. The leading toe projected at least 857 mm ahead of the mantle below 150 mm. A side plane 910 mm to the right of the route represents the near face of a stack of sacks. The mantle cleared it by 108 mm or more. The plane and rail dimensions are review assumptions. The level geometry remains untested.

## Test coverage

The final review used Blender 5.3.1 to re-import each GLB and evaluate all 227 integer frames across its five clips, including both endpoints. All 7,264 selected pair checks returned zero triangle intersections. Armature poses use baked motion at 30 frames per second. The Python validator and Godot 4.8 headless smoke script both passed for the four exports. I inspected the seven views on each sheet. The mounted part of the dismount is shown above the floor because there is no horse in the review scene.

## Reproduction

Run in the 3D wardrobe directory with Blender on the path.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bear_variations.py -- V116 V216 V316 V416
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bear_variations.py -- V116 V216 V316 V416 --every-frame
python3 src/validate_rig.py rigged/V116.glb rigged/V216.glb rigged/V316.glb rigged/V416.glb
```

For the Godot smoke test, place copies of just these four exports in a temporary directory and pass its absolute path after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`. The per-clip JSON files list the part pairs and every detected crossing frame. The tests cover selected mesh pairs, sampled sole heights and the stated work measurements. They do not prove every surface free of intersections or test blends between clips.
