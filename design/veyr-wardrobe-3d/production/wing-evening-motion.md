# Cloud Orchard · Four evening variations in motion

[Fitted patterns](../src/wing_evening.py) · [Selected contacts](../src/check_wing_evening.py) · [Motion source](../src/finish_wing_evening.py) · [Review source](../src/review_wing_evening.py)

These four rigs use separately drawn motion cuts. The [V119](../src/evening_v119.py), [V219](../src/evening_v219.py), [V319](../src/evening_v319.py) and [V419](../src/evening_v419.py) modules rebuild the outfits from their illustrations in memory. The published standing studies remain separate. The moving versions simplify the garment decoration, preserve joint loops and use the shared Cloud Orchard adult silhouette, portrait and membrane image. Three bones per membrane allow the tip to follow the middle after the root opens. The idle flick has a shorter rear stroke. The long feelers have two joints per side. The loaded pockets, plait, knotted cloth, fan, pale skirts and train have different attachment points and response times.

| Plate | Triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | --- |
| [V119 · Free Fall](../rigged/V119.glb) | 17,414 | 18,488 | 59 | 41 | [Poses](poses/V119.png) · [Contacts](poses/V119.json) |
| [V219 · The Noonday Ride](../rigged/V219.glb) | 16,882 | 17,821 | 56 | 44 | [Poses](poses/V219.png) · [Contacts](poses/V219.json) |
| [V319 · The Dawn Soloist at Apple Blossom Time](../rigged/V319.glb) | 17,410 | 18,998 | 59 | 45 | [Poses](poses/V319.png) · [Contacts](poses/V319.json) |
| [V419 · Last Guest at the Dawn Ball](../rigged/V419.glb) | 17,918 | 19,862 | 61 | 42 | [Poses](poses/V419.png) · [Contacts](poses/V419.json) |

## Plate-specific checks

- **[V119](../../veyr-wardrobe/plates/V119.md)**. I chose the front view's right knee brace. The pockets hang from mirrored hip pivots, with the straps following the same motion near the buckles. In `action_V119_spread_to_tuck` the arms and legs spread, the wings open, then both knees rise and the elbows fold. Three links keep the braid between the sockets while allowing its end to move. The mean heights of the two sets of pouch vertices differed by at most 0.14 mm throughout the action. The measured clearance between braid and socket stayed above 3.84 mm. The ankle spread varied between 195 and 676 mm, with the knee moving upward 260 mm relative to the hip.
- **[V219](../../veyr-wardrobe/plates/V219.md)**. The sun fan is on the wearer's left as in the front drawing. In `action_V219_open_under_brim` the rider turns her head towards the opening vanes. I checked the brim and the pleated fan separately. The minimum sampled distances from the membranes were 211.45 mm to the brim and 152.71 mm to the fan. The overall wing span increased from 579 to 1,551 mm.
- **[V319](../../veyr-wardrobe/plates/V319.md)**. The two cascades swing outward on separate two-link chains during `action_V319_solo_liftoff`. The right panel follows the left about 0.085 seconds later. The blue pointed embroidery stays with the short gathered layer. The seventh pose is a view from below. Maximum panel lift relative to the hips reached 300 mm on the left and 295 mm on the right. Sampled wing vertices cleared the green layer by at least 256.58 mm.
- **[V419](../../veyr-wardrobe/plates/V419.md)**. The slit opens on the wearer's right. In `action_V419_pivot_stride` the pelvis turns before the right leg extends. The gold thread and beads follow the thigh and shin as the wrap moves on independent front, side and rear links. The pivot reached 59 degrees before the ankle spacing reached 477 mm. The minimum measured distance from the spiral to the wrap was 55.45 mm. I raised the train after the first run drove its rear edge through the floor.

## Checks and limits

After reimporting the four GLBs in Blender 5.3.1 I evaluated 227 keyed frames per plate at 30 Hz. No vertex dropped below the −0.1 mm floor tolerance. All 172 listed pairs had zero crossing frames, including the six pairs of membranes on every figure. All four exports have three materials, UV coordinates on every primitive and nonzero UV area on each triangle. All opaque primitives include vertex colours.

The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks all passed. The checked copies matched the files in the wardrobe. All four wing chains and both antenna chains contain moving joints. All 16 wing and antenna bones change local rotation during all five clips. A separate headless Godot check found four two-sided alpha cards per figure in depth pre-pass mode. Alpha samples ranged from 0.196 to 0.961. That checks the imported materials only. Dark-background sorting in a rendered Godot scene remains unverified.

I inspected eight views of each figure. The idle, walk, run and turn come first, followed by an early action and three action views. In V119, both pouches remain visible as the knees rise and the braid stays between the hinge plates. The V219 fan stays to the wearer's left as the head turns, clear of the leading wing. I widened the V319 cascades after a sliver of green appeared through the fabric. The pleats are now clear from below, with the blue stage lining visible in the centre. Narrowing the V419 slit lets the spiral emerge as the dancer turns and extends the leg. I saw no obvious anatomical faults, clipping or tearing in the revised views.

The numerical checks use the listed pairs and selected vertex-to-triangle distances. They do not cover every overlap, subframe, terrain contact or foot slide. Cloth and hair movement are baked. The close models use simplified ornament and geometry. Lower detail meshes, full texture bakes, live wind, chemistry and audio remain separate work.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_wing_evening.py -- V119 V219 V319 V419
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_wing_evening.py -- V119 V219 V319 V419
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in V119 V219 V319 V419
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
