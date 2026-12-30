# Guardians of the seed bank and the mushroom beds

The four standing studies use the Cinderweald brow roots, white cheek markings and swept locks. Each has a separate cut for the arms and legs, with continuous support rings around the wrists, elbows, knees and ankles. The leaves at the ends of the antlers have a folded midrib. They are separate from the foliage tucked among the long locks. Positive X is the wearer's left.

| Plate and four views | Height | Triangles | Decisions from the drawings |
| --- | ---: | ---: | --- |
| [V122](../../veyr-wardrobe/plates/V122.md) · [render](../renders/V122.png) | 1.8257 m | 15,746 | The front view fixes the dark utility sleeve on the right. The amber vials hang at knee height on two straps from the hip belt. The long back panels split down the centre. The amber is opaque with a lighter seed motif. |
| [V222](../../veyr-wardrobe/plates/V222.md) · [render](../renders/V222.png) | 1.8057 m | 17,954 | The rear view fixes three descending plaits and a narrow opening below them. The dark fur band closes around each antler root beneath the russet crescent. The blue coat has two gold-edged panels, each cut to follow its own knee. |
| [V322](../../veyr-wardrobe/plates/V322.md) · [render](../renders/V322.png) | 1.8054 m | 17,988 | The front view places the living leaves only on her left branch. The back shows crossed floral straps and a wicker basket. The 24 individual rods, dark interstices, crossed ties and continuous lower binding identify the construction from behind. A cream apron covers only the front. |
| [V422](../../veyr-wardrobe/plates/V422.md) · [render](../renders/V422.png) | 1.8524 m | 17,928 | The left front is the high side of the hem. Three cream rows show beneath the green folds. Four small metal settings on the raised edge stand in for dew. The larger gold and leaf motifs use coloured cloth. The back keeps the long train and the hair falls behind both antlers. |

## Base checks

[Fit measurements](horn-seeds-checks.json) · [Shared anatomy and tailoring](../src/horn_seeds.py)

The four-view sheets use native 2120 × 840 studio framing with two denoised Cycles samples and two bounces. Build the IDs separately with `src/build.py` from the 3D wardrobe directory. To repeat the checks on the saved studies, run

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_horn_seeds.py -- V122 V222 V322 V422
```

These are static studies. The measurements cover the saved GLBs' triangle counts, material counts, UV range and collapsed UV triangles. The Blender checks compare the antler roots with the brow, test the listed rest pairs and inspect selected shells for crossings between non-adjacent triangles. They exclude sewn seams, individual overlapping locks and the places where embroidery meets cloth. The drawings have more fine colour and stitch detail than the meshes.
