# Rimewake · four Bearfolk women

[Register](index.md) · [Dress construction](../src/bear_dress.py) · [Rest fit](bear-dress-checks.json)

The four studies use named sleeves with extra loops around the elbows, fitted jackets, stockings, boots, short tails and two separate skirt panels. The panels can part around a knee without stretching the piping across both legs. Four views of each final base were examined. The coat stitching, tufts and raised flowers simplify the paintings for the close-range budget.

| Plate | Views | Triangles | Materials | Reading of the drawing |
| --- | --- | ---: | ---: | --- |
| [S108 · The Ice Hotel Hostess](../../veyr-wardrobe/plates/S108.md) | [Skeld Watch](../renders/S108.png) | 17,824 | 3 | Follow the rear view for the cyan Y. The amber line pauses at the short tail. Keep both light colours separate from the red chevrons. The edge panels use fixed colours to suggest the iridescence in profile. |
| [V208 · The Winter Well Keeper](../../veyr-wardrobe/plates/V208.md) | [Stormkin](../renders/V208.png) | 17,826 | 2 | Turn the pointed hat back and lift the fleece above the eyes. Two striped braids frame the rear opening. The front fringe hangs loose over the centre stripe. |
| [V308 · The Bride’s Elder Sister](../../veyr-wardrobe/plates/V308.md) | [Hearthbound](../renders/V308.png) | 15,932 | 2 | The profiles repeat the flowers. Follow the front drawing for one cluster above her right ear. Both ribbons fall behind the shoulders from a common fastening. The birds face one another above five tassels. |
| [V408 · The Banker at the Spring Auction](../../veyr-wardrobe/plates/V408.md) | [Merefolk](../renders/V408.png) | 17,886 | 2 | Keep a high crossover under the collar, stagger the two brocade fronts over the dark pleats and expose the citron lining at the wrists. Each hanging cuff has a separate gold weight. |

## Checks and limits

The first S108 proof showed a guard cutting through the dress. Spreading the forearms cleared the coat, but the red sleeve still broke through the guard. Tapering the lining below the elbow fixed that second fault. A new pair test covers the sleeve and guard. V208 needed room at the sides of the quilted skirt. V308's rear ribbons now meet the fastening at the crown.

[The check](../src/check_bear_dress.py) found no triangle intersections in 22 selected part pairs and no nonadjacent self-crossings in 36 principal shells at rest. The exported UVs lie in the unit square with no collapsed UV triangles. The GLB material check found both emissive channels on S108. The studio render does not measure visibility in snow.

During the motion pass check the light junctions while turning, the riding braids and fleece while seated, the ribbons against both shoulders and the weighted cuffs through three rising bids. These static exports contain no armature or physics simulation.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bear_dress.py -- S108 V208 V308 V408
```
