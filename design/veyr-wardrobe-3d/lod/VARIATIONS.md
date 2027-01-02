# The final 88 distance pairs

[All plates](README.md) · [Retained motion viewer](MOTION-PREVIEW.md) · [Production inventory](../production/quality-status.json)

[V112](V112.md) and [V113](V113.md) have individual builders. The other 86 variations share the reduction and measurement tools below. Every variation starts from its own approved GLB, weights, contact list and five clips. Existing 40 m and 120 m pairs stay in place, including the earlier V121.

## How the cuts differ

The [geometry builder](../src/wardrobe_fit.py) checks the source digest, welds corners inside each named section and passes shape priorities, skin weights and section IDs to the [edge reducer](../src/wardrobe_reduce.cpp). These priorities reserve triangles for each character's main features. Individual offsets separate cloth and body layers. The exporter groups faces by material, copies animation channels and preserves section IDs for testing.

- [V303](V303.md) has an explicit flared lining, twenty vertical bands and six horizontal courses at 120 m. They share the original eight gore chains and their hems.
- [V323](V323.md) has a tail opening with a twelve-sided rim and new supports between the skate blades and the soles.
- [V325](V325.md) keeps the twelve cloth strips independently addressable. The standalone preview maps the numbered strip bones by their actual names.
- V119, V303, V311, V319, V411 and V419 have refitted texture coordinates for sixteen wing panels in the far cuts. The builder checks orientation and coverage on both sides. The embedded membrane images, vertex positions and weights are unchanged by this UV correction.
- [V113's optional lift preview](../production/refinement/V113-lift/README.md) gives the gloves clearance during the crouch. It changes the rail's depth, so the original embedded animation remains available at every distance.

## Rebuild and inspect

Use a disposable full checkout from the wardrobe 3D directory. The builder writes to the two LOD folders. These commands require a C++17 compiler, Python with NumPy and Pillow, Blender 5.3.1 and Godot 4.8. Start with a fresh output directory to avoid reusing probes from older test definitions.

```bash
set -eu
d=$(mktemp -d)
g++ -std=c++17 -O3 -shared -fPIC src/wardrobe_reduce.cpp -o "$d/reduce.so"
g++ -std=c++17 -O3 -shared -fPIC src/wardrobe_raster.cpp -o "$d/raster.so"
ids=$(python3 -c 'import sys; sys.path.insert(0,"src"); from wardrobe_fit import DETAILS; print(" ".join("V"+str(k) for k in DETAILS))')
python3 src/wardrobe_fit.py "$d/reduce.so" $ids
blender -b -t 1 --python-exit-code 1 -P src/wardrobe_probe.py -- "$d" $ids
python3 src/wardrobe_review.py "$d/raster.so" "$d" $ids
python3 src/wardrobe_accept.py "$d" $ids
```

For a single plate, set `ids=V303` after the list command. The probe produces per-tier JSON and mesh samples. The review produces a combined contact and silhouette file and JPG. Acceptance produces a separate validation file. Compare the output with the linked evidence on the plate page before replacing an acceptance record. For any changed GLB, rerun the motion viewer test and rebuild the material bindings.

## What the tests measure

For the 86 variations, the [Blender probe](../src/wardrobe_probe.py) evaluated 227 integer frames per tier. It used the corresponding contact register for the source and recomputed triangle intersections for both exported cuts. Each distance covered 427,412 named pair comparisons across 19,522 poses, with zero intersections in these lists. Some lists include fixed scene objects. They do not cover every surface or time between samples.

The [silhouette review](../src/wardrobe_review.py) compares filled geometry from four sides at the projected scale of a 1080-pixel-high image with a 37° vertical field of view. There were 2,476 comparisons per tier. The average of the 86 per-character means was 98.15% at 40 m and 91.74% at 120 m. V314 had the lowest far mean at 85.1%. Thin feathers, crests and equipment can disappear at that scale. The enlarged sheets show flat triangle colours, treating transparent surfaces as filled. They are useful for checking the fit. Use the actual GLBs to inspect embroidery, transparency and shading.

The [engine and rig checks](../src/wardrobe_accept.py) compare the joint names and all animation samples, inspect weights and UV areas, load both cuts and exercise sixteen changes of distance. The [six active performances](MOTION-PREVIEW.md) use the separate Motion 03 rig. Live collision, target-device performance and final artwork have their own acceptance criteria.
