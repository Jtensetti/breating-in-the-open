# Knytling trades

[Patterns](../src/knyt_trade.py) · [Rest fit](../src/check_knyt_trade.py) · [Checks](knyt-trade-checks.json)

Each woman has her own shoulder, elbow, wrist, hip and ankle placement. The arms and legs use continuous rings near each bend. A forty-ring spiral narrows from the tail root to the tip. These static studies share the facial construction of the four harbour women. Raised shapes, folds and coloured details carry the main motifs. The smallest individual stitches and surface scratches are omitted.

| Plate | Base | Source | Views | Triangles | Materials |
| --- | --- | --- | --- | ---: | ---: |
| V123 | [GLB](../glb/V123.glb) · [Blend](../blend/V123.blend) | [Pipe sealer](../src/v123.py) | [Sheet](../renders/V123.png) | 15,824 | 3 |
| V223 | [GLB](../glb/V223.glb) · [Blend](../blend/V223.blend) | [Bride](../src/v223.py) | [Sheet](../renders/V223.png) | 15,850 | 2 |
| V323 | [GLB](../glb/V323.glb) · [Blend](../blend/V323.blend) | [Skater](../src/v323.py) | [Sheet](../renders/V323.png) | 15,584 | 2 |
| V423 | [GLB](../glb/V423.glb) · [Blend](../blend/V423.blend) | [Jeweller](../src/v423.py) | [Sheet](../renders/V423.png) | 17,666 | 3 |

## Drawing choices

**V123** follows the front drawing for the yellow case on the wearer’s right thigh. The rear view appears to swap the case and thigh plate. The ribbed shoulder hose uses a separate 45% opaque shell with raised ribs. The tank and pressure dial sit above the root of the curl.

**V223** keeps the front and back faces of the rust fans on a shared pleated core. Three strings of beads fall on each side. The two embroidered fish face the opening in the back of the coat. I widened this split after the first fitting caught the gold piping on the tail.

**V323** has turquoise markings on both sides of the crown, an ivory fleece border and a pierced navy back panel edged in red and cream. The short pleats start below the opening. The apron carries two facing birds above three red tassels. The longer view of each skate determines the shape of the curled steel toe.

**V423** keeps the frown and raised chin from the front view. The back view places the tight curl over the drapery, while the profile shows clear space above the bell. I used the profile for the tail height, set three bands around the curl and kept the long cream sash on the wearer’s right. The lavender tulle is a separate 62% opaque layer. The bottom rim lies in one horizontal plane.

## Rest fit

The GLBs were checked for nonzero triangle area in object and UV space, unit-square UV bounds and the intended material split. The checks cover 43 named contact pairs and eight principal surfaces per plate in neutral pose. All passed. These checks exclude intentional joins between trim or equipment and its supporting surface. The four-view sheets are 2120 × 840.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_knyt_trade.py
```
