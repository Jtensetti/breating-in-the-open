# Four ways to leave room for wings

[Production register](index.md) · [Wingfolk drawings](../../veyr-wardrobe/peoples/wingfolk.md) · [Membrane measurements](wing-checks.json)

The folded wing profile changes with the equipment. The rope worker carries much of the weight at the hips. The scout needs an opening above the saddle. The festival dancer has more fabric behind her knees. The boat passenger has to release a shoulder flap. Each study has two independently editable membranes on either side of the spine.

![All four wing arrangements viewed from the back at a common scale](wingfolk.jpg)

## 311 · In the Rope Workshop

[Drawing](../../veyr-wardrobe/plates/311.md) · [Blender](../blend/311.blend) · [GLB](../glb/311.glb) · [Source](../src/m311.py)

![Silver locks, an orange knot, rope coils, patched slate trousers and folded wings](../renders/311.png)

Side lacing draws the short blouse into a front knot. Three turns of rope hang from each hip ring. The heavier work trousers form a second, wider outline below the belt. The long membranes spread just outside that outline from the back and separate in depth from the side. The strands and wing veins are modelled as raised geometry. When the character reaches forward, check the two lower tips against the rope coils before setting the final angle of the sockets.

## 321 · Above the Herd

[Drawing](../../veyr-wardrobe/plates/321.md) · [Blender](../blend/321.blend) · [GLB](../glb/321.glb) · [Source](../src/m321.py)

![Oblique brim, rust plumes, teal riding coat, red flowers and tall boots](../renders/321.png)

The tilt of the hat keeps the plumes on one side of the crown. The two plaits fall forward, leaving four small gold-edged openings visible at the back. The lower coat separates into points on both sides of the saddle line. The bright hooks and red flowers carry the riding colours even when the membranes obscure the back. Test the first downstroke from a seated pose and look for the ends of the coat catching under the wings.

## 331 · The Pollen Festival

[Drawing](../../veyr-wardrobe/plates/331.md) · [Blender](../blend/331.blend) · [GLB](../glb/331.glb) · [Source](../src/m331.py)

![Pale flowers in dark curls, gathered sleeves, striped apron and a double yellow skirt](../renders/331.png)

The marigold skirt lifts at different heights below the striped apron. The raised sleeves stop in front of the sockets. The red bodice leaves a narrow strip of embroidery visible between the wings. In the first neutral fit the two right membranes touched at their shared origin. Offsetting the two roots within each socket removed those intersections while retaining the combined outer opening. During the raised-arm test, check clearance from both the sleeves and the outer skirt.

## 341 · At the Turn of the Tide

[Drawing](../../veyr-wardrobe/plates/341.md) · [Blender](../blend/341.blend) · [GLB](../glb/341.glb) · [Source](../src/m341.py)

![Close pale curls, a single embroidered shoulder fall, crossed green silk and a pointed back hem](../renders/341.png)

The chest panels cross below a narrow neckline. Pale bands fasten at the right hip and a second layer of darker silk extends past the outer hem. The opening over the left leg is narrower than the first fitting so that the panel still covers the opposite knee. The single clasp keeps the embroidered shoulder fall separate from the long wings. Test it by opening the nearer pair first, then taking a long step from the quay.

## What was measured

Run this from the model directory. The script reopens the Blender meshes, checks pairs of transparent surfaces for intersections in the saved pose and checks the corresponding GLB materials. The record gives each membrane's vertical span in metres, its polygon count in Blender and its exported alpha values.

```sh
blender -b --disable-autoexec --python-exit-code 1 -P src/check_wings.py -- 311 321 331 341
```

All sixteen membranes were separate in the neutral pose. The intersection test covers the transparent panels. Raised veins, hair, cloth, body contacts and transparency sorting during flight still require motion tests. These models are static.
