# V221 · Tentmaker's seated lean

[Atlas plate](../../veyr-wardrobe/plates/V221.md) · [Original editable study](../blend/V221.blend) · [Motion export](../rigged/V221.glb) · [Pose sheet](poses/V221.png)

Keep the pointed wine-coloured hood's rigid pins and ridge, ivory mask, gathered cream sleeves, warm trousers, embroidered teal boot cuffs and circular canvas tool roll. The model's original silhouette remains recognisable in the seated pose. The peak is slightly higher and the roll sits higher and behind the waistband; sleeves and inside trouser panels have extra motion clearance. The base is unchanged.

A two-link leg adjustment gives the wearer a lowered pelvis, bent knees and spread stirrup stance. The shoulders lean into the gesture; a separate head joint turns the mask underneath the hood. A damped hinge integrated at 120 Hz supplies the small ridge response, baked at 30 Hz. The roll and harness are attached to a hip joint.

At the close-mesh level there are 16,006 triangles (71,214 before finishing), 39 joints and one material. Blender checked the named surface pairs at 227 integer frames across five clips, with zero crossings. A 300 × 201 × 371 mm cantle clearance gauge was tested during the seated part of the action. The raised roll assembly cleared the gauge by 46.369 mm at the closest overhead sample; no fixture triangle overlap was observed across 36 frames. Godot 4.8 imported and sampled the skin independently, obtaining 46.304 mm gap and 50.018 degrees of head travel relative to the hood. See [Blender samples](poses/V221.json), [cantle reference](poses/V221-saddle.json), [Godot skin samples](poses/V221-godot.json) and [registration](rigs/V221.json).

A separate bounded free hinge test checks dry/wet wind response and freezing without overriding authored animation. The response is not a full-cloth solver or a real saddle assembly; the game mount, collision environment, separate distance meshes and rendered performance are not included.

## Reproduce

From the wardrobe 3D directory:

~~~sh
blender -t 2 -b --python-exit-code 1 -P src/finish_v221.py -- V221
python3 src/finish_uv.py V221
blender -t 2 -b --python-exit-code 1 -P src/review_v221.py -- --every-frame --fast
python3 production/register_rig.py V221
godot --headless --script src/test_v221.gd -- "$(pwd)/rigged/V221.glb"
godot --headless --script response/test_exports.gd -- "$(pwd)/rigged" V221
godot --script src/preview_v221.gd -- "$(pwd)/rigged/V221.glb"
~~~


The two full sleeves use inset UVs to keep the simplified edges inside the atlas. All positions, normals, indices and skinning tracks remain unchanged.
