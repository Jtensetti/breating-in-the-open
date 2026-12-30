# Dry Nave: the shaft doctor and winter trail lord

[Static wardrobe studies](nave-men.md) · [Rig and close garment source](../src/finish_nave_variants_close.py) · [Earlier motion draft](../src/finish_nave_variants.py) · [Blender reimport tests](../src/review_nave_variants.py) · [Godot playback](../src/test_nave_variants.gd)

The existing editable static Blend files are unmodified. Separate rigged GLBs capture individual facial shells, layered garments, fittings and trims, along with five clips. Two-link legs and hips are skinned; independent garment hinges have a bounded 120 Hz semi-implicit damped spring response (stiffness 61, damping 11, forced by each periodic movement). The animation channels bake the cloth response so the GLB and Godot do not depend on unsupported Blender cloth modifiers. It is not interactive soft-cloth simulation. The final close-view meshes are now within the 18,000-triangle target. Section-specific quadric reduction preserves the masks, separate motion parts and transparent material divisions. Dense embroidered and repeated fittings are simplified at the close-character budget; no distance LODs are included. Both figures were reimported, collision-tested and rendered again after reduction, and the Godot playback checks repeated against the new GLB hashes.

## V112 · The Shaft Doctor · Skeld Watch

[Plate](../../veyr-wardrobe/plates/V112.md) · [Rig](../rigged/V112.glb) · [Pose measurements](poses/V112.json) · [Godot playback](poses/V112-godot.json) · [Checks](rigs/V112.json)

![Shaft doctor in the standing and stair poses with the final step-height gauge](poses/V112.png)

The turquoise pockets and the outer shell retain two levels of transparency over the white wrap. Godot reads alpha 0.66 and 0.48. The close fit places all transparent sections on the same UV sheet as the coat and replaces the separate trim pigments with per-corner colour. There are four materials and 17,128 triangles. The editable study remains unchanged.

The four lower openings spread as the knee rises. The two sides of each measured seam are 7.605–15.112 mm apart at idle. Maximum stair openings are 123.305 mm and 519.768 mm on the left, 83.694 mm and 176.543 mm on the right, front then rear. Each sole reaches 207.702 mm. These distances track landmarks near the hem. The fasteners use baked movement without individual metal teeth interlocking. No triangle crossings occurred in 14 named pairs at 227 integer frames, including both boots and the zip rails.

The hood, pouch and raised hand remain distinct. The step block in the sixth view is a height gauge for the final stance. Its position does not establish collision clearance against a moving staircase.

## V212 · Lord of the Winter Trail · Stormkin

[Plate](../../veyr-wardrobe/plates/V212.md) · [Rig](../rigged/V212.glb) · [Pose measurements](poses/V212.json) · [Godot playback](poses/V212-godot.json) · [Checks](rigs/V212.json)

![Winter lord idle, gait, turn, seated with sharp mask turns](poses/V212.png)

The [riding pattern](../src/winter_rider.py) cuts the animated copy from the first 32,957-triangle motion draft to 17,565 triangles across 41 pieces with one opaque material. The double gold edging shares vertices with each split coat panel. A folded strip winds eight times around each calf. The red crown, curled fur points, raised scrolls, crimson doublet, carved mask and turquoise strings remain separate details. The editable standing study stays intact.

All five clips retain the 43-joint animation. Comparing the first draft and new channels gave a maximum component difference under 0.00000015 after accounting for equivalent quaternion signs. In the saddle action, the rider spreads his knees, the two halves of the coat rise with the thighs and the bead strands lag the mask as he looks sharply left and right. Measured mask yaw reaches ±56.963°. The closest sampled bead vertices to the collar are 31.480 mm away on the left and 43.790 mm on the right.

On reimport, six rays from each thigh reached the corresponding coat panel on every one of the 227 frames. None of the ten tested surface pairs crossed. These checks cover the hands against the coat, the panels and scrolls against boots and breeches, the opposing boots, the opposing panels and the beads against collar, shoulders and doublet. The wider flare compared with the drawing provides clearance for the seated pose. No mount was supplied for a contact test.

I checked the idle, walk, run, turn and four saddle views. The mask turns clear of the collar and the gold edging follows the rising panels. No obvious tears, limb clipping or broken joints are visible. The outer folds become angular at full spread.

## Reproduction

```sh
blender -b -P src/finish_nave_variants_close.py -- V112 V212
blender -b -P src/review_nave_variants.py -- V112 V212
godot --headless --script src/test_nave_variants.gd -- "$PWD" V112 V212
python3 production/register_rig.py V112 V212
```

The pose JSON covers all 227 integer frames across idle, walk, run, turn and the plate-specific action. The checks are BVH triangle crossings of the explicitly named surface pairs and the plate-specific coverage/distance gauges; they do not prove global self-collision freedom. Godot 4.8 imports the same bytes and advances the animation player to every sample, measuring live Skeleton3D pose rotation. The standard rig validator independently measures skin weights, required bones and deformation. No GPU benchmark or game-client requirement is claimed.
