# Hornfolk in the snow and at the theatre

[Pattern helpers](../src/horn_snow.py) · [Rest fit](horn-snow-checks.json) · [Fit checker](../src/check_horn_snow.py)

Each static study uses the adult Orrek’s Throat face, separate curled horns and continuous elbow, knee and wrist rings. All measurements use the metre scale of the exported mesh including footwear and headdress. Positive X is the wearer’s left in the editable files.

| Drawing and four views | Height | Triangles | Cut and view choices |
| --- | ---: | ---: | --- |
| [V120](../../veyr-wardrobe/plates/V120.md) · [render](../renders/V120.png) | 1.7944 m | 16,950 | The front view sets the direction of the zip, the location of the flap pocket on the wearer’s left and the light patch at her right shoulder. Three angular flaps overlap on each side. A complete inner cape wraps the flanks, independently of the points. The rolled collar has a separate orange return. |
| [V220](../../veyr-wardrobe/plates/V220.md) · [render](../renders/V220.png) | 1.8802 m | 16,170 | The crown points back in profile with the white band below the horn roots. The curved tails end higher in front and behind than at either side. Each knee seam is one red cord, continuous down to the outside point of the boot binding. |
| [V320](../../veyr-wardrobe/plates/V320.md) · [render](../renders/V320.png) | 1.7408 m | 16,394 | The profiles show conflicting openings. The front and the motion brief specify one opening on the wearer’s left. The folds above it connect through a narrow sewn strip. The opposite side stays whole. The two ivory points and red skirt meet under one broad diamond sash. |
| [V420](../../veyr-wardrobe/plates/V420.md) · [render](../renders/V420.png) | 1.8085 m | 17,668 | The front keeps a narrow dark suit, crossed sash and a rose on the right. Each half of the back carries five overlapping scalloped tiers over an inner support. Both sides start under the sash. The train stops above floor level to reserve space for walking. |

## Reproduction and limits

Run from the 3D wardrobe directory. These renders used the standard four-view framing at 2120 × 840 with three denoised samples and two bounces.

```sh
for plate in V120 V220 V320 V420
do
    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/build.py -- "$plate" final
done
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_horn_snow.py -- V120 V220 V320 V420
```

All four GLBs had two materials, UVs inside the unit square and no exactly collapsed UV triangles. The named checks found both horns seated against the head, clearances for the listed pairs and no crossings between nonadjacent triangles on the tested shells. The overlap of multiple layers, trim, scalp locks and attachment seams is intentional. Small stitches, individual curls, fleece and the brass rose use simplified relief. The studies are static. Animation and the bench, snow and theatre reviews use separate files.
