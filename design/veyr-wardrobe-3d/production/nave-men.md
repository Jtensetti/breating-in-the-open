# Dress and duty in the Dry Nave

[Production register](index.md) · [Blender probes](../src/check_court.py) · [Godot probes](../src/check_court.gd) · [Fit data](court-checks.json) · [Imported geometry](court-godot.json)

![Shaft doctor, winter rider, organ bellows treader and memorial guest](nave-men.jpg)

Run `python3 production/run.py verify V112 V212 V312 V412` in the wardrobe's 3D directory with Blender 5.3.1 and Godot 4.8 available. The [first three masks](nave-court.md) share these test files. The four studies here add 23 part rotations at seven angles each. The largest difference between the two engines’ rounded bounds was 1 mm on the memorial guest. The other three matched to the millimetre. The probes check the exported mesh origins and dimensions. They do not measure cloth behaviour or joint deformation.

## V112 · The Shaft Doctor · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/V112.md) · [Blender](../blend/V112.blend) · [GLB](../glb/V112.glb) · [Source](../src/v112.py)

![The Shaft Doctor from the front, both sides and back](../renders/V112.png)

A short turquoise waistcoat leaves the white wrap coat visible below its pockets. Six sections preserve alpha values of 0.48 for the single layer and 0.66 for the doubled material after import. A swab bag sits on the right. The opposite pocket narrows at the arm. The hood point lies over crossing seams between the shoulders. The red strokes pick out a long mask above the clean cloth.

Four closed zip tracks with raised teeth and pulls connect the front skirts and rear piece to the gussets. The boots clear all these parts at rest. The overlap is shorter, the guards plainer and the white fabric cleaner than in the painting. Open the zips and test the boots against the free edges during a stair climb.

## V212 · Lord of the Winter Trail · Stormkin

[Atlas](../../veyr-wardrobe/plates/V212.md) · [Blender](../blend/V212.blend) · [GLB](../glb/V212.glb) · [Source](../src/v212.py)

![Lord of the Winter Trail from the front, both sides and back](../renders/V212.png)

The dark fur rises in two points around a striped cap. Short turquoise drops frame the mask above angular shoulders. Gold branches fan out over the back and down two crimson saddle panels. Raised spiral wraps give the boots their weight.

The beads are shorter to clear the high collar. Layered locks stand in for individual hairs, the skirt points are rounder and the rear split is wider than on the plate. The mask and drops cleared the collar, shoulders and doublet at 31 rigid yaw samples from −75° to +75°. Test free bead swing and coverage of both thighs in a saddle during finishing.

## V312 · The Organ Bellows Treader at Dawn · Hearthbound

[Atlas](../../veyr-wardrobe/plates/V312.md) · [Blender](../blend/V312.blend) · [GLB](../glb/V312.glb) · [Source](../src/v312.py)

![The Organ Bellows Treader at Dawn from the front, both sides and back](../renders/V312.png)

The hood rises beside the floral mask and settles behind the shoulders. Cream balloon sleeves carry raised botanical stitching. A woven belt gathers the large checks in two arcs behind the burgundy waistcoat. Dark leggings and green kneebands lead to soft red shoes.

The hood stands farther off the face and the checks are coarser. Shorter, more symmetrical tails meet at the belt and clear the hands, cuffs, legs and kneebands. The next test needs a moving bellows lever and a raised knee.

## V412 · Guest at the Memorial · Merefolk

[Atlas](../../veyr-wardrobe/plates/V412.md) · [Blender](../blend/V412.blend) · [GLB](../glb/V412.glb) · [Source](../src/v412.py)

![Guest at the Memorial from the front, both sides and back](../renders/V412.png)

The ferryman’s speckled head and crescent hands provide the anatomical starting point. The mask extends below the eyes. His forearms reach farther forward. Pale overlapping lapels open onto indigo, a broad dark sash and alternating front tabs. Each outer sleeve wraps around a blue lining with a raised silver lily stem. A long stepped train falls behind the boots.

The lining opens wider than in the painting to show the flowers in the standing study. The embroidery uses larger petals and piping in place of fine brocade. The hand and forearm clear the lining and outer fall. The overlapping cloth and embroidery are separate meshes and still need seam constraints. In the slow bow, bring the hands together and reveal the lilies in sequence before the folds close again.
