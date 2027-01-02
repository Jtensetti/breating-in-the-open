# Salt Hoof · four more Foxfolk women in motion

[Base cuts and drawing choices](fox-womenswear.md) · [Rig builder](../src/finish_fox_womenswear.py) · [Export review](../src/review_fox_womenswear.py)

The builder reads the saved adult bases and adjusts only the animated copies. The shoulders and legs retain the continuous surfaces of the study. Seven segments bend each brush and two move each ear. The turns rotate the hips, with travel left to the controller. The ears, brush, cloth and case motion use baked keys. These exports contain no live cloth solver, wind field, surface chemistry or impact audio.

| Model | Triangles | Joints | Exported vertices | Action | Review |
| --- | ---: | ---: | ---: | --- | --- |
| [S107 · Night Courier](../rigged/S107.glb) | 15,950 | 47 | 17,698 | `action_S107_cutback` | [Sheet](poses/S107.png) · [Contacts](poses/S107.json) |
| [V107 · Tunnel runner](../rigged/V107.glb) | 17,350 | 59 | 20,159 | `action_V107_deploy` | [Sheet](poses/V107.png) · [Contacts](poses/V107.json) |
| [V307 · Memory Weaver](../rigged/V307.glb) | 17,166 | 47 | 19,065 | `action_V307_treadle` | [Sheet](poses/V307.png) · [Contacts](poses/V307.json) |
| [V407 · Regatta host](../rigged/V407.glb) | 17,676 | 46 | 18,620 | `action_V407_glance` | [Sheet](poses/V407.png) · [Contacts](poses/V407.json) |

## Working poses and contacts

- **S107** · The courier cuts through 135° in three cycles. Early tests caught the cases in the rising thighs. I increased the belt radius, flared the cases and gave each front case its own latch. A sampled point on each rear case stayed fixed in hip space to 0.001 mm. The lowest brush vertex moved from approximately 2 to 303 mm to one side. In the dim sheet the Y reads clearly from behind, with separate yellow cases either side of the brush. The cyan piping has a third opaque, emissive material. All other figures use two opaque materials.
- **V107** · Twelve independent pleat pivots flare as the runner banks through an 85° turn. I moved the arm farther out to clear the silk. The studs on each boot deploy as that foot swings. Their tips start 3.978 mm above the sole and finish 12.022 mm below it. I projected all boot and stud vertices onto the local support plane for each action frame. It banks up to 7°. The minimum signed distance was −0.003 mm. Within 0.5 mm of contact there were eight stored frames on each foot and 17 left and 16 right extended frames. The JSON uses world height, so the outside boot can be below world zero on the slope. The tiny points are easiest to see from the side. These results concern a geometric support plane. Friction and grip on ice remain untested.
- **V307** · The seated weaver alternates her bare paws twice over 64 frames. The review uses two 170 × 268 mm treadle surfaces with tops cycling between 27.1 and 90.9 mm. The lowest paw vertex stayed within 0.006 mm of each moving top and the projected paws retained at least 14.84 mm of clearance inside the edges. The 300 × 160 × 46 mm seat at 426 mm top height cleared the moving coat and brush on all 65 action frames. The closest sampled trouser vertex over the seat ranged from 1.76 to 11.49 mm above it. The studio seat and pedals are review props. The JSON leaves the boot field empty because she is barefoot.
- **V407** · The host turns through the spine, chest and neck to look back. She presents the gold left sole by lifting the ankle 223 mm and pitching the boot 67°. The right boot stayed at ground level within 0.001 mm. The ears and muzzle cleared the fan and the brush cleared the fur border. The gold underside reads most clearly in the rear view.

## Corrections and review

The first side views exposed a broken line in the host's fur trim and a patch of cream apron through the weaver's coat. I moved the skirt pivots to the front seams, added ease around the knees, moved the right apron ring on the seated pose and raised the reaching hands. The final sheets show the full border on the moving gold skirt. The woven panel rides high over the knees and stands away from the hem as it swings. Its baked shape is fairly stiff on the seated pose. The brush clears the seat and both long coat points. I inspected the final seven views for each figure and saw no obvious tearing, clipping or anatomical faults.

All 60 selected pairs returned zero intersecting frames, with 10 pairs for S107, 21 for V107, 12 for V307 and 17 for V407. The minimum brush heights above the studio floor were 180.40, 139.49, 65.99 and 119.20 mm respectively. The JSON files preserve the standard garment report. The review script prints the additional action measurements as `FIT` lines.

## Verification

All 25 validator unit tests passed. I ran the Python rig validator and Godot 4.8 headless smoke check on isolated copies of the four files and compared them to the deliverables. All four passed, with three looping clips, a 90° turn and one action per figure. The exported primitives all carry UVs and vertex colours.

The Blender 5.3.1 review imports each exported GLB, checks the named pairs on every integer frame and renders seven poses per figure. Each sheet reads left to right with idle, walk, run, turn and three views of the action at frame 32. The four figures use 227 frame samples apiece, including both endpoints of all five clips. These checks cover named surfaces and sampled poses only. They do not measure foot sliding under a controller, between-frame collisions or behaviour with other props.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_fox_womenswear.py -- S107 V107 V307 V407
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_fox_womenswear.py -- --every-frame --fast S107 V107 V307 V407
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in S107 V107 V307 V407
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
