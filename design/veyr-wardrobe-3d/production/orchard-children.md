# Children of the Cloud Orchard

[Production register](index.md) · [Faces and wing construction](../src/orchard_child.py) · [Fit probes](../src/check_orchard.py) · [Fittings and excursions](orchard-checks.json) · [Blender and GLB membranes](young-wings-checks.json) · [Godot surfaces](young-wings-godot.json)

![Four children at the same scale, in faction order](orchard-children.jpg)

Two pairs of wings fold behind each child. The longer pair lies closer to the coat. The shorter pair sits farther aft on separate pivots. This makes the supports more visible in profile than in the paintings. The dark slot lining, raised binding and two projecting roots mark where the fabric needs to open for a rig. These are modelled fittings over the coat surface. Cutting deformable openings and weighting their edges remain finishing work.

The children share cheek rings adapted from the Willowmere studies, rounded ears and four fine feelers. Face width, hair, complexion, height, wing span, rake and how the wings clear the hem vary by plate. A coloured UV atlas covers the opaque body sections. Each wing keeps separate materials for its field, margin and two sets of veins.

## 313 · On Frosty Ground · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/313.md) · [Blender](../blend/313.blend) · [GLB](../glb/313.glb) · [Source](../src/m313.py)

![On Frosty Ground · Skeld Watch from the front, both sides and back](../renders/313.png)

The hood folds thickly around the neck and the braid rests on its back. The two chest cords carry snowflake mittens at slightly different heights. The tiled knee pads and fleece boot tops interrupt the dark trousers wherever snow would collect. The shoulders sit squarer and the collar rolls wider than in the painting. The back bindings indicate the allowance for growth. The extra pleats cannot yet open.

Keep the visible chest ties for the resting pose. Trace the alternative cord through the sleeves separately before animating how the child puts on the mittens.

## 323 · Along the Herding Path · Stormkin

[Atlas](../../veyr-wardrobe/plates/323.md) · [Blender](../blend/323.blend) · [GLB](../glb/323.glb) · [Source](../src/m323.py)

![Along the Herding Path · Stormkin from the front, both sides and back](../renders/323.png)

The buff brim rises at the forehead. The feelers sweep out below it and the ribbon ends arch over the rear edge. The chin ties start behind the feelers so they do not cross. Six buttons set the angle of the overlap. Twin side straps hold the waist above two separate riding skirts. Pale leaf sprigs follow the edges of the vent.

The long pair reaches slightly past the back hem. Seat the child with wings folded and track both bound openings as the embroidered panels spread around the saddle.

## 333 · On the Way to the Harvest Festival · Hearthbound

[Atlas](../../veyr-wardrobe/plates/333.md) · [Blender](../blend/333.blend) · [GLB](../glb/333.glb) · [Source](../src/m333.py)

![On the Way to the Harvest Festival · Hearthbound from the front, both sides and back](../renders/333.png)

The freckled child wears a green ribbon, a flowered mustard jacket and an apron with an offset square pocket. The skirt falls in sixteen folds over ribbed stockings. A vertical spray fits between the two roots. The shorter apron width leaves space for the fingers. The collar is taller and the foliage bolder than painted.

The lowest side clasps sit at approximately (±53, −62, 552) in drawing units. Test a separate reach on each side and watch the shoulder rotation and the nearest membrane.

## 343 · First Spring Rain · Merefolk

[Atlas](../../veyr-wardrobe/plates/343.md) · [Blender](../blend/343.blend) · [GLB](../glb/343.glb) · [Source](../src/m343.py)

![First Spring Rain · Merefolk from the front, both sides and back](../renders/343.png)

A leaf-edged blue flap falls over the child's right shoulder. A bronze clasp pins it to the lowered ochre hood. The opposite hip carries the knot and fringed ends of the sea-green sash. Gathering the outer cuffs over a narrow liner keeps the hands visible. Turned-up trousers leave a strip of sock above the crossed boot ties.

The flap is shorter at the back to leave both roots uncovered. The centre split and the broad hem are more regular than the wet folds in the drawing. Check the roots against the hood and both slot rims during the crouch and the jump.

## What was measured

From the wardrobe 3D directory, run `python3 production/run.py verify 313 323 333 343` with Blender 5.3.1 and Godot 4.8 available. The saved files supply 52 expected attachment contacts and 19 selected pairs that must stay apart. The four resting membranes on each child are checked against one another. Each membrane has 320 translucent faces, with alpha 0.23 on the field and 0.39 on the margin. Godot must preserve both values and the opaque veins.

For a separate fit probe, each entire wing rotates rigidly about its own root through 0, 15, 30 and 45 degrees. The 64 sampled wing positions clear the body and clothing, excluding the bound mounts. This probe does not test the space between samples, mutual wing contact during motion, transparency sorting or cloth simulation. The four plate actions remain open.
