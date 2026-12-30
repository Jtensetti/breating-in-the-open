# Salt Hoof variations · four Foxfolk men

[Register](index.md) · [Sleeve construction](../src/fox_tailoring.py) · [Fit checks](../src/check_fox_variations.py) · [Finishing](../FINISHING.md)

These notes concern the static base files in `blend/` and `glb/`. The two opaque material slots distinguish dyed surfaces and hardware. Colour is stored on the corners of faces. The arms are continuous with the trunk and the legs share a seat. The models use shaped tufts, raised embroidery and simplified folds. The render sheets show the neutral position only.

| Plate and drawing | Four views | Triangles | Choice from the views |
| --- | --- | ---: | --- |
| [V115 · Snowdrift Driver](../../veyr-wardrobe/plates/V115.md) | [Skeld Watch](../renders/V115.png) | 15,668 | The driver's left side carries the pink sleeve and chest pocket. The opposite thigh carries the second pouch. The diagonal flap crosses the chest towards the left shoulder. The hood is down and the hem has a small rear notch. |
| [V215 · Head Coachman](../../veyr-wardrobe/plates/V215.md) | [Stormkin](../renders/V215.png) | 17,582 | The rear view determines the cut. The black waistcoat stops at the belt. The maroon points belong to the breeches and leave space for the brush. The braces cross above the points. |
| [V315 · Banquet Speaker](../../veyr-wardrobe/plates/V315.md) | [Hearthbound](../renders/V315.png) | 17,720 | The front view sets two chains and medallions. One fringed, pointed linen apron sits under the belt. The claret skirts open wider at the back than the drawing after the first cut met the brush. |
| [V415 · Gaming House’s Youngest Partner](../../veyr-wardrobe/plates/V415.md) | [Merefolk](../renders/V415.png) | 16,604 | Follow the front view for the single gold purse on the wearer's left. The gathered folds on his right drop farther. Pale turned edges flank the high rear opening. The cream sleeve inserts and crossed calf ribbons are separate from the gold accents. |

## Base checks

Run in the 3D directory.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_variations.py
```

On Blender 5.3.1 the four torso and four trouser shells each formed one connected component with manifold edges. No nonadjacent triangle intersections were found on those eight shells. All meshes had active UV layers. The 21 selected neutral garment pairs returned zero intersecting triangle pairs. The eight principal shells, active UV layers, triangle limit and selected neutral pairs determine the result. The command also prints exploratory rotation samples. It does not measure texture distortion or exhaustively test all decorations.

I also inspected the four static GLB buffers separately. Their triangle and material counts matched the Blender measurements. All 125 mesh primitives carried positions, normals, vertex colours and finite UVs in the unit square. No triangle had exactly zero area in 3D or UV space.

I reviewed the four neutral sheets from the front, back and both sides. The V115 lower knee straps disappear into parts of the trouser folds and the pink inserts have stepped edges. The V215 riding points stand away from the backs of the thighs. The V315 apron has a slightly uneven belt seam and the upper portions of the chains enter the shirt. On V415 the long throat tufts overlap the collar. Refit those details during finishing. The crossed ribbons are visible on both calves after the stocking adjustment.

## Motion notes for finishing

The following measurements come from rigid rotations of isolated pieces with stationary neighbours. Angles use the Blender axes. The parent of each base is at the floor, with positive Y towards the back. A count of zero can also occur after an object has passed through a surface. Always check the intermediate frames during rig review.

- **V115** · I raised the goggles after they touched the brows and added two straps to each knee shield. At shoulder yaw samples of 0° to 60° in 10° steps, the greatest rearward reach of the rigid hood was 256.6 mm at 20°. Use this to place a headrest for the seated rearward glance. Check the pocket on the bent right thigh, the knee shields and the brush under the jacket.
- **V215** · Keep each maroon point anchored to the hips and give its lower edge room to follow the brush. The brush cleared both points at lateral rotations of −18° to +18° in 3° steps. Reach forward for the reins and check the braces over the shoulder seams and the neckerchief against the muzzle.
- **V315** · Both pendants cleared the shirt at +3° pitch about a shared pivot near the collar. At +6° the short and long pendants intersected the shirt or torso in 25 and 81 triangle pairs respectively. Keep the two chains independent and limit the inward swing. Rise from a bench in candlelight, check the medallion highlights and pass the cuffs above two platters. Recheck the apron as the knees straighten.
- **V415** · I narrowed the stockings and refitted the calf ribbons after they disappeared into the legs. The brush cleared both panels from −18° to +18° at 3° intervals. Swinging the purse inward cleared the panels at +9° and reached 23 intersecting triangle pairs by +12°. Turn away from a chair with the chain outside the hip and drive the two gold borders apart as the brush swings.

For all four outfits, each brush cleared its selected targets at six X rotations from 0° to 20° in 4° steps. The probe did not test a seat, headrest, bench, platter or chair. It provides no evidence of working animation, live cloth, game collisions or wind response.

## Motion review of the exported rigs

The [driver](poses/V115.png), [coachman](poses/V215.png), [banquet speaker](poses/V315.png) and [partner](poses/V415.png) have separate animated copies. The sheets were rendered after re-importing the GLBs. I inspected the gait, turn, working poses and a [warm point-light view](poses/V315-candle.png) of the rise. The brush follows seven animated segments. The hem, ear, pendant and purse motions are baked.

For each character the adjacent JSON records 227 sampled frames at 30 fps. There were no intersections in the 22 selected garment pairs across the four outfits. The brush stayed above the ground in every sample. The [furniture checks](poses/tables.json) cover 65 frames each on V115, V315 and V415. These boxes and discs are studio proxies. They do not appear in the deliverable GLBs.

| Plate | Corrections and measurements |
| --- | --- |
| V115 | Lifted the distal brush while seated. Minimum clearance to the floor was 49.16 mm. The hood stayed at least 20.46 mm in front of the headrest plane throughout the glance. |
| V215 | Bound the maroon points to the breeches. Reassigned a gold buckle flourish that shared a mesh with a boot spur and moved away from the belt in the first running poses. The arms extend for reins. No physical reins were attached. |
| V315 | Gathered the linen corners between the outer panels. Kept the boots planted and moved the pelvis forward on the rise. A solid bench crossed the brush. The test bench has a 350 mm opening at the back. The brush stayed at least 103.71 mm above the floor. The nearest sampled paw and sleeve vertices projected over the platters cleared their upper faces by 87.26 and 238.86 mm respectively. Both pendants are visible under the warm lights. |
| V415 | The purse follows a separate pivot and the brocade panels part at the rear. The turn clears the test chair. The shirt and long throat fur still form a very narrow outline against the standing collar. |

Run from the wardrobe studio directory. The measurements describe only these poses, surfaces and prop positions.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_tailoring.py -- V115 V215 V315 V415
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_export.py -- --every-frame --fast V115 V215 V315 V415
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_tables.py
python3 production/register_rig.py V115 V215 V315 V415
```
