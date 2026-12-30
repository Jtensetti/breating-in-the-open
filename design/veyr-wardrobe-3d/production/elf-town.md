# Willowmere men in town

[Production register](index.md) · [Construction](../src/elf_town.py) · [Neutral checks](elf-town-checks.json)

The directions below follow the wearer. These four static models use two materials each. Continuous sleeve and trouser rings carry the elbow and knee folds. Hard fittings, pendants, hair and outer panels remain separate. Vertex colours and raised details simplify the illustrated textiles.

| Plate | Four views | Triangles | Decisions from the drawings |
| --- | --- | ---: | --- |
| [V124 · After Closing](../../veyr-wardrobe/plates/V124.md) | [Skeld Watch](../renders/V124.png) | 12,150 | Use the front for the left receiver, bare scalp and open jacket. Keep the angular rear yoke and short shoulder fittings on his left. Both cases are blue with different flaps. Gather the trousers above open sandals. |
| [V224 · The Saddle Auction](../../veyr-wardrobe/plates/V224.md) | [Stormkin](../renders/V224.png) | 14,356 | The pouch appears on the near side in both profiles. Follow the front and back and place a single fringed pouch on his left. Pair the ear feathers, retain the pale plait and repeat the horseshoe outline on the rear pockets. |
| [V324 · The Portrait Painter at the Wedding](../../veyr-wardrobe/plates/V324.md) | [Hearthbound](../renders/V324.png) | 15,336 | Keep the dye marks fixed to the apron weave. Use raised scrolls and flowers on the red sleeves and repeat the central bloom at the back. The rear petal and front apron have separate hems. |
| [V424 · The Lock Baron’s Wedding Morning](../../veyr-wardrobe/plates/V424.md) | [Merefolk](../renders/V424.png) | 17,546 | Follow the rear view for the white flower and canal branches. Keep one gold line across the waist seam. The dark locks cover the top of the motif. Keep the pendant against the open chest and split the ivory robe in front. |

The initial waist cut exposed a strip of skin below the V124 and V424 belts. Both now have a trouser yoke. I reviewed front, back and both profile renders after these adjustments. The V424 lower folds partly obscure the fine central line. Check that line in motion under grazing light.

Run the following from the wardrobe 3D directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_elf_town.py
```

All 24 selected neutral pairs were clear. The 36 primary shells had no reported nonadjacent self-crossings, and the GLB checks found no collapsed UV triangles. These tests omit intentional attachments, embroidery against its backing, and contacts between moving layers.
