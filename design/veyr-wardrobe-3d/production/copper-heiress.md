# The Copper Heiress on the stair

[V405 drawing](../../veyr-wardrobe/plates/V405.md) · [Animated copy](../rigged/V405.glb) · [Pose sheet](poses/V405.png) · [Selected contacts](poses/V405.json) · [Step and heel measurements](poses/V405-lift.json)

The rear view determines the split down the back. Both profiles show a pronounced cascade, so the two sides each have a lining, six stepped tiers, raised leaf stitches and a folded gold edge. I kept the two front clasps and recut the puffed upper sleeves around the adult Hornfolk arm. I followed the drawing for the dark nape knot and used the shared Hornfolk face and horn pattern. The original study is untouched. Its dense lacework and horn rings are simplified on the animated copy.

The copy has 16,740 triangles, two materials, 41 joints and five baked clips. A pin on each hip drives a separate two-joint assembly. Each bank holds its shape as the arm moves away from the rising edge. The right side opens before the left. On the way down it waits until the knee has passed the lining. In earlier fittings the hand struck a tier during the run, then the knee crossed the new lining on the return. I opened the arm path, recut the lining and delayed the right bank’s return.

## Export tests

The contact test checks 11 named mesh pairs at all 227 integer frames across the five clips. These pairs include the opposite banks, sleeves, horns, hands, legs, boots and collar. No selected pair crossed on those frames. The arm is lifted to clear the skirt in this motion. An overhead reach needs a separate test.

For the 65 frames of the action, the stair starts 290 mm forward of the origin and stands 160 mm tall. Its collision box ends 0.1 mm below the tread to distinguish contact from intrusion. The boots, legs and flounces cleared this box. The right sole reached 192.866 mm, then rested at 160 mm with its footprint entirely over the tread at frames 30–34. The left foot stayed on the floor. The stair is a review prop and is absent from the exported GLB.

At frame 16 the right hem measured 123.831 mm above the floor and the left 76.795 mm. At frame 48 the left hem was 22.929 mm higher than the right. Across the action, the largest measured change in mesh edge length within either bank was 0.000257 mm. The nearest sampled heel vertex was 227.602 mm from the banks. This distance is a sample of the rear 57 mm of each boot in its bottom 46 mm, tracked by vertex index from frame zero. It is not a continuous minimum between triangles.

The pose sheet shows the four movement clips followed by three views of frame 32. The wire makes the silhouette wide and stiff when raised. A narrow stairwell, multiple steps, a moving support and a helper holding the skirt are outside this test.

## Reproduce

Run from the wardrobe 3D directory with Blender 5.3.1.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v405.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v405.py -- --every-frame --fast
python3 production/register_rig.py V405
```
