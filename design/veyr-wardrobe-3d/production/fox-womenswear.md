# Salt Hoof · four Foxfolk women

[Register](index.md) · [Pattern](../src/fox_womenswear.py) · [Fit checks](../src/check_fox_womenswear.py) · [Finishing](../FINISHING.md)

These notes cover the static bases in `blend/` and `glb/`. Directions refer to the wearer. The folded sleeves and trunk share a single shell. A second continuous shell joins both legs at the seat. The brush, rigid guards, fasteners and hanging panels have separate named sections.

| Plate and drawing | Four views | Triangles | Choices and revisions |
| --- | --- | ---: | --- |
| [S107 · The Night Courier](../../veyr-wardrobe/plates/S107.md) | [Skeld Watch](../renders/S107.png) | 15,950 | Follow the rear view for the cyan Y. The hip cases overlap in profile, so I chose three per side, each with a separate flap and catch. Keep the receiver on the left ear and the notch on the right. Tuck the low hair inside the collar. |
| [V107 · The Shortcut through the Tunnel](../../veyr-wardrobe/plates/V107.md) | [Skeld Watch](../renders/V107.png) | 17,350 | Use the front view to put the silver elbow guard on the right and the ribbed dark guard on the left. Keep the three orange hinges visible between the twelve separate pleats. The first cut touched the hands and brush. I widened the reach and raised the hinge plates. |
| [V307 · The Memory Weaver at Her Loom](../../veyr-wardrobe/plates/V307.md) | [Hearthbound](../renders/V307.png) | 17,166 | Let the white lock fall to the right, with a notch in the left ear. Follow the catalogue's rear-view correction. One ring of the flowered panel sits behind the right hip. I widened the top, narrowed the hanging end and allowed more room for the wrist. The longer coat tails and shorter scalloped layer share a rear opening. |
| [V407 · Host of the Winter Regatta](../../veyr-wardrobe/plates/V407.md) | [Merefolk](../renders/V407.png) | 17,676 | Carry the upper wrap over the left shoulder and bias the second diagonal towards the right hip. The pale underskirt parts behind the brush. Gold covers the full soles and low welts. Simplifying the fan piping and removing two outer sprigs brought the first 18,188-triangle cut below budget. |

## Base checks

Run from the 3D directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_womenswear.py -- S107 V107 V307 V407
```

With Blender 5.3.1 all eight principal shells were connected, with manifold edges and zero nonadjacent self-crossings. Every mesh had an active UV layer. All 39 selected neutral pairs returned zero intersecting triangles. I also read the exported GLBs separately. Each had two materials, UVs and vertex colours on every primitive and the same triangle count as its Blender base. The four-view sheets use the studio framing with six Cycles samples and two bounces.

I reviewed the proofs and all four final sheets from front, back and both sides. The cyan Y remains readable from behind. S107's shoulder plates meet the dark sleeves with stepped inner edges. V107's three orange bridges clear the top of the brush. The V307 rear ring peeks around the right hip. On V407 the flared fan and pointed hem retain their profiles after the reduction. Check the narrow gap between the raised shoulder wrap and the fan when adding arm motion.

## Motion checks still needed

The brush cleared the selected surfaces on each plate at rigid X rotations from 0° through 20° in 4° steps. The probe leaves the neighbours stationary. It cannot establish clearance during a stride, twist or seated pose.

- **S107** · Parent all six cases to the belt for the sharp turn. Check the rear pair through a lateral tail swing. The cyan strip uses vertex colour. Test emission and visibility under low light separately.
- **V107** · Open the pleats as the stride lengthens. Each boot has a separate group of eight studs. The stored tips sit 3.98 mm above the floor. A 16 mm downward offset puts them 12.02 mm below the plane. Raise the foot before extending them and check the new contact height on a banked turn.
- **V307** · Part the coat tails around a seat, swing the apron from its rings and alternate the bare paws between treadles. Check the four toes per foot and the brush against the actual furniture. The lower edges of the leggings meet the paws unevenly at the back.
- **V407** · A rigid yaw probe of the guard hair, ears and muzzle against the fixed fan found no crossings from −65° to +65° at 5° intervals. Check the full backward glance with shoulder motion, then lift a heel to show the gold sole. Check the fur border against the brush while turning.
