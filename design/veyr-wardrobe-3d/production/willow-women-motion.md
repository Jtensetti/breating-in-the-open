# Willowmere · First Collection women in motion

[Pattern and rig builder](../src/finish_willow_women.py) · [Pose and contact review](../src/review_willow_women.py) · [Finishing](../FINISHING.md)

The original static studies remain intact. The four source scripts produce 118,714, 115,364, 119,460 and 91,390 triangles respectively in memory before export. I reused the original garment grids on a new copy of the continuous adult Elven body, with joined armholes and inseam. The runner keeps the canvas body and folded flap, the rider the angled hat and split coat, the harvest dancer the local gather and apron, and the cutter the wading wrap and mantle. I reduced the number of grid rows and remade smaller items including the hair, harness, jewellery and bindings. The animation copies share the Elven facial structure. The stitching, flowers and hair are simplified at this scale.

| Character | Triangles | Joints | Exported vertices | Action | Review |
| --- | ---: | ---: | ---: | --- | --- |
| [111 · The Pass Runner](../rigged/111.glb) | 13,376 | 37 | 13,916 | `action_111_ascent` | [Sheet](poses/111.png) · [Contacts](poses/111.json) |
| [121 · The Dance in Oruun](../rigged/121.glb) | 15,626 | 41 | 15,902 | `action_121_mounted_dance` | [Sheet](poses/121.png) · [Contacts](poses/121.json) |
| [131 · The Harvest Dance](../rigged/131.glb) | 14,768 | 44 | 15,787 | `action_131_harvest_spin` | [Sheet](poses/131.png) · [Contacts](poses/131.json) |
| [141 · The Reed Cutter](../rigged/141.glb) | 14,520 | 47 | 14,732 | `action_141_reap` | [Sheet](poses/141.png) · [Contacts](poses/141.json) |

## Drawing choices and action tests

- **[111](../../veyr-wardrobe/plates/111.md)** · I followed the rear view for the Y harness and centred the braid over the flap. The harness and pack share one chest attachment. I moved the cargo pockets inwards and gave the lower braid more space over the fork of the strap. The left sole rises 322.21 mm over a 418 mm forward step while the right stays at floor level. A pack vertex stayed fixed in chest space within 0.001 mm. The tip of the braid moved 69 mm sideways in the same space. The nearest sampled distance from the braid to the top flap varied from 8.18 to 34.52 mm.
- **[121](../../veyr-wardrobe/plates/121.md)** · The coat opens over the left thigh as in the front view. Both back panels carry a flower. I raised the back edge of the brim above the ears and held the rust streamers behind the bun. They stayed at least 176 mm from the ears in the action. The first mounted pose put both knees through the coat. I opened the panels to either side and reduced the hidden waistband beneath the back slit. In the revised pose the boots spread 660 mm between ankle pivots and the seat bottom measured 509.78 mm over a 509.5 mm review seat. The hips turn a full 360° after the rider stands. The mounting and dance poses use the same coat mesh and hem joints at unit scale. The lowest sampled coat vertices stayed 13 mm or more above ground during the action. The whole-mesh floor check caught a 6.421 mm dip below the floor at the start of the run. I raised the two lower coat controls in that clip and tested both hems on every frame of every clip. Minimum clearances over the run were 9.414 mm on the left and 22.298 mm on the right.
- **[131](../../veyr-wardrobe/plates/131.md)** · I retained the left lift and the longer rear folds of the source pattern. The knot attaches to the hips while the pleats and apron trail the turn. The measured action turns through 360°. A sampled vertex on the knot stayed fixed in hip space to 0.001 mm. The nearest sampled heel distances from the skirt were 236.68 mm on the left and 205.51 mm on the right. The heel sample includes shoe vertices at least 22 mm behind the ankle on the horizontal boot axis. The larger surface test includes the complete shoes.
- **[141](../../veyr-wardrobe/plates/141.md)** · The front view shows empty hands. The motion brief calls for a sickle, so I added a rigid curved tool in the right hand and kept the indigo mantle on the left. The two sides of the wrap have independent upper and lower controls. The saffron waist stays on the hips while the loose ends move. During frames 20–46 the wrist stayed at shoulder height to 0.001 mm and the centre of the grip sat 24.38 mm lower. The grip swept about 703 mm across the body. A sampled point on the waist moved less than 0.001 mm relative to the hips while the right foot rose 214 mm. The first turn let the white plaits graze the mantle. I increased their outward swing on the return.

The prop studies use a simple step and a rectangular seat to show the tested heights. Neither prop is exported. There is no horse, snow surface or water simulation. The sickle motion tests reach and clothing clearance. Cutting material, foot friction, reactions to water, impact sounds and live wind remain outside the exported clips. Each long ear has two animated joints. The long hairstyles use four joints. Their motion and the cloth movement are baked.

## Review and reproduction

Each sheet begins with idle, walk, run and turn. The next three views show the action at frame 32, except for 121, whose mounted pose is at frame 9 with a final dance view at frame 46. I reviewed those views and found no obvious tearing, clipping or anatomical faults at the review scale. The mounted coat spreads quite stiffly, the runner’s plait lifts off the pack in a run and the harvest gather forms a sharp fold in profile. The exposed edges of the sickle and the foot bindings remain stylised.

All 53 selected contact pairs returned zero intersecting frames, with 13 for 111, 11 for 121, 12 for 131 and 17 for 141.

The review imports the exported GLBs in Blender 5.3.1 at 30 Hz and checks all integer frames including endpoints. Each character has 227 samples. The JSON names each tested pair and uses the complete shoe meshes for the sole measurements. Additional action measurements print as `FIT` lines. Vertex-to-surface measurements estimate spacing. The named surface intersection tests check triangles. Neither test covers contact between frames or controller-driven travel.

All 25 validator unit tests passed. Each isolated GLB passed the Python rig validator and Godot 4.8 headless smoke check. I compared the tested copies with the deliverables. All primitives have UVs and vertex colours with no zero-area UV triangles. I grouped duplicate positions at the seams of the exported torsos and trouser shells, then checked their triangle edges. Each of those eight shells was connected and had two triangles per edge. The harvest dancer uses one opaque material. The other three use two, separating metal from dyed surfaces.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_willow_women.py -- 111 121 131 141
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_willow_women.py -- 111 121 131 141 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 111 121 131 141
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
