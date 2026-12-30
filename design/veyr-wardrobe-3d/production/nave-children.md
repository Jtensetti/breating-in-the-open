# Four children of the Dry Nave

[Register](index.md) · [Shared anatomy and hood](../src/nave_child.py) · [Blender probes](../src/check_nave.py) · [Godot import test](../src/check_hood.gd) · [Blender results](nave-checks.json) · [Godot results](nave-godot.json)

![Raised hoods, from the school run to the canal bridge](nave-0.jpg)

![The same children with the hoods folded behind the shoulders](nave-180.jpg)

The children come from the chambers beneath the lake. Each mask has an ivory shell, separate inset eyes and raised ridges. The mask is narrowest on the baker and broadest on the schoolchild. The canal child's brow carries a double wave. The shell stays fixed as the fabric moves around the ears and the speckled crown. Garments use per-corner dyes and a UV layout. Metal fittings use a separate material when present.

## How to fold the hood

The atlas shows the covered head in profile and the bare crown from behind. Each four-view render keeps the hood raised for an honest comparison of the same pose. The second group image shows the lowered state. In Blender select **Folding hood**. The GLB contains the same two relative keys.

| Progress | Clearance | Lowered |
| --- | ---: | ---: |
| 0 | 0 | 0 |
| 0.5 | 1 | 0 |
| 1 | 0 | 1 |

Interpolate each half linearly. Moving only the Lowered slider from zero to one cuts through the head. The Clearance key pulls the cloth up and back first. For a normalised progress value `t`, use `1 - abs(2*t - 1)` for Clearance and `max(0, 2*t - 1)` for Lowered.

## 413 · On the Way to School · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/413.md) · [Blender](../blend/413.blend) · [GLB](../glb/413.glb) · [Source](../src/m413.py)

![On the Way to School · Skeld Watch from the front, both sides and back](../renders/413.png)

A mustard wrap and sun pin close above a blue flared coat. Contrasting repairs sit over the knees and elbow. The striped gaiters cover the boot tops. The star mittens hang a little wider than painted to clear the coat border. Both satchels remain visible in profile even though the drawing omits the rear one there. Its mount sits ten pattern units higher than the front mount. Check a seated lean with the sledge backrest before fixing that height.

## 423 · The First Riding Lesson · Stormkin

[Atlas](../../veyr-wardrobe/plates/423.md) · [Blender](../blend/423.blend) · [GLB](../glb/423.glb) · [Source](../src/m423.py)

![The First Riding Lesson · Stormkin from the front, both sides and back](../renders/423.png)

Four drilled horn buttons follow a swept placket. Each has a raised thread cross and a shank. Two separate olive panels carry the foals so the embroidery can follow the vent when the rider sits. The split rises higher than in the drawing and the gloves sit farther out to clear the skirt. The rust hood projects farthest behind the head. It clears the top button through the sampled fold. A gloved pinch at that button in both states remains to be tested.

## 433 · Baking Day in Old Kettle · Hearthbound

[Atlas](../../veyr-wardrobe/plates/433.md) · [Blender](../blend/433.blend) · [GLB](../glb/433.glb) · [Source](../src/m433.py)

![Baking Day in Old Kettle · Hearthbound from the front, both sides and back](../renders/433.png)

The headscarf folds onto an embroidered triangle above the laced plum vest. Two short panels leave side gaps for stepping up, and the sleeve gathers stand out from the knotted sash. The flour is modelled in clusters of grains rather than as a painted wash. The sleeves are fuller and the triangular back fold sits farther off the vest than on the sheet. Test the stool climb in the wooden clogs with a high knee and moving apron.

## 443 · On the Canal Bridge · Merefolk

[Atlas](../../veyr-wardrobe/plates/443.md) · [Blender](../blend/443.blend) · [GLB](../glb/443.glb) · [Source](../src/m443.py)

![On the Canal Bridge · Merefolk from the front, both sides and back](../renders/443.png)

Seven toggles follow the offset front. The sash tails hang opposite the fastening line. A bronze pin catches the right shoulder flap above the flared sleeve, and the breeches tuck inside tall boots with rear pulls. The shoulder sits slightly higher than painted to clear the sleeve. The lowest point of the pale branch is 0.866 m above the soles at rest. This is a measurement for the bridge test, not an assumed rail height. Check the actual parapet and the viewing angle from a boat during finishing.

## Reproduce

Run `python3 production/run.py verify 413 423 433 443` in the wardrobe 3D directory. To render the alternate state, run `blender -b -P src/lineup.py -- 180 413 423 433 443 --hood-down`.

The tests cover 29 neutral clearance pairs and 43 attachment pairs. At 21 samples per child Blender checks the cloth against the mask, crown and both eyes. The collar must meet the hood at both ends. Godot reads both imported shape arrays and compares the top displacement against Blender with a 1 mm tolerance. The hood drops 234, 243, 237 and 248 mm respectively. These samples do not certify every intermediate surface, self-collision, deforming anatomy or cloth dynamics. All four plate actions remain in phase two.
