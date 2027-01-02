# Three Knytling men

[Pattern helpers](../src/knyt_men.py) · [Fit checks](../src/check_knyt_men.py) · [Results](knyt-men-checks.json)

The men share the metre scale of the V110 pattern. The skull profile uses the same lifted corners of the mouth as the harbour men. The eyes, brow widths, crown markings and relative head widths vary by plate. Each hand has three spread fingers and a thumb. The tail has one continuous sweep with closely spaced rings along its tightening spiral. The coat hem folds back up inside the jacket at the tail opening.

| Plate | Static model | Source | Views | Triangles |
| --- | --- | --- | --- | ---: |
| V210 | [GLB](../glb/V210.glb) · [Blend](../blend/V210.blend) | [Bellman](../src/v210.py) | [Sheet](../renders/V210.png) | 17,914 |
| V310 | [GLB](../glb/V310.glb) · [Blend](../blend/V310.blend) | [Button caster](../src/v310.py) | [Sheet](../renders/V310.png) | 17,774 |
| V410 | [GLB](../glb/V410.glb) · [Blend](../blend/V410.blend) | [Customs clerk](../src/v410.py) | [Sheet](../renders/V410.png) | 17,916 |

## Drawing choices

**V210** uses the front view's diagonal shearling wrap over a separate waist belt and a short coat cut high over the tail. The first fitting exposed gathered trousers through the coat sides. I widened the coat, narrowed the top of the breeches and moved the lining inward. The boot profiles show different numbers of bells. I chose five on each leg in staggered positions, each with a separate hanger. The rust-coloured cap has tapered clumps of fur, two embroidered earflaps and two tassels.

**V310** displays all six cream samples from the front view. Reading upward, their raised details are four dots, a ring of studs, a lozenge, an eight-petal flower, two leaves and a five-petal flower. The rear opening follows the high V in the back view. The birds share one pointed apron in front. The sleeves carry smaller flowers over the cream gathers. I fitted the motifs to the curved garment surfaces after the first side views showed gaps.

**V410** follows the right-hand knot from the front view and the single long fall from the back. A short return shows the fabric at the front. The longer end hangs past the stockings and carries a separate fringe. The plume is on the wearer's left, opposite the sash. I kept the narrow gold spectacle rims visible in profile and left the centres open. Four waist folds, a dark gathered hat, gilt coat buttons and a gold tail cuff distinguish the clerk.

## Static checks

The three neutral exports use two opaque materials, one for dyed surfaces and one for hardware. The exported triangles had nonzero area in model and UV space. All UV coordinates were within the unit square. The fit checks found no intersections of the selected pairs and no crossings between nonadjacent triangles on the tested jacket bodies, sleeves, legs, shoes or tails. Applied decoration, the inside of a cuff, and attachment points can overlap their support. High-frequency embroidery and fur strands are simplified into raised shapes and vertex colours at this budget.

Run the checker from the wardrobe 3D directory. Supplying individual plates prints the measurements without replacing the full report.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_knyt_men.py
```
