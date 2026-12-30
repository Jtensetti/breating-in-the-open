# Willowmere · four Elven women

[Register](index.md) · [Shared anatomy](../src/elf_women.py) · [Fit checks](../src/check_elf_women.py) · [Finishing](../FINISHING.md)

The saved studies are static. Directions refer to the wearer. These women share the ring structure of the adult faces and a new pair of long, cupped ears. A single fitted surface joins the torso and both arms. Both legs share a seat and inseam. The hand, shoe and garment sections remain separate. The two opaque materials use face-corner colour to distinguish fabric and hardware.

| Drawing | Four views | Triangles | Cut and motion plan |
| --- | --- | ---: | --- |
| [V101 · The Rooftop Cartographer](../../veyr-wardrobe/plates/V101.md) | [Skeld Watch](../renders/V101.png) | 16,850 | Use the front and back to keep the mechanical forearm and measuring tool on her left. Put the ochre folds and pouch opposite. The silver rule sits at two thigh straps. The ivory map, crossing flap, shoulder folds and five mechanical fingers are separate sections. Hinge the map towards the lifted knee and close the fingers around the edge. |
| [V201 · The Race in Oruun](../../veyr-wardrobe/plates/V201.md) | [Stormkin](../renders/V201.png) | 17,250 | Follow the profiles for two small side pockets. Stop them short of the rear seam. Keep the cropped jacket point over the centre of the scalloped cream yoke. Two red ribbons extend separately from the back of the upturned ochre brim. Check the points in a rider's starting crouch. |
| [V301 · The First Cherries of Summer](../../veyr-wardrobe/plates/V301.md) | [Hearthbound](../renders/V301.png) | 17,124 | Follow the front view for a plait over the left shoulder. Keep the low knot in the side views as its root. Six named cherries have individual stems. The separate apron has a scalloped tip, with two embroidered back points over the pleats. Turn the head while keeping the plait forward and take one fruit from the wreath. |
| [V401 · Presiding Judge of the Water Court](../../veyr-wardrobe/plates/V401.md) | [Merefolk](../renders/V401.png) | 16,782 | Carry the lined sleeve on the right, with a bare left arm and slit for the left step. The copper crest sweeps towards the right. Separate the back fan from the front lapels, the hanging cloth from the bell sleeve and the branches from the train. Keep the fan high while stepping across the gunwale. |

## Base checks

Run in the 3D directory.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_elf_women.py -- V101 V201 V301 V401
```

The check reopens the Blender files and reads the static GLB buffers. Every principal torso and leg shell formed one connected component with manifold edges. No nonadjacent self-crossings appeared on those eight shells. All 44 selected neutral pairs returned zero intersecting triangles. All exported primitives had UVs in the unit square within rounding tolerance and carried vertex colour. No UV triangle had zero area. These tests cover the named contacts at rest. The moving joints and props require separate review.

## Drawing comparison

I compared the early cuts and the final front, profile and rear sheets with all four drawings. The sheets use the studio framing with six Cycles samples and two bounces. These are stylised close-range meshes. Fine stitching, hair strands and the many folds in the drawings are simplified.

- **V101** · The first rear fold cut into the trousers. I pulled the points outward and simplified the returned edge of the crossing flap after four cap triangles lost their UV area. The ankle wraps still have a jagged line at the shoe top.
- **V201** · The first curls hung across the eyes. I lifted the front and moved the pockets towards the side seams. The neckline steps between face colours. Some boot embroidery sits slightly proud of the leather.
- **V301** · I closed a pale gap in the top of the hair, reduced the number of wreath flowers and retained all six independent cherries. A section of the right shoulder strap dips into the top of the shoulder in profile.
- **V401** · I widened the hanging cloth after the proof read as a thin ribbon. I then reduced the twist in its pale lining. The fan and train have raised branching lines. The slit opens onto the left shoe and the inner leg is deeply shadowed.
