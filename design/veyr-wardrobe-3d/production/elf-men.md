# Elven performers

[Pattern source](../src/elf_men.py) · [Rest fit](../src/check_elf_men.py) · [Checks](elf-men-checks.json)

The men use the facial construction and five-finger hands of the earlier adult elf patterns. Each has a separate shoulder, elbow, wrist, waist, stance and ear fit. Continuous rings follow the hip, knee and ankle shapes. The smaller embroidery is represented with coloured geometry on the garment. Hardware uses one metallic material and everything else uses one dyed material.

| Plate | Base | Source | Views | Triangles |
| --- | --- | --- | --- | ---: |
| V109 | [GLB](../glb/V109.glb) · [Blend](../blend/V109.blend) | [Cable dancer](../src/v109.py) | [Sheet](../renders/V109.png) | 14,218 |
| V209 | [GLB](../glb/V209.glb) · [Blend](../blend/V209.blend) | [Card player](../src/v209.py) | [Sheet](../renders/V209.png) | 17,504 |
| V309 | [GLB](../glb/V309.glb) · [Blend](../blend/V309.blend) | [Tightrope walker](../src/v309.py) | [Sheet](../renders/V309.png) | 16,612 |
| V409 | [GLB](../glb/V409.glb) · [Blend](../blend/V409.blend) | [Pageant master](../src/v409.py) | [Sheet](../renders/V409.png) | 16,470 |

## Drawing choices

**V109** follows the front drawing, with a single cap over his left shoulder, twin straps around the right thigh and the pocket on the left. The harness sits above the branching ink on his back. Five individual hooks sit along each toe. Their extended shape follows the profile.

**V209** keeps the longest plume on the wearer's left as seen from the front. The slant of the brim is fixed across all four views. Eleven coin drops line each half of the brim. The curls stop above the two blue eyes on the cropped jacket.

**V309** has the loose ends of the head wrap over the right shoulder and a pale wrapped knot at the crown. The cream apron falls to his left in front. A shorter striped panel and its tassels fall on his right. The jacket is cut high in back to show the narrow central strap. Long stripes are part of the tights surface.

**V409** wears the mantle on his right shoulder. I lifted the jaunty cap and moved the top of the mantle to clear an ear and a sleeve during neutral fitting. The breeches gather into narrow bands over pale stockings. The cape opens to show a patterned return along its outer edge.

## Rest fit

The GLBs passed the unit-square UV check and have nonzero area for each triangle in UV and object space. No intersections were found across 36 listed pairs or among nonadjacent triangles on eight selected shells per character. These checks exclude the intentional joins of trim, embroidery and equipment with their supporting surfaces. The four-view sheets are 2120 × 840. These are static studies.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_elf_men.py
```
