# Three masks from the Dry Nave

[Register](index.md) · [Blender tests](../src/check_court.py) · [Godot tests](../src/check_court.gd) · [Fit measurements](court-checks.json) · [Imported geometry](court-godot.json)

![The signal coat, the black sun and the lock stair](nave-court.jpg)

Run `python3 production/run.py verify V104 V204 V404` in the 3D wardrobe directory with Blender 5.3.1 and Godot 4.8 available. Fastening checks require surface intersections and the named clearance pairs require zero intersections. To test export fidelity, both applications rotate selected parts from −15° to +15° in 5° increments around a lateral axis. The Godot script takes only section names and pivot positions from the Blender probes. It loads the GLB and measures transformed vertices afresh. All 112 bounding boxes agreed to the nearest millimetre. These rotations test coordinates and origins. They do not simulate cloth or certify walking clearance.

## V104 · The Signal in the Fog · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/V104.md) · [Blender](../blend/V104.blend) · [GLB](../glb/V104.glb) · [Source](../src/v104.py)

![The Signal in the Fog from the front, both sides and back](../renders/V104.png)

A bright dress shows through a smoke-coloured coat. Twin taped seams frame the rear panel. Angular corners, side darts, hard silver shoulders and a diagonal storm flap distinguish the outer layer from the softer Merefolk fabrics. Red strokes frame the long mask. A separate headset and asymmetrical greaves pick up its pale highlights. The darts are wider and the boot fastenings simpler than in the plate. The eyes are inset opaque lenses.

In 20 rear samples the shell was in front of the dress along the view ray. The record gives horizontal position, height and separation in millimetres. All eight transparent sections retained their assigned opacities in Godot (0.45, 0.60 and 0.72 across the coat). Check actual draw order in motion.

The sight test raises the front rim by up to 45 mm. At seven downward pitches and three yaw angles, both lens-centre rays cleared the clothing. The rows give pitch, yaw, left and right obstruction flags. A separate whole-collar translation test gave no mask, lining, head or headset contacts at 32 combinations of lift and pitch. The sight test projects from the lenses and does not model an open eye socket. Test dynamic corner folds on a turn during finishing.

## V204 · Under a Black Sun · Stormkin

[Atlas](../../veyr-wardrobe/plates/V204.md) · [Blender](../blend/V204.blend) · [GLB](../glb/V204.glb) · [Source](../src/v204.py)

![Under a Black Sun from the front, both sides and back](../renders/V204.png)

The vast tilted brim reads against the ivory face. Gold rays on the upper surface echo the underside vines. Unequal pearl strands hang clear of the mask. The deep bow and full sleeves frame a narrow waist. The coat reveals the right scarlet boot in front. A higher rear vent starts directly below the stitched sun to expose the dark trousers in a stride.

The crown sits farther back and the brim higher than in the painting. The initial studio light washed out the upper surface. A separate matte finish restored the dark velvet. The metallic thread is raised geometry and the top ray pattern is an interpretation. The buckles clear the skirt at rest. Test loading the forward boot in a long stride before accepting the split.

## V404 · Owner of the Lock Stair · Merefolk

[Atlas](../../veyr-wardrobe/plates/V404.md) · [Blender](../blend/V404.blend) · [GLB](../glb/V404.glb) · [Source](../src/v404.py)

![Owner of the Lock Stair from the front, both sides and back](../renders/V404.png)

Each rear tier has its own mesh and gold pin. The offset gathers repeat the stepped locks, while the short front leaves the costly waves visible on her right leg. Gathered sleeves contract sharply at the cuffs. The higher collar uses chevron piping in place of fine brocade, the breaking waves repeat more regularly and the arms stand farther out to support the sleeves.

The mask clears the collar. All three tiers clear both hands, sleeves, legs and the raised embroidery at rest. Adjacent layers still intersect along the gathers (263 upper-to-middle and 521 middle-to-lower triangle pairs). Separate those surfaces and constrain the pins before simulation. In the stair test each layer must lift independently on three steps. The seven rotations per tier use the centre of its pin assembly as a reference only.
