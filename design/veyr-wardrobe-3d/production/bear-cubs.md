# Bearfolk children of Rimewake

[Production register](index.md) · [Child anatomy and tailoring](../src/bear_cubs.py) · [Fitting checks](../src/check_bear_cubs.py) · [Measurements](bear-cubs-checks.json)

These are four static studies. Each child has a short muzzle, a smiling mouth, round ear cups, broad cheeks, short fingers, a full waist and a separate boot last. The proportions come from the child drawings. The shared adult file supplies geometric helpers for section rings, piping and cloth panels. The skull, limbs, palms and clothing use their own outlines and proportions.

| Plate | Height | Triangles | Opaque materials |
| --- | ---: | ---: | ---: |
| 813 | 1.3249 m | 17,088 | 1 |
| 823 | 1.3137 m | 17,506 | 1 |
| 833 | 1.3408 m | 17,930 | 2 |
| 843 | 1.3059 m | 16,206 | 1 |

The scale in metres is a design choice for the four children. The drawings have no scale bar. All four models store the dyes on face corners. Only 833 uses a second material, for the metal pins in the leather tabs. The other fastenings are wood or cloth. Each sleeve, trouser leg and boot has support rings at the bend. The low relief on the cheeks and the smooth cloth simplify the individual hairs and fabric grain in the drawings. The scarf, short ties, shoulder cloth and straps are separate sections for the motion pass.

## 813 · On the Way to the Sledging Hill

[Drawing](../../veyr-wardrobe/plates/813.md) · [Source](../src/m813.py) · [Blender](../blend/813.blend) · [GLB](../glb/813.glb)

![Brown cub with a blue scarf, three toggles, red braces and a padded yellow suit](../renders/813.png)

The written brief mentions buckles. The three broad wooden toggles in front match the drawing. The bare paws also follow the drawing. A red tab rises behind each boot, with the upper loop tilted outward to show it from the side. The knee patches turn around the bent surface of the trousers. The Y of the braces ends above a small tail and a shaped seat patch.

The first fitting put the tail into the seat reinforcement and the lower brace. The new notch and shorter brace leave the tail clear. The widest bare paw measures 116 mm across and each toggle assembly including the loops spans 146 mm. The mittened grasp and seat compression against a sledge still require a posed test.

## 823 · The First Riding Lesson

[Drawing](../../veyr-wardrobe/plates/823.md) · [Source](../src/m823.py) · [Blender](../blend/823.blend) · [GLB](../glb/823.glb)

![Tawny cub in a red riding cap and green coat with two embroidered horses at the rear](../renders/823.png)

The illustration leaves the second pocket partly hidden under the sash. I followed the single pocket named in the catalogue, on the child's right. The sash ties on the child's left. The knot stays at least 81 mm away from the centre line at rest. The third toggle crosses the front wrap. Two red horses turn inward across the back split, with the short tail set between them.

Two dark seams of the underlap show through the upper skirt and a cuff strap picks up the coat colour near its edge. Check those layers on the moving copy. Test a forward lean in the saddle. The front wrap needs to compress while the knot and ties stay clear of all three toggle assemblies.

## 833 · At the Apple Market

[Drawing](../../veyr-wardrobe/plates/833.md) · [Source](../src/m833.py) · [Blender](../blend/833.blend) · [GLB](../glb/833.glb)

![Pale cub with red apple embroidery, striped apron, two open coin pockets and red shoes](../renders/833.png)

The cropped jacket stays open over a cream shirt. The rear view sets the shorter apron length and tail opening. The top edges of the two front pockets stand away from the apron. Each mouth has a reinforced edge, side walls and a bottom seam. The bow ends are shorter than in the illustration to keep the near pocket open. The pockets project farther in profile to make room for the knuckles. A few stripe ends at the rear waist extend into the lower edge of the sash. Tuck those under the sash when weighting the apron.

After an allowance for the piping and backing, each mouth measures about 138 × 85 mm. The opposite knuckles span 101 × 80 mm in the resting orientation. This simple width and depth check leaves little depth to spare. The finishing pass still has to bring each paw across the body and through the rim without stretching it.

## 843 · At the Water’s Edge

[Drawing](../../veyr-wardrobe/plates/843.md) · [Source](../src/m843.py) · [Blender](../blend/843.blend) · [GLB](../glb/843.glb)

![Brown cub in a teal crossover coat, golden shoulder cloth, tied belt and rolled trousers](../renders/843.png)

I followed the front and back views for the small gold mantle on the child's right shoulder. The lowest border wraps around the upper arm. A separate clasp holds the corner to the standing collar. Three wooden toggles follow the overlap below the clasp. The coat side inserts are pale and the high back notch opens over the tail.

The first fit brought the paw into the low edge of each cuff. Raising the cuff exposed a short section of the forearm. The wrist seam remains visible at the transition into the paw. Match the weights of those rings when rigging. The squat, stone throw and return to standing still need to demonstrate that the tail and paws stay clear.

## Reproduction

Run in the wardrobe 3D directory after building the four studies.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bear_cubs.py
```

This checks the saved Blender meshes in world space. Passing IDs after `--` prints their measurements without replacing the report. The 25 selected pairs were clear at rest and all 16 attachment tests showed contact. The four exported files had UVs in the unit square and no triangle with zero UV area. No armatures, clips, runtime cloth or action checks are included.
