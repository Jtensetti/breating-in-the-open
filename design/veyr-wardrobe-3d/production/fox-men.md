# Four men of Salt Hoof

[Register](index.md) · [Shared anatomy](../src/fox_men.py) · [Clearance checks](../src/check_fox_men.py) · [Motion criteria](../FINISHING.md)

These are static studies. Each garment has continuous topology from one wrist to the other through the shoulders. The trouser legs share the seam under the seat. The brush has one main skin with small outline tufts. The ears, hands, boots, vents and fittings remain editable. Two opaque materials carry colour by face corner. Fur and surface wear are simplified at this distance. Keep the fittings rigid and assign the tuft tips to their nearest brush segment when skinning.

| Drawing | Four views | Triangles | Cut and drawing choice |
| --- | --- | ---: | --- |
| [712 · Cliff Climber](../../veyr-wardrobe/plates/712.md) | [Skeld Watch](../renders/712.png) | 17,206 | The rope sits at his left hip as seen from the front. Both profiles use this one coil. The back view supplies the ear notch, Y brace and short split. The tall collar stays open in front. |
| [722 · Winter Herdsman](../../veyr-wardrobe/plates/722.md) | [Stormkin](../renders/722.png) | 17,522 | The red sash hangs to his right. The back view determines the separate, red-embroidered riding skirts. The brush hangs slightly farther out than in profile to give the vent room. |
| [732 · Potter](../../veyr-wardrobe/plates/732.md) | [Hearthbound](../renders/732.png) | 15,974 | The front view sets two striped thigh panels. A second pair frames the brush. The jacket is cut higher over the sides. I lowered the apron attachment and widened the jacket after the stripes broke through the cloth. |
| [742 · Cutting Reeds](../../veyr-wardrobe/plates/742.md) | [Merefolk](../renders/742.png) | 15,942 | The mantle covers the wearer's right shoulder in all views. I widened it over the sleeve, brought the waist of the rain flap inward and kept its lower edge outside the tunic. The left arm is held farther out than in the drawing. |

## Checks and unresolved contacts

The Blender 5.3.1 four-view renders were inspected from the front, back and both sides. Small irregular seams remain where the belts meet the top of the skirts and where the climbing boot laces enter the leather. Refit these before close-up work. Each main torso and trouser shell is connected and edge-manifold. The checker found no intersections between nonadjacent triangles on those eight shells. All 19 selected pairs of neutral surfaces returned zero intersecting triangle pairs. Each mesh had an active UV layer. This check does not evaluate UV distortion.

Run from the 3D directory.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_men.py -- 712 722 732 742
```

The command also prints exploratory rigid rotations. They do not determine the neutral pass. Each probe moves an unskinned region about an assumed pivot while the surrounding outfit stays fixed. The following limits apply only at the tested angles.

- **712** · The left thigh sample clears the coil at 0°, 15° and 30° of lift with outward rotation of a quarter of that angle. At 45°, 60°, 75° and 90° it intersects in 32, 110, 106 and 104 triangle pairs. Suspend the coil on a moving keeper and test the complete bent leg on the ledge.
- **722** · A rigid brush lift clears the riding skirts and embroidery at 0°, 4° and 8°. Contact starts at the 12° sample with eight pairs and grows to 26 at 16° and 46 at 20°. Open the upper vent during the mount. Test both skirts against the saddle and thighs.
- **732** · The brush clears the rear apron and jacket at nine sampled angles from −12° to 12° in 3° increments. Check the seated wheel pose with each front panel following its own thigh.
- **742** · The brush clears both layers at six sample angles from 0° to 20° in 4° increments. Check that the overlap stays outside the lower cloth as the back bends over the water.

No deformation, live wind, cloth simulation or five-clip acceptance is established by these checks.

## Motion review of the exported rigs

The [skinned copies](../rigged/) have a seven-joint brush, articulated ears, separate front panels and rear vents. The gait and weight transfers drive the secondary motion. On 712 a sliding keeper now takes the rope around the hip as the knee comes up. The 722 skirts have separate hem controls, and the cuff studs and high lapel no longer share a forearm binding. The short jacket on 732 has extra room over the apron. The rain flap on 742 has its own allowance over the lower cloth.

I inspected the actual exported poses of [712](poses/712.png), [722](poses/722.png), [732](poses/732.png) and [742](poses/742.png). Each sheet shows idle, walk, run, turn and three views of the work pose. The adjacent JSON files give intersecting frames and minimum sole heights. Across 227 frames per character at 30 fps the selected garment pairs showed no intersections, including the 722 riding skirts against the boots. This covers the character geometry. No physical cliff, saddle, wheel or water surface was present. The panels still move quite stiffly under large lifts. Loose ends use baked follow-through, with no wind solver running.

Run in the studio directory to regenerate the copies and measurements.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_fox.py -- 712 722 732 742
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_export.py -- --every-frame --fast 712 722 732 742
python3 production/register_rig.py 712 722 732 742
```
