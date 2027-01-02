# Four Bearfolk men from Rimewake

[Production register](index.md) · [Wardrobe atlas](../../veyr-wardrobe/catalog.json) · [Shared anatomy and tailoring](../src/bear_men.py) · [Rest fit checks](../src/check_bear_men.py)

These are static studies. Each sleeve or exposed forearm has supporting rings through the elbow region, and each boot upper turns into a continuous shaft at the ankle. The ruff uses a shaped surface under silhouette tufts. The blue watch coat uses a shorter ruff tucked into its fleece. The two opaque materials separate the hardware from the dyed surfaces. Colour lives on face corners so small fastenings and individual pieces can retain their colours on one UV sheet.

## 812 · The Guide in the Spruce Forest

[Drawing](../../veyr-wardrobe/plates/812.md) · [Blender](../blend/812.blend) · [GLB](../glb/812.glb) · [Source](../src/m812.py)

![Brown bear in a waxed cape with a yellow rope harness, two map pockets and buckled gaiters](../renders/812.png)

The rope hangs on the guide's own left as in the front view. Both harnesses rise to the shoulder under a dropped hood. The front cape has one low point. The back has a pair of shorter points with the tail between them. The forearms stand slightly farther apart than in the drawing so the paws can pass the case flaps. The top of each case turns inward to meet the trousers.

Trace rain from each shoulder during the walking action. The rest test casts vertical rays from the three lowest tips. The walk still needs moving fabric, a check of the actual runoff path over the folds and enough room for both hands to open the cases.

## 822 · Night Watch over the Herd

[Drawing](../../veyr-wardrobe/plates/822.md) · [Blender](../blend/822.blend) · [GLB](../glb/822.glb) · [Source](../src/m822.py)

![Watchman in a navy saddle coat with a red tassel, fleece collar, plum sash and crescent borders](../renders/822.png)

The cap tips back, with its tassel over the centre of the nape as in the rear view. The side view sets the length of the cord. The red openings at the front and back part over a dark undercoat. Both carry crescents, with the longer sash end on the wearer's left. The quilting uses alternating relief across the body and skirts. The painted embroidery is reduced to a few raised shoots.

During the slow head turn, let the fleece give under the jaw. Check both ears and the moving tassel throughout. The rigid yaw samples below leave collar compression and tassel movement for that pass.

## 832 · The Coppersmith

[Drawing](../../veyr-wardrobe/plates/832.md) · [Blender](../blend/832.blend) · [GLB](../glb/832.glb) · [Source](../src/m832.py)

![Black bear in a red jacket with gold branching decoration, striped sash, laced cuffs and a hide apron](../renders/832.png)

The front view sets the length of the central apron panel. The two shorter hides turn round the back with a gap left for the brush. The closures sit far enough forward to reach them under the elbow. The striped falls hang on the left and the metal toe caps cover the fronts of the boots. The gold stitching follows the front opening and crosses the rear yoke. The sleeves carry the dark lining, with no extra hanging trim near the lacing.

The hammer is a separate tool. During the strike, keep both wrist cords tight, track the head of the hammer past the off hand and check the front hide stays centred as the worker bends.

## 842 · Lyrhaven Lock Keeper

[Drawing](../../veyr-wardrobe/plates/842.md) · [Blender](../blend/842.blend) · [GLB](../glb/842.glb) · [Source](../src/m842.py)

![White bear with a diagonal navy jacket, broad woven belt and a single ochre shoulder cloth](../renders/842.png)

The keeper wears the mantle on his own right. Its two front toggles and broad rear sweep are part of the same drape. The short edge leaves the left side open for the lever stroke. The short pale tail sits inside the rear opening. The ivory gussets are sewn over the dark skirt with paired fastenings. The belt falls stay toward the front of the left hip.

The lever belongs to the lock. Test the left arm from the overhead grip to hip height and watch for the elbow catching the fringed belt ends. Also check that rotating the torso does not pull the far edge of the mantle over that shoulder.

## Reproduction

Run in the wardrobe 3D directory after building the four plates.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bear_men.py
```

These checks use the saved meshes in world space. They exclude intended attachments and do not test skinning, live cloth or tool paths.

The [recorded rest checks](bear-men-checks.json) show 19 clear pairs, three runoff rays missing the cases, 13 rigid yaw samples clear of the collar and all nine knot contacts present. Each of the four static GLBs has two materials and UVs within the unit square. No triangle in these exports had zero UV area. The four-view sheets above were reviewed in front, back and both profiles. In the static study the watch coat overlaps some cuff straps and the coppersmith has a small spot of trouser visible at the side of each apron return. Those fits need additional clearance in the skinned copies.
