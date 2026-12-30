# Four children of the lower harbour, Leth

[Production register](index.md) · [Shared anatomy](../src/knyt_child.py) · [Fit tests](../src/check_quay_children.py) · [Measurements](port-checks.json)

![From left to right, the Skeld Watch, Stormkin, Hearthbound and Merefolk studies at the same scale](harbour-children.jpg)

The four Knytlings share a low jaw, paired amber eyes, raised scales and short fingers that can curl around small fastenings. The head and the tail occupy much of the silhouette. At a distance the shoulder line and headwear distinguish each faction. Close up, the closures tell us how a child would put the garment on. Each base uses two materials with colour attributes and UVs. Raised seams and ornaments add geometry that still needs a distance pass.

## 213 · First Snow · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/213.md) · [Blender](../blend/213.blend) · [GLB](../glb/213.glb) · [Source](../src/m213.py)

![First Snow · Skeld Watch from the front, both sides and back](../renders/213.png)

A rolled opening keeps the red knit hood off the jaw and eyes. The point droops behind the crown. Crossed straps with diamond slides hold the ochre layers over a fluted olive smock. The outer yoke stands wider over the arms than in the drawing and hides more of the cuffs. The lifted side hems give the wrists room. The stitched knee rounds sit above ribbed socks and laced boots.

The curl bends farther out in profile. The nearest sampled tail vertex sits 42.4 mm from the cape at rest. In the sledging crouch, track both patches against the kneecaps and check that the rear point lifts as the tail rises.

## 223 · At the Well · Stormkin

[Atlas](../../veyr-wardrobe/plates/223.md) · [Blender](../blend/223.blend) · [GLB](../glb/223.glb) · [Source](../src/m223.py)

![At the Well · Stormkin from the front, both sides and back](../renders/223.png)

The crushed felt brim tilts down at the nape, held off the skull by a fitted lining. The crown is softer and the wrap jacket fuller than on the sheet. Four brass buttons follow its curved opening. Leaf embroidery on the sleeves echoes the paired ferns on the back. Quilted knees and turned boot tops break up the short legs without concealing the ankle.

The tail projects further back at an angle to keep the curl legible from either side. The nearest socket sample is only 5.7 mm from the split shirt. During finishing, reach both hands to the high and low buttons and watch the shirt edge as the child squats.

## 233 · Market Day · Hearthbound

[Atlas](../../veyr-wardrobe/plates/233.md) · [Blender](../blend/233.blend) · [GLB](../glb/233.glb) · [Source](../src/m233.py)

![Market Day · Hearthbound from the front, both sides and back](../renders/233.png)

Eight gathered cap panels rise behind a pitched, flowered brim. The steeper angle shows the eyes below the embroidery. Wooden toggles and matching loops are separate parts on the red waistcoat. A divided pleated apron opens over the leggings and deep growth cuffs, above upturned wooden clogs.

The bow ends are shorter than in the painting. The curl crosses the opening obliquely and its closest sampled vertex lies 9.6 mm from the bow. Each closed toggle meets its own loop. For motion, pull one through and release the two ties on opposite sides of the tail.

## 243 · Off to the Ferry · Merefolk

[Atlas](../../veyr-wardrobe/plates/243.md) · [Blender](../blend/243.blend) · [GLB](../glb/243.glb) · [Source](../src/m243.py)

![Off to the Ferry · Merefolk from the front, both sides and back](../renders/243.png)

The folded hood sits behind the jaw. A pin joins it to the violet half cape. The embroidered edge traces the right shoulder and exposes the other sleeve. A ticket pocket balances the buckled bag on the opposite hip. The gathered ochre trousers end above broad, grooved boot soles for the landing.

The cape stands higher over the sleeve than on the sheet. The wrist moves slightly outward and the cross-body strap bows forward to pass over the wooden toggles. The closest sampled gaps are 5.2 mm from hand to strap and 1.8 mm from toggles to strap. Turning the spiral across the divided coat makes the opening visible from behind. Test the bag and tail on separate arcs as the child steps across the gap and check for two flat foot plants on landing.

## Reproduce the checks

Run `python3 production/run.py verify 213 223 233 243` from the 3D wardrobe directory with Blender and Godot 4.8 available. The test reopens the four files and compares 55 selected pairs that must clear and 28 contacts that must meet. A contact means the surfaces intersect at rest. Vertex samples measure distance to the other surface and can miss the closest point between edges. These checks cover selected pairs in a standing pose. All four plate actions and cloth tests remain open.
