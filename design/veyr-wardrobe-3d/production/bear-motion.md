# Bearfolk at work

[Static studies and view choices](bear-men.md) · [Rig generator](../src/finish_bear.py) · [Motion checks](../src/check_bear_actions.py) · [Recorded measurements](bear-actions.json)

Each GLB has five clips and uses metres. The feet move in place. The hips carry the 90° turn. The two opaque materials separate the hardware from the other surfaces. All four exports have UVs within the unit square and no triangles with zero UV area. The near models retain small raised hems and trims. No distant levels of detail are included.

| Plate and GLB | Triangles | Joints | Exported vertices | Action | Pose samples |
| --- | ---: | ---: | ---: | --- | --- |
| [812](../rigged/812.glb) | 13,602 | 43 | 15,592 | `action_812_runoff` | [Sheet](poses/812.png) · [Checks](poses/812.json) |
| [822](../rigged/822.glb) | 17,604 | 47 | 20,640 | `action_822_watch` | [Sheet](poses/822.png) · [Checks](poses/822.json) |
| [832](../rigged/832.glb) | 15,538 | 44 | 17,659 | `action_832_strike` | [Sheet](poses/832.png) · [Checks](poses/832.json) |
| [842](../rigged/842.glb) | 15,604 | 45 | 16,414 | `action_842_lever` | [Sheet](poses/842.png) · [Checks](poses/842.json) |

## What changes in motion

- **812** carries the cases a little lower. The side seams rise over the flaps as the hem swings forward. During the two-step action, four routes from the shoulders across the front and back of the cape descend at every sampled point. Vertical rays from the three tips miss the map cases throughout. These are geometry checks, without a fluid simulation or a crosswind.
- **822** has slimmer cuffs beneath the two straps, additional room at the hem and a shorter running stride. The watchman turns from −46.65° to +57.18°, measured across the ear roots. The fleece gives under the jaw on the turning side. The ears and tassel stay clear of the collar.
- **832** has more room at the lower apron and less fabric bunched under it. A first run sheet showed the trousers breaking through a side return. The revised trousers clear the apron, returns and closures in every sampled frame. The apron centre stays within 3 mm of the hip centre during the strike. The maximum separation of the lacing vertices from the sleeve varies by less than 0.1 mm. A hammer head represented by a 75 mm radius sphere 290 mm along the `GripR` bone axis clears the other paw by about 0.788 m at the nearest sample.
- **842** reaches with the left hand while the right shoulder carries the mantle. The `GripL` socket reaches 2.368 m, about 174 mm above the head. It ends the downward stroke 72 mm above the hip at frame 48. The left sleeve clears the knot and both sash ends throughout the action. The closest approach of the elbow joint to them is about 329 mm.

The hammer and the lock mechanism belong to the work site. The Bearfolk armature extras set `motion_owner` to `baked` on all four figures. The `tool_slot` value selects `GripR` on 832 and `GripL` on 842. Both socket bones are present on every figure. The asset checks use a hammer proxy and a measured hand path. Contact with actual game tools and the lock pivot remains untested. The clips bake the ears, tail, fabric and attachments into bones. The exported models contain no live wind, cloth solver, wetness, chemical response or impact sound. Do not apply a second live simulation to a chain while its baked motion owns the pose.

## Verification

Blender 5.3.1 re-imported the exported GLBs. The motion check evaluated all 227 integer frames per character across the five clips, counting each clip's first and last frames. It found zero triangle crossings across the ten selected underlayer pairs. The action probes covered the 65 frames of each work clip. The separate pose check samples named gear pairs at every second frame and includes the rendered frame of each clip. Each sheet shows idle, walk, run, turn and three views of the work pose at frame 32.

The four revised sheets were reviewed after re-import. The sampled views have no obvious tears, clipping or anatomical faults. The earlier breakthrough at the side of the apron on 832 is absent in the revised running pose.

All four GLBs passed the Python rig validator and Godot 4.8 headless smoke check. These tests cover the named contacts and sampled poses. They do not measure foot sliding against a game controller, interpolated contact between frames or all possible garment intersections.

Run from the wardrobe 3D directory with the four base studies present.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bear.py -- 812 822 832 842
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bear_actions.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_export.py -- 812 822 832 842
python3 src/validate_rig.py rigged/812.glb rigged/822.glb rigged/832.glb rigged/842.glb
bear_check_dir="$(mktemp -d)"
cp rigged/812.glb rigged/822.glb rigged/832.glb rigged/842.glb "$bear_check_dir/"
godot --headless --script "$PWD/rig_smoke.gd" -- "$bear_check_dir"
```
