# Dry Nave: the shaft doctor and winter trail lord

[Static wardrobe studies](nave-men.md) · [Rig and close garment source](../src/finish_nave_variants_close.py) · [Earlier motion draft](../src/finish_nave_variants.py) · [Blender reimport tests](../src/review_nave_variants.py) · [Godot playback](../src/test_nave_variants.gd)

The existing editable static Blend files are unmodified. Separate rigged GLBs capture individual facial shells, layered garments, fittings and trims, along with five clips. Two-link legs and hips are skinned; independent garment hinges have a bounded 120 Hz semi-implicit damped spring response (stiffness 61, damping 11, forced by each periodic movement). The animation channels bake the cloth response so the GLB and Godot do not depend on unsupported Blender cloth modifiers. It is not interactive soft-cloth simulation. The final close-view meshes are now within the 18,000-triangle target. Section-specific quadric reduction preserves the masks, separate motion parts and transparent material divisions. Dense embroidered and repeated fittings are simplified at the close-character budget; no distance LODs are included. Both figures were reimported, collision-tested and rendered again after reduction, and the Godot playback checks repeated against the new GLB hashes.

## V112 · The Shaft Doctor · Skeld Watch

[Plate](../../veyr-wardrobe/plates/V112.md) · [Rig](../rigged/V112.glb) · [Pose measurements](poses/V112.json) · [Godot playback](poses/V112-godot.json) · [Checks](rigs/V112.json)

![Shaft doctor in the standing and stair poses with the final step-height gauge](poses/V112.png)

The pale wrap and dark-purple, speckled head preserve the shaft medic identity; the visibly double-layered turquoise vest sits above the waist and its pockets retain the original independent attachments. Godot 4.8 imports the two transparent material alpha values, 0.48 and 0.66. The existing base zip teeth and pulls are retained. The upper seams share the same side weighting and the lower panels spread independently where the zip rails begin. At standing idle, the measured lower-zip edge landmark pairs stay 7.060–34.809 mm apart. Their separations increase in the stair clip: maxima 129.729 mm at the left front, 329.245 mm at left rear, 133.073 mm at right front and 195.170 mm at right rear. These are geometric measurements between sampled lower-edge landmarks, not a zipper interlock simulation. The left/right sole peaks reach 207.535 and 207.488 mm. The render includes an illustrative step-height block at the final pose; the motion has not been checked against production stair geometry or a physical collision proxy at every frame. All named lower garment, zip-rail, trouser, boot, hand/pocket, gauntlet/vest and hood/mask surface tests have zero triangle overlaps across all five imported clips. The lower coat is deliberately more flared at the hips and the trouser width/depth inside the coat is reduced for clearance versus the plate's narrower wrap. Detached-looking rails in the wider gait pose depict the opened fasteners; they are not simulated metal tooth chains. The 17,590-triangle close-view mesh reduces the earlier 41,783 triangles while retaining those attachments and transparent seams. The edge landmark positions are reselected on the sparser geometry: this increases the measured resting landmark distance without an equivalent visible open zip. The sampled action still opens them substantially. Distant LODs remain outside scope.

## V212 · Lord of the Winter Trail · Stormkin

[Plate](../../veyr-wardrobe/plates/V212.md) · [Rig](../rigged/V212.glb) · [Pose measurements](poses/V212.json) · [Godot playback](poses/V212-godot.json) · [Checks](rigs/V212.json)

![Winter lord idle, gait, turn, seated with sharp mask turns](poses/V212.png)

The fur brim's curled points and turquoise strings identify the head silhouette. The fitted crimson doublet, angular shoulders, yellow branch work and long split skirts retain the Stormkin courtly riding cut. His legs spread for the saddle action, and each coat panel sweeps broadly up over the corresponding thigh. In the action the two pendulum branches on either side of the mask rotate independently of the face with a bounded lag on turns. The imported mask yaw reaches ±56.963 degrees, while the left and right bead strands stay at least 31.926 mm and 43.790 mm respectively from the raised collar. Six outward or forward thigh rays (three positions along the thigh, two directions) per side intersect the corresponding panel at every sampled frame, including the saddle clip. Neither hand reaches through a panel. Surface overlaps against the named boots, breeches, adjacent skirt, and collar/shoulder/doublet of both strands are all absent in those samples. This proves relative coverage and clearance in a seated pose, not contact with a supplied saddle or rider locomotion on a moving mount. The coat is visibly flared more than in the painted standing figure, and the 15,964-triangle close mesh has not yet been reduced to a distant LOD. The previous 32,957-triangle motion draft was reduced primarily in the saddle panels, repeated leg wraps and filigree.

## Reproduction

```sh
blender -b -P src/finish_nave_variants_close.py -- V112 V212
blender -b -P src/review_nave_variants.py -- V112 V212
godot --headless --script src/test_nave_variants.gd -- "$PWD" V212
python3 production/register_rig.py V112 V212
```

The pose JSON covers all 227 integer frames across idle, walk, run, turn and the plate-specific action. The checks are BVH triangle crossings of the explicitly named surface pairs and the plate-specific coverage/distance gauges; they do not prove global self-collision freedom. Godot 4.8 imports the same bytes and advances the animation player to every sample, measuring live Skeleton3D pose rotation. The standard rig validator independently measures skin weights, required bones and deformation. No GPU benchmark or game-client requirement is claimed.
