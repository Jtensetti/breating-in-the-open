# Knytling women

[Pattern source](../src/knyt_women.py) · [Static fit](../src/check_knyt_women.py) · [Results](knyt-women-checks.json)

The women share the drawing scale of the harbour study 211. Each has a shaped throat under the lifted corners of the smile, independent eye sections, three fingers and a thumb on each hand, and a continuous tapering tail fitted to her own rear opening. Tighter rings follow the narrowing curl. The embellishments use shaped edges, colour bands and raised motifs in place of fine individual stitches.

| Plate | Base | Source | Views | Triangles | Materials |
| --- | --- | --- | --- | ---: | ---: |
| V102 | [GLB](../glb/V102.glb) · [Blend](../blend/V102.blend) | [Valve cleaner](../src/v102.py) | [Sheet](../renders/V102.png) | 16,022 | 3 |
| V202 | [GLB](../glb/V202.glb) · [Blend](../blend/V202.blend) | [Wedding](../src/v202.py) | [Sheet](../renders/V202.png) | 16,532 | 2 |
| V302 | [GLB](../glb/V302.glb) · [Blend](../blend/V302.blend) | [Lacemaker](../src/v302.py) | [Sheet](../renders/V302.png) | 15,838 | 2 |
| V402 | [GLB](../glb/V402.glb) · [Blend](../blend/V402.blend) | [Tea at customs](../src/v402.py) | [Sheet](../renders/V402.png) | 17,506 | 3 |

## Drawing choices

**V102** has the large flow wheel on the wearer’s left chest and a smaller return wheel below. The round throat fitting stays fixed as a grille. The dark guards leave the fingers exposed. A separate orange shell at 48% opacity reveals the lighter hoses, front and rear. The channels describe routing around the legs. They contain no simulated coolant.

**V202** uses the paired gold spirals as a rigid extension of the bridal cap. Four pearl strands fall in front of the shoulders. The front opening and scalloped rear arch are cut into a separate blue coat skirt over the cream breeches. The back view determines the root of the curl.

**V302** keeps the lace points, open diamonds and pearl row above the eyes. I widened the cap after an early fitting let the skull through. The front of the ruff drops between the shoulders. The apron carries seven crosswise bands above flowered scallops. The gathered brown breeches remain visible at both sides.

**V402** shows the tassel near a front hip in one view and beside the tail in the rear view. I followed the rear view and put a single ivory tassel to the wearer’s left of the tail. The high rear edge of the collar drops well below the chin in front. The wire funnel is a rigid shell with a metal rim. The outer sleeve layer has 52% opacity. A dark inner robe covers the back opening between the skirt and trousers.

## Static fitting

The final four-view sheets were rendered at 2120 × 840. I checked the neutral exports for triangle area in object and UV space, UV bounds, and the intended metal, dyed and transparent material split. No collapsed triangles or UVs were found. The named contact pairs and sampled continuous body shells had no triangle crossings in the fitting test. Attached trim shares space with the surfaces supporting it. These files are static. The moving versions are checked separately.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_knyt_women.py
```
