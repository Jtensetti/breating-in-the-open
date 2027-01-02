# Forest guardians of the Cinderweald

The four studies use the adult Hornfolk face with narrower cheeks, a branching white cheek marking and paired brow roots. Each fork carries small folded leaves. The sleeves and legs use continuous rings above and below the elbows and knees. These files are static. The working poses and secondary motion belong to separate rigged exports.

| Reference and four views | Height | Triangles | Choice for the cut |
| --- | ---: | ---: | --- |
| [V117](../../veyr-wardrobe/plates/V117.md) · [render](../renders/V117.png) | 1.8466 m | 16,390 | The front view fixes the silver relief on the wearer's right arm and the field case on her left hip. The pale shoulder seams repeat on the back of the waistcoat. The sensor is a temporary fitting tool and stays outside the base. |
| [V217](../../veyr-wardrobe/plates/V217.md) · [render](../renders/V217.png) | 1.8069 m | 16,172 | The drawing shows a rounded hat. Its rolled inner lip keeps the rounded outline and leaves the crown open above both antler roots. A red knot anchors two long ends behind the locks. The sunflowers sit on the outer shoulders and the floral stripes run outside the legs. |
| [V317](../../veyr-wardrobe/plates/V317.md) · [render](../renders/V317.png) | 1.7759 m | 17,960 | Both deep side folds are separate from the fluted wool skirt. The left one opens towards the bed. The right retains its shape. The rust front, stitching, fasteners, ties and heavy central plait are separate parts. |
| [V417](../../veyr-wardrobe/plates/V417.md) · [render](../renders/V417.png) | 1.8297 m | 17,716 | The front view places the extra ridges and longer waves on her right. The back view fixes the tree on the spine. The antlers carry living leaves. The 33 enamel copies around the hem have rigid settings grouped in 11 sections. |

## Base checks

[Fit measurements](horn-garden-checks.json) · [Shared anatomy and pattern helpers](../src/horn_garden.py)

Build each ID with `src/build.py` from the 3D wardrobe directory. The four-view sheets here used the studio framing with three to six Cycles samples, denoising and two bounces. Run the following to repeat the geometry checks.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_horn_garden.py -- V117 V217 V317 V417
```

All four static GLBs had two opaque materials, UV coordinates in the unit square and no exactly collapsed UV triangles. The Blender checks counted root contacts against both sides of the brow. The selected rest pairs showed no intersections, and the listed continuous shells had no self-crossings between non-adjacent triangles. These checks exclude attachment seams, overlaps within embroidery and interpenetration between overlapping layers such as hair locks. The renders use simplified folds, braids, colour and relief. They do not address live cloth or lighting changes.
