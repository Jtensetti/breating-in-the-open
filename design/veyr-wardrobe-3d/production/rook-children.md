# Children of the Rookery Stair

[Production register](index.md) · [Atlas](../../veyr-wardrobe/peoples/birdfolk.md) · [Feathers, bills and wings](../src/rook_child.py) · [Blender checks](../src/check_rook.py) · [Measurements](rook-checks.json)

![Four children at the same scale, in faction order](rook-children.jpg)

For these children the arms are wings. The shoulder feathers continue into overlapping rows of coverts and long outer feathers. The separate tail fan emerges through a different opening on each garment. In profile, the riding pupil has the longest fan and the swimmer the shortest. Each bill has separate upper and lower parts.

## How to read the measurements

Run `python3 production/run.py verify 613 623 633 643` from the 3D wardrobe directory with Blender and Godot 4.8 available. The fitting script reopens each Blender file and measures selected contacts and clearances. For each fan, it rotates the mesh independently about local X and Z through −24° to +24° in 4° steps. Each entry gives the axis, angle and number of overlapping triangle pairs against the listed hems. Both sweeps include neutral. All 104 samples cleared the tested hems. [Godot 4.8](../src/check_rook.gd) rotates the actual imported fan around the converted pivot. Its [six bounds per pose](rook-godot.json) matched the Blender results in all 624 coordinates after rounding to millimetres. The automated comparison permits a 1 mm difference. These rigid rotations leave body weight, feather flex and fabric simulation for the motion pass.

## 613 · On the Way Up the Stairs · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/613.md) · [Blender](../blend/613.blend) · [GLB](../glb/613.glb) · [Source](../src/m613.py)

![On the Way Up the Stairs from the front, both sides and back](../renders/613.png)

The pale crest sweeps back above a short open bill. The red tunic carries raised diamonds between diagonal seams. Blue braces cross over the back and meet brass fittings at the waist. Each knee has its own dark leather patch and visible basting so a worn patch can come off without disturbing the trouser seams.

The vents sit farther out behind the folded wings and the shanks are longer than in the plate. The first rear arch cleared the tail at rest but caught it in 18 of 26 rigid samples. Raising and widening the arch cleared the full sweep.

**Motion work remaining** — Climb an oversized step. Compress the leading patch on the edge before curling the toes over it. Track load transfer from knee to foot.

## 623 · The First Riding Lesson · Stormkin

[Atlas](../../veyr-wardrobe/plates/623.md) · [Blender](../blend/623.blend) · [GLB](../glb/623.glb) · [Source](../src/m623.py)

![The First Riding Lesson from the front, both sides and back](../renders/623.png)

A long russet crest follows the hooked bill. The folded wings and tail share dark bars. Three individual crossed cloth knots span both teal fronts, so the child can lean forward against the saddle without a hard fitting digging into the chest. The three front toes and rear toe remain exposed below crossed shin wraps.

The barred tail emerges from a feather socket that bridges the breeches and fan. The rear notch is wider and deeper than in the painting. The two yellow sprigs sit higher to keep their tips away from the rising fan.

**Motion work remaining** — Compress all three knots against a practice saddle and pitch the body forward. Check the socket through the lean and follow the tail through both layers.

## 633 · The Harvest Dance · Hearthbound

[Atlas](../../veyr-wardrobe/plates/633.md) · [Blender](../blend/633.blend) · [GLB](../glb/633.glb) · [Source](../src/m633.py)

![The Harvest Dance from the front, both sides and back](../renders/633.png)

Cinnamon cheeks sit beneath the slate crest. The red waistcoat carries raised roses above the olive sash. The dance skirt has two independent woven tiers. A long step can expose a second rhythm of stripes between the pleats. Four curved claws on each foot have room below the cuffs.

The back opening is higher and wider to keep both tiers clear of the pale-tipped tail. The child stands more narrowly than the reference. The roses have fewer petals, the sash folds are more regular and the feather bars are cooler in colour.

**Motion work remaining** — Take a long stride into a pivot. Track the distance between the moving hems, claw tips and fanning feathers. Check that the inner skirt stays beneath the outer pleats.

## 643 · On the Way to Swimming Lessons · Merefolk

[Atlas](../../veyr-wardrobe/plates/643.md) · [Blender](../blend/643.blend) · [GLB](../glb/643.glb) · [Source](../src/m643.py)

![On the Way to Swimming Lessons from the front, both sides and back](../renders/643.png)

The broad bill, brown crest, short fan and webbed feet distinguish the swimmer. A yellow waxed tunic splits at both sides. A rope belt holds the front and back skirts against the rolled blue trousers. The bare ankles end in three spreading toes joined by a continuous membrane.

The blue flap arches farther over the right wing than in the painting so the feather tips can pass underneath. Its binding uses short chevrons. The raised rear hem exposes more of the trouser seat above the fan. Both web sections have a lowest vertex at floor level in the neutral stance.

**Motion work remaining** — Plant the entire web before shifting weight. Measure the contact area under load and fold the wing through the side opening without pulling the flap or catching the toes.
