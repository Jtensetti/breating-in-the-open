# Two early studies from the Dry Nave

[Construction](../src/shadow_interim.py) · [Rest fit](../src/check_shadow_interim.py) · [Results](shadow-interim-checks.json)

| Study | Source | Geometry | Render | Triangles |
| --- | --- | --- | --- | ---: |
| S304 | [The Night Watch in the Bell Vault](../src/s304.py) | [Blend](../blend/S304.blend) · [GLB](../glb/S304.glb) | [Views](../renders/S304.png) | 14,382 |
| S404 | [Judge of the Customs Court](../src/s404.py) | [Blend](../blend/S404.blend) · [GLB](../glb/S404.glb) | [Views](../renders/S404.png) | 17,296 |

## Drawing choices

**S304** follows the front drawing for the single rosette over the wearer's left hip. The red cap leans left and back. Three chains on each side meet a round copper medallion. The short shoulder cape stands away from both sleeves. Orange sprigs repeat on the cape and the hem. The mask has round obsidian lenses. The crescent inlays remain on the hands.

**S404** takes the clasp position from the front view. Both rows of pearls continue over the right hip onto the back of a single sash. Its short upper bridge covers the left shoulder. Two square black panels form the coat tails with the split on the centre line at the back. A diagonal flap overlaps the front. I kept the narrow eyes and the open pleated frame so the back of the head remains visible.

## Coverage

The first cape pattern cut into both upper sleeves. I eased it around the shoulders. The judge’s right arm needed a wider reach to clear the sash. I inspected the four views of each corrected figure. The checks found no crossings in 34 selected pairs across both outfits or in the eight principal shells per figure. The shell checks exclude applied pieces and deliberate seams, such as the cap and the upper edge of the mask.

All UVs lay in the unit square and no triangle collapsed in object or UV space. Both static GLBs use dyed and hardware materials.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_shadow_interim.py
```
