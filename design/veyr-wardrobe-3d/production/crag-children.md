# Young Hornfolk from Orrek’s Throat

[Production register](index.md) · [Atlas](../../veyr-wardrobe/peoples/hornfolk.md) · [Head construction](../src/crag_child.py) · [Blender test](../src/check_crag.py) · [Measurements](crag-checks.json)

![Front comparison at one scale, from Skeld Watch to Merefolk](crag-children.jpg)

The four children share rounded cheeks, a short neck and a low shoulder line. Each pair of horns has its own growth path and taper. The tightly curved pair needs space by the ears while the two small pairs can sit among the forehead curls. Each family has a different way of dressing a child without snagging the horns.

## What the tests cover

The Blender check reopens each master, checks selected seams for contact and checks nearby surfaces for unwanted intersections. For each child it moves the horns rigidly around a pivot 27 mm above the world-space chin minimum, sampling nine yaw angles from −60° to 60° at 0°, 10° and 20° of forward nod. No horn triangles intersected the named garment surfaces at the 108 sampled poses. The measurements list those surfaces for each child. These are base meshes. The fitting tests leave skin deformation, moving fasteners and fabric response for the animation pass.

Run `python3 production/run.py verify 513 523 533 543` from the 3D wardrobe directory with Blender and Godot 4.8 available.

## 513 · Uphill · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/513.md) · [Blender](../blend/513.blend) · [GLB](../glb/513.glb) · [Source](../src/m513.py)

![Uphill from the front, both sides and back](../renders/513.png)

The pale buds sit high in the curls. A child can put this coat on from the front without pulling fleece over the tips. The red foreparts part above the knees. Navy patches protect the bent knees on a climb, and crossed stitching marks the hood from behind.

The five loops sit on the right panel and the pegs on the left. Each loop meets its own peg at rest. The model uses a flatter hood lip, a lower top toggle to clear the fleece and shorter webbing to stay on the seat.

**Motion work remaining** — Release each engaged loop, swing both panels apart and dress the child with the hood behind the horns. Check the webbing through a high step.

## 523 · By the Foal Paddock · Stormkin

[Atlas](../../veyr-wardrobe/plates/523.md) · [Blender](../blend/523.blend) · [GLB](../glb/523.glb) · [Source](../src/m523.py)

![By the Foal Paddock from the front, both sides and back](../renders/523.png)

A thick horn sweeps back around each ear. The collar rises at the jaw and dips behind the curls. The embroidered ponies face the back vent, leaving the opening free to spread when the child leans against a rail. A narrow cream cuff keeps the flared sleeve above the fingers.

Four red discs have separate meshes and crossed threads. The lowest sits on the left skirt. The arms rest slightly wider than in the plate. Raised cords describe the horses and a few toe scratches stand in for worn leather.

**Motion work remaining** — Lean over a rail at button height, compress the individual felt discs and measure sleeve clearance at the hands through the lean.

## 533 · On Bread Day · Hearthbound

[Atlas](../../veyr-wardrobe/plates/533.md) · [Blender](../blend/533.blend) · [GLB](../glb/533.glb) · [Source](../src/m533.py)

![On Bread Day from the front, both sides and back](../renders/533.png)

The horns turn inward above two plaits. Short green sleeves expose the full linen undersleeves. Gold grain follows the jacket, leaving a clear field of copper stripes below the waist. The apron ties at the back above the loose trousers.

The pocket projects farther than in the painting to give it an open mouth and side gussets. The hem turns back beneath it. The shirt tucks into a high waist and the wheat stitches and clog straps are simplified. A 67.58 mm sphere descended through 89 sampled positions with 2.039 mm minimum clearance to the apron and pouch.

**Motion work remaining** — Load the pocket with a round loaf. Measure the side-to-side hem height difference as it settles, then check the reserve fold through a walk. The insertion gauge applies no weight.

## 543 · Island Excursion · Merefolk

[Atlas](../../veyr-wardrobe/plates/543.md) · [Blender](../blend/543.blend) · [GLB](../glb/543.glb) · [Source](../src/m543.py)

![Island Excursion from the front, both sides and back](../renders/543.png)

Two short buds project through dense curls. The yellow cape fastens low across the blue jacket and falls to a long corner on the wearer’s right. The leaf border follows the sloping back edge. An offset knot lets the fringed red sash hang beside the coat opening. High leather boots close around gathered trouser legs.

The cape spreads farther at the wrists than in the plate. The first fitting cut through a sleeve and hand, so the final shoulder flare and hem stand clear of both. The shell clasp sits forward of the jacket. The hem carries raised leaves in place of flat embroidery. The rigid nod check also tests the face against the clasp.

**Motion work remaining** — Repeat the downward look with a weighted neck. Apply a short wave impulse to the free edge and check the sleeves, sash, clasp and settling time in both engines.
