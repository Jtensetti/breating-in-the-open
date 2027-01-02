# Orrek’s Throat workers

These static studies use the Hornfolk adult face and curved, ringed horn roots. Each outfit has a different stance, shoulder width, arm cut and hairstyle. The arm and leg surfaces have support loops above and below each elbow and knee.

| Plate and four views | Height | Triangles | Cut and drawing choices |
| --- | ---: | ---: | --- |
| [V105](../../veyr-wardrobe/plates/V105.md) · [render](../renders/V105.png) | 1.7841 m | 13,912 | The front drawing puts the tan case opposite the silver forearm. The profile and motion brief require them on the same side, so both are on the wearer's left. The other pocket is dark brown. A helical spring sits between each raised heel and its outsole. |
| [V205](../../veyr-wardrobe/plates/V205.md) · [render](../renders/V205.png) | 1.7761 m | 16,018 | The striped fan is fixed behind the left horn. The long hair covers some of the embroidered chevron in the back view. The rope is absent from the reference, so the casting test adds a visible loop to her right hand. |
| [V305](../../veyr-wardrobe/plates/V305.md) · [render](../renders/V305.png) | 1.7010 m | 17,854 | I treated the three paired scallops as three open channels, one across each row. Four overlapping loops show through the rear opening. Both side pockets have open mouths and closed bottoms. The thicker offcut sits in the right pocket. The scraps are test pieces added to show capacity. |

[Rest measurements](horn-shift-checks.json) · [Shared anatomy](../src/horn_shift.py)

Use `src/build.py` for each ID. The 2120 × 840 sheets use two denoised samples and two bounces. To inspect the saved bases from the 3D wardrobe directory, run

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_horn_shift.py -- V105 V205 V305
```

All three GLBs use two opaque materials, UVs in the unit square and no exactly collapsed UV triangles. The named rest pairs had no crossings. Both horns meet the brow on each study. The selected continuous shells had no self-crossings between non-adjacent triangles. These tests exclude attachment seams, overlaps within embroidery and layers intended to sit together such as the cuffs and arms. The simplified fabric and relief retain the large motifs. They omit much of the painted stitch detail.
