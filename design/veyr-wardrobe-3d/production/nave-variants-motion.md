# Dry Nave: the winter trail lord

[Static wardrobe studies](nave-men.md) · [Rig and garment source](../src/finish_nave_variants.py) · [Blender reimport tests](../src/review_nave_variants.py) · [Godot playback](../src/test_nave_variants.gd)

The existing editable static Blend files are unmodified. Separate rigged GLBs capture individual facial shells, layered garments, fittings and trims, along with five clips. Two-link legs and hips are skinned; independent garment hinges have a bounded 120 Hz semi-implicit damped spring response (stiffness 61, damping 11, forced by each periodic movement). The animation channels bake the cloth response so the GLB and Godot do not depend on unsupported Blender cloth modifiers. It is not interactive soft-cloth simulation. The close-view budgets retain raised embroidery and multiple garment sections; no distance LODs are included.

## V212 · Lord of the Winter Trail · Stormkin

[Plate](../../veyr-wardrobe/plates/V212.md) · [Rig](../rigged/V212.glb) · [Pose measurements](poses/V212.json) · [Godot playback](poses/V212-godot.json) · [Checks](rigs/V212.json)

![Winter lord idle, gait, turn, seated with sharp mask turns](poses/V212.png)

The fur brim's curled points and turquoise strings identify the head silhouette. The fitted crimson doublet, angular shoulders, yellow branch work and long split skirts retain the Stormkin courtly riding cut. His legs spread for the saddle action, and each coat panel sweeps broadly up over the corresponding thigh. In the action the two pendulum branches on either side of the mask rotate independently of the face with a bounded lag on turns. The imported mask yaw reaches ±56.963 degrees, while the left and right bead strands stay at least 31.761 mm and 43.881 mm respectively from the raised collar. Six outward or forward thigh rays (three positions along the thigh, two directions) per side intersect the corresponding panel at every sampled frame, including the saddle clip. Neither hand reaches through a panel. Surface overlaps against the named boots, breeches, adjacent skirt, and collar/shoulder/doublet of both strands are all absent in those samples. This proves relative coverage and clearance in a seated pose, not contact with a supplied saddle or rider locomotion on a moving mount. The coat is visibly flared more than in the painted standing figure, and the final close-view mesh has not yet been reduced to a distant LOD.

## Reproduction

```sh
blender -b -P src/finish_nave_variants.py -- V212
blender -b -P src/review_nave_variants.py -- V212
godot --headless --script src/test_nave_variants.gd -- "$PWD" V212
python3 production/register_rig.py V212
```

The pose JSON covers all 227 integer frames across idle, walk, run, turn and the plate-specific action. The checks are BVH triangle crossings of the explicitly named surface pairs and the plate-specific coverage/distance gauges; they do not prove global self-collision freedom. Godot 4.8 imports the same bytes and advances the animation player to every sample, measuring live Skeleton3D pose rotation. The standard rig validator independently measures skin weights, required bones and deformation. No GPU benchmark or game-client requirement is claimed.
