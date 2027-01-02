# Shadowfolk women in motion

[Construction](../src/shadow_lantern.py) · [Pattern and GLB measurements](shadow-lantern-checks.json)

All three women have continuous sleeves and leg surfaces, separate folded hems and short, ridged porcelain masks. V104 carries silver receivers over her ears. V204 leaves space below the tilted brim for strings of pearls. V404 wears a high standing collar behind her jaw.

| Drawing and poses | Drawing choices |
| --- | --- |
| [V104](../../veyr-wardrobe/plates/V104.md) · [poses](poses/V104.png) | The overlapping panels and front wrap conceal different amounts of the cerise dress in the drawing. I kept the narrow dark fastener strip opaque and set both smoky panels and puffed sleeves to 36% alpha. The two back seams remain opaque for visibility. |
| [V204](../../veyr-wardrobe/plates/V204.md) · [poses](poses/V204.png) | I followed the tilted front view of the brim and cut an opening above the knee, retaining a narrow velvet overlap at the waist. The rear sun marks the upper vent. Both red boots have a metal buckle. The gold flowers are simplified raised strokes. |
| [V404](../../veyr-wardrobe/plates/V404.md) · [poses](poses/V404.png) | The back view places the falls on the opposite side to the front reading. I followed the front, with gold waves on the wearer’s right trouser leg and three flounces falling towards the left. The collar is lower at centre front for the head turn. |

Each [motion pattern](../src/lantern_v104.py) uses a private module with the prefix `lantern_`. The [rig builder](../src/finish_shadow_lantern.py) reconstructs the shapes in memory and fits them for movement. It leaves the standing studies untouched. Run the following check from the 3D wardrobe directory after exporting the rigs.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_shadow_lantern.py -- V104 V204 V404
```

The check reconstructs the private patterns before motion fitting for named contact and self-intersection tests. It counts triangles and materials in the GLBs and checks UV coordinates and areas. It treats the raised trims and the garments they attach to as intentional contact. The two dark lenses meet each mask. The metal uses a separate material from the dyed surfaces and V104 adds a third slot for the translucent shell. Alpha sorting still depends on the renderer.
