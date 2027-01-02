# Four Hornfolk men

The bases use a human face, low ears and heavy coiled horns. Each horn has one tapering skin with alternating raised ridges. Elbows and knees have continuous rings above and below each bend. The vest on V113 includes the exposed neckline. The other three torsos use the skin surface between layers. Wrist, knee and shoe details stay separate where the plates need hard pivots or raised trim. These files are static. Motion tests belong to the separate rigged exports.

| Reference and four views | Height | Triangles | Materials | Choice for the cut |
|---|---:|---:|---:|---|
| [V113](../../veyr-wardrobe/plates/V113.md) · [render](../renders/V113.png) | 1.9151 m | 16,242 | 2 | The diagonal stripes read differently in the rear view. I kept two continuous pale bands rising toward the wearer's left, with a dark right pocket and a brown left pocket. The outer bearing stack and each hand turn about the same wrist axis. |
| [V213](../../veyr-wardrobe/plates/V213.md) · [render](../renders/V213.png) | 1.9592 m | 17,584 | 2 | The plume is on his left. The wider front brim curls above the horn roots. I kept the rear crossing disc clear of the long curls, both braces continuous over the shoulders, and paired red birds sewn to the seat pockets. |
| [V313](../../veyr-wardrobe/plates/V313.md) · [render](../renders/V313.png) | 1.8867 m | 17,578 | 1 | The jacket opens at the chest. The sash grips are even in height as seen from the front. I used the two tips of the front apron and one full sheet around the rear instead of extending the apron through the gathers. Both feet are bare below their crossed bindings. |
| [V413](../../veyr-wardrobe/plates/V413.md) · [render](../renders/V413.png) | 1.8098 m | 17,758 | 2 | Front and back suggest two sunbursts. I used one detachable gold pin with an opal face in front and a small rear fastening. A single wine-red fan spans the right shoulder. The long ivory front fall and short rear folds are separate from the pin and hip wrap. |

## Base checks

Run the following from the wardrobe 3D directory after building the four assets.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_horn_men.py -- V113 V213 V313 V413
```

The check reads the saved Blender geometry for selected contacts, nonadjacent self-intersections and the V113 bearing centres. It reads the static GLBs for the triangle count, material count, bounds of UV0 and exact UV triangle collapse. Deliberate overlaps at roots, garment attachments and embroidery are outside the contact list. UV area tests do not establish equal texel density. The colour and relief approximate the drawings with simplified stitches, curls, skin marks and metallic fittings. There are no texture maps, simulated strands or live fabric in these assets.
