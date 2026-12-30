# Hornfolk · running, riding, kitchen and winter clothes

[Construction](../src/horn_women.py) · [Measurements](horn-women-checks.json) · [Register](index.md)

These are four static, metre-scale studies. Their exported parts have UVs and vertex colours. Curls, scrolls and spots are simplified to keep the close models within budget. The legs, sleeves and hands have extra loops around the bending areas. Horns, the spring mounting and the detachable fabrics have named sections.

| Plate | Base views | Triangles | Materials | Choices |
| --- | --- | ---: | ---: | --- |
| [V125 · The Starting Signal](../../veyr-wardrobe/plates/V125.md) | [Skeld Watch](../renders/V125.png) | 14,414 | 3 | The sleeve switches sides from the front to the back. Follow the front. The wearer's left side carries the saffron veil, silver horn plates and two-leaf steel spring. Keep the elbow lining, sprung leaves and ankle bearing separate. |
| [V225 · Before the Last Race](../../veyr-wardrobe/plates/V225.md) | [Stormkin](../renders/V225.png) | 14,378 | 2 | The brim crosses the horns in projection. Raise the crown and reduce the tilt so it sits above both horns. The blue plume sweeps up towards her left and back. The rear view determines the two piping arcs. |
| [V325 · The Taster at the Cooking Pots](../../veyr-wardrobe/plates/V325.md) | [Hearthbound](../renders/V325.png) | 17,146 | 2 | Use twelve separate cloths on one circular tie. Put the longer ones at the front and leave a slim gap between them. The embroidery belongs to each cloth. The joining knot sits behind the waist. |
| [V425 · The Countess’s Last Winter](../../veyr-wardrobe/plates/V425.md) | [Merefolk](../renders/V425.png) | 17,736 | 2 | Use the front view to put the gold-edged opening to her left. Carry the gathered back over a separate fluted skirt. Black ermine marks belong to the sleeve. The loose tips have separate geometry. |

## Base checks

The V125 shoulder panel initially cut the yellow sleeve. I narrowed the top of the panel and kept its lower points wide. The V225 boot swallowed the piping ends, and the first hat fit cut both horns. Both pairs now clear. The V425 proof reached 19,780 triangles. Fewer subdivisions along the lining, train and fur brought it within budget.

The [Blender check](../src/check_horn_women.py) tests 30 selected pairs and 36 principal shells at rest. It checks UV bounds and collapsed UV triangles in all four GLBs, plus the alpha declaration on V125. All returned clean results. Four-view renders were inspected for each. The small raised flower motifs and clasps need seating against their fabric in the animated copies. The proof of the translucent cuff does not establish how the engine will sort it.

The finishing pass must test asymmetrical push-off, plume bend and seat pressure, each detachable strip against the culottes, and settling of the ermine after the hand stops. A saddle, spoon and runtime wind source are external to these files.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_horn_women.py -- V125 V225 V325 V425
```
