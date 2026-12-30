# Three Elven summer studies

[Pattern source](../src/elf_summer.py) · [Fit tests](../src/check_elf_summer.py) · [Recorded results](elf-summer-checks.json)

| Study | Source | Geometry | Render | Triangles |
| --- | --- | --- | --- | ---: |
| S101 | [The Current Runner](../src/s101.py) | [Blend](../blend/S101.blend) · [GLB](../glb/S101.glb) | [Views](../renders/S101.png) | 16,576 |
| S301 | [The Blue Dyer’s Midsummer Night](../src/s301.py) | [Blend](../blend/S301.blend) · [GLB](../glb/S301.glb) | [Views](../renders/S301.png) | 17,306 |
| S401 | [The Pearl Merchant’s Summer Ball](../src/s401.py) | [Blend](../blend/S401.blend) · [GLB](../glb/S401.glb) | [Views](../renders/S401.png) | 17,800 |

## View choices

**S101** keeps the front view’s mechanical left arm. The open cuff around the metal elbow uses the profile gathering and the back view’s return to the buckle. The Y continues over the shoulders on its own cyan emissive material. Mottled lilac and sage faces suggest the reflective weave. The shader does not change colour with viewing angle. The split in each white shoe continues through the black sole into separate inner and outer rubber pads.

**S301** shows the rosette in both profiles. I kept one rosette fixed over the opening at the wearer’s left hip. A fan of striped folds hangs over three fringed sash ends. The cream flowers and gold vines belong to the flared sleeves. The fingertips carry a blue stain.

**S401** uses the front opening on the wearer’s left. The brooch pins the mantle at the left shoulder. The cream and blue-grey cloth sweeps round the right hip and diagonally up the back. The long pearl strand is independent of the smaller mantle pearls. Hair pins and a fine gold chain sit above the opening at the back.

## Rest fit

I checked 40 selected contacts across the three figures. Each figure also had eight principal surfaces checked at rest. The first runner cuff crossed the upper and lower plating. I opened the folded rings and moved the upper arm out to clear the body. The dyer’s bell hem also needed a little extra width at the wrist to clear the skirt. Reviewing the first renders also showed red cloth breaking through the striped sash and a pearl fringe buried in the dark silk. I widened the striped sash at its lower edge, reseated the rosette and reshaped the merchant’s drape to follow the widest folds. The revised checks found no remaining crossings in the selected pairs or nonadjacent faces of the selected surfaces. The shoulder insertions on S301 and the strand mounting point in the S401 belt overlap the supporting garments by design.

Each GLB has dyed and hardware materials. S101 has the extra light. No UVs lay outside the unit square and no triangle had zero area in UV or object space. I reviewed four views of each static export. The moving rigs use separate files.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_elf_summer.py
```
