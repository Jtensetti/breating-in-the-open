# Bearfolk men · four variations

These four bases are **static**. The Blender files retain garment names so a finisher can select rigid pieces and soft panels separately. The GLBs contain metre-scale geometry, projected UVs, corner colour and two shared materials per character. Elbows, knees and ankles use rings through the bending areas. Separate boots, cuffs and hand parts still need their own skinning tests. Fine stitched designs, fur, brocade and wear in the paintings are simplified into shaped surfaces, tufts and raised motifs.

| Drawing | Four-view render | GLB triangles | Height including ornaments |
| --- | --- | ---: | ---: |
| [V116 · The Gatekeeper at the Pass](../../veyr-wardrobe/plates/V116.md) | [Skeld Watch](../renders/V116.png) | 14,754 | 2.219 m |
| [V216 · The Golden Hoof](../../veyr-wardrobe/plates/V216.md) | [Stormkin](../renders/V216.png) | 17,712 | 2.563 m |
| [V316 · The Master Pleater](../../veyr-wardrobe/plates/V316.md) | [Hearthbound](../renders/V316.png) | 13,588 | 2.160 m |
| [V416 · Grain King on the Quay](../../veyr-wardrobe/plates/V416.md) | [Merefolk](../renders/V416.png) | 17,244 | 2.220 m |

## Cuts and motion requirements

**V116** follows the front drawing for side assignment. The ivory shoulder and ivory thigh plates are on his right, with a leather upper arm pocket and rust thigh plates on his left. The amber visor is opaque. Three independent lamellar rows per leg spread over a common underlayer. The proof hid their outer lips, so I increased the flare and corrected the breastplate stand-off. At rest the vertical bounds of adjacent rows overlap by 138 mm and the lowest row clears the boot top by 180 mm. Preserve the stepped order with separate row pivots. Kneel and inspect the lowest plates against a bent knee and boot, including the underside of the lip.

**V216** uses the front-facing silhouette of the horse and turns the whole hat brim up over the ears. Both profiles inherit that one orientation. The first wide cuffs sank into the sleeves, so the finished cuffs turn out over them. Two named, curved moon halves leave a red seam of 12 mm. Their upper and lower bounds agree to within 0.22 mm at rest. The horse base is 2.448 m above ground. Keep the horse rigid, animate the fringe separately and check the seam closing from behind during dismount. The rail height and mounted rider transform remain necessary for a crowd sightline test.

**V316** has exactly one green fan, on the wearer's left as shown in front. The drawing repeats it in both profiles. Alternating high and low folds share the same boundary positions as the dark pleats. The proof needed stronger green contrast and a better fit around the embroidered back. Straight spans of the fan measure 499 mm at the hem and 38 mm at the waistband. Give the boundary vertices matching weights on both pieces and let alternate strides open the lower folds. Check the apron tassels, buckles and raised sleeve flowers while walking.

**V416** places the beaded mantle on the right, following the front and back drawings. The other profile shows the gold coat and the raised muzzle. I lifted the mantle over the outer shoulder and moved the long edge behind the leg after the first proof. A second fit adjustment keeps the red breeches under the gold hem. The lowest bead or fold clears the floor by 15 mm. The shoe tips project 715 mm ahead of the foremost mantle vertex below 150 mm in the standing pose. When walking past sacks, drive the trailing cloth from the shoulder and check that the shoes remain readable from each side. The floor margin is small enough to require explicit checks on slopes and stairs.

## Recheck

Run this from the 3D wardrobe directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bear_variations.py
```

[The checker](../src/check_bear_variations.py) reads exported primitive counts, UV and colour attributes and the material count. It measures the saved Blender assets in the standing pose. I compared the four-view proofs and final renders to the drawings. All twelve listed mesh pair checks returned zero triangle intersections. Vertical bounds are measured over whole objects and include trim. The toe comparison uses the side projection. These tests cover selected static clearances only. No armature, clip, dynamic cloth, scene collision or game import has been verified here.
