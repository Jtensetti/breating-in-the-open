# Cloud Orchard · Four children in motion

[Neutral fittings](orchard-children.md) · [Rig and action source](../src/finish_glade_young.py) · [Export review](../src/review_glade_young.py)

The motion copies use the children's own portraits, garment cuts and limb dimensions. The uninterrupted sleeve and palm patterns on 313, 323 and 343, the joined trouser patterns on 313 and 323 and the festival sleeves on 333 keep their support rings. The close models use one dyed material, one for hardware and one two-sided material for all four wings. I sampled each original wing surface at 19 stations with four cells across each chord. A 256 × 1024 embedded image supplies the amber veins and varying transparency.

The two membrane roots at each shoulder attach separately to the chest. Each wing has a middle and tip joint, and each antenna has a second joint at the curl. The idle has a short flick, with the smaller vanes trailing by about two frames. The hems have eight links around the waist and a lower hinge on each link. The keepers, hair, sash and shoulder flap use additional baked movement.

| Plate | Neutral triangles | Motion triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [313 · On Frosty Ground](../rigged/313.glb) | 84,642 | 17,766 | 26,029 | 57 | 55 | [Poses](poses/313.png) · [Contacts](poses/313.json) |
| [323 · Along the Herding Path](../rigged/323.glb) | 60,326 | 17,840 | 22,165 | 55 | 39 | [Poses](poses/323.png) · [Contacts](poses/323.json) |
| [333 · On the Way to the Harvest Festival](../rigged/333.glb) | 84,904 | 17,821 | 24,804 | 55 | 42 | [Poses](poses/333.png) · [Contacts](poses/333.json) |
| [343 · First Spring Rain](../rigged/343.glb) | 80,624 | 17,822 | 22,986 | 57 | 43 | [Poses](poses/343.png) · [Contacts](poses/343.json) |

## Fitting decisions

- **[313](../../veyr-wardrobe/plates/313.md)**. The drawing shows two mittens hanging from chest ties. The separate proposal would route one keeper through both sleeves. I traced this as two wrist, elbow and shoulder paths with a bridge between the shoulders. That path measures 951.87 mm between wrists before allowance for slack. The visible ties follow the illustration. In `action_313_wear_mittens` the left cuff moves below the fingers, rises over the hand and then the right cuff follows. I opened the knitted tops, deepened the mittens and moved their thumb inserts out after the thumb and cord caught the fingers. At frame 59 the cuff origins were 10.64 mm from the wrist joints. The nearest sampled finger vertices were 7.84 and 8.98 mm from the mitten shells. The gesture is staged as a wardrobe fitting with animated ties. No cloth tension or second set of cords is simulated.
- **[323](../../veyr-wardrobe/plates/323.md)**. Both wing pairs fold close in `action_323_saddle_fold`. The legs bend apart as the rider lowers into the seat. The hips dropped 130.98 mm from the thigh reference height. The outer reach of the embroidery grew from 179.28 to 328.11 mm in hip coordinates. Both wing slots followed the chest within 0.01 mm. The action assumes a saddle between the thighs. The checks cover the garment, wings and limbs without a horse or saddle mesh.
- **[333](../../veyr-wardrobe/plates/333.md)**. I kept the pictured three fasteners on either side of the jacket. In `action_333_touch_clasps` the arms approach the lowest pair from outside the flaring edge. The shoulders stay level, with the wings outstretched behind. At frame 36 the closest tested points on the two buttons came within 1.21 mm and 2.12 mm of their respective hands. I moved the hand paths forward after they caught the jacket en route. The clips show the reach, with no mechanism to unfasten the buttons.
- **[343](../../veyr-wardrobe/plates/343.md)**. The blue shoulder flap stays on the child's right. The yellow hood remains down in `action_343_spring_hop`. The boots rise about 170 mm from the crouch. The closest sampled wing vertex stayed 47.34 mm from the hood during the action. All four root centres stayed within 0.34 mm of the slot fittings. The hood also cleared the slot pieces.

## Checks and limits

I reimported all four exports in Blender 5.3.1 and examined 227 keyed frames at 30 Hz for each. The 179 listed pairs had zero crossing frames after revision, including all six pairs of membranes on every figure. The first review revealed a knee through the riding coat, a trouser patch through the rain skirt and hidden stocking contacts against the underside of the petticoat. The teal sash on the raincoat also disappeared in places at the back. I moved it outside the flaring skirt. I raised the riding panels, increased the ease under the flaring hems, removed the petticoat's underside cap and checked the trousers and stockings against their outer layers. I also redrew the winter lining with regular rings at the hem after the original long triangles showed through the coat. The changed coat flare caught the winter mittens in the run, so I swung them farther forward. The smaller vanes originally brushed the long wings during the run, so I gave them more clearance behind the long pair without moving the pivots. No vertex dropped below the −0.1 mm floor tolerance. Every opaque primitive carries vertex colour. All primitives have UV coordinates with nonzero area for each triangle.

The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks all passed. The checked copies matched the files in the wardrobe. All four wings and both antenna chains contain moving joints. The roots stay fixed relative to the chest during the ordinary turn and mitten fitting. A separate headless Godot check found four two-sided alpha cards per figure in depth pre-pass mode. Alpha samples ranged from 0.196 to 0.961. That checks the imported materials only. Dark-background sorting in a rendered Godot scene remains unverified.

I inspected the seven views for each figure. The first four show the idle, walk, run and turn. The last three show the plate action from the front, side and back. The riding skirt now flares over both knees, and the flower cuffs reach the lower jacket fasteners without slipping into the body. The raincoat sash stays visible around the back in the hop. The lining no longer shows through the front or back of the winter coat, and both hands sit inside the mittens. I found no obvious tearing, clipping or anatomical faults in those views.

The pose sheets precede the addition of the weighted toe joints. The boots carry the new toes rigidly with the feet in these five clips. I checked the paired exports and found identical triangle indices, positions, normals, UVs, colours and previous keyed values. The maximum difference between the combined toe and foot weights and the previous foot weights was below 0.00000006. At each sampled key the toe's local transform times its inverse bind matrix matched the foot's inverse bind matrix within 0.0000004 per component. Each toe influences between 65 and 203 vertices. I reran the frame, validator and Godot checks with the toes.

The numerical checks use the listed pairs and selected vertex-to-triangle distances. They do not cover every overlap, subframe, terrain contact or foot slide. The close models use simplified ornament and geometry. Lower detail meshes, full texture bakes, live wind, chemistry and audio remain separate work.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_glade_young.py -- 313 323 333 343
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_glade_young.py -- 313 323 333 343
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 313 323 333 343
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
