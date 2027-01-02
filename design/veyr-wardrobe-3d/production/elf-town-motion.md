# Elven townsmen in motion

[Rig source](../src/finish_elf_town.py) · [Re-import checks](../src/review_elf_town.py) · [Static fit](elf-town-checks.json)

Each export includes a breathing idle, walk and run loops, a quarter turn and a separate action. The rigs use two bones per ear, forearm and upper-arm twist controls, foot targets solved at bake time and separate controls for moving clothing. The receiver follows the left ear on V124. The auction earrings hang from the ear tips on V224. The trouser yokes on V124 and V424 stay with the hips.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V124](../rigged/V124.glb) | 12,150 | 44 | 2 | `action_V124_stroll` | 9 | [Sheet](poses/V124.png) · [Checks](poses/V124.json) |
| [V224](../rigged/V224.glb) | 14,356 | 45 | 2 | `action_V224_auction` | 11 | [Sheet](poses/V224.png) · [Checks](poses/V224.json) |
| [V324](../rigged/V324.glb) | 15,336 | 45 | 2 | `action_V324_paint` | 9 | [Sheet](poses/V324.png) · [Checks](poses/V324.json) |
| [V424](../rigged/V424.glb) | 17,546 | 45 | 2 | `action_V424_canal` | 12 | [Sheet](poses/V424.png) · [Checks](poses/V424.json) |

## V124 · After Closing

The electrician looks aside during two relaxed walking cycles. The blue tool cases pivot from the thighs and their straps blend back to the belt. Each cycle reaches 226 mm of fore-and-aft ankle separation. The largest relative change in the length of a case mesh edge stayed under 0.002%. The sampled gaps from the cases including their flaps to the sleeves and hands stayed above 116 and 51 mm respectively. There are no separate tools inside.

## V224 · The Saddle Auction

The two profiles show the bag on whichever side faces the viewer. I followed the front and back drawings. There is one carved bag and a separate fringe on the wearer's left, with a matching pair of horseshoe pockets at the rear. The bidder turns 90° and lifts his right hand. The pouch had to swing further forward on the run to avoid the advancing thigh. All vertices of the bag remain at least 107 mm left of the hip centre plane throughout the bid. Its sampled gap to the belt stays between 1.1 and 1.5 mm.

## V324 · The Portrait Painter at the Wedding

The painter steps forward, leans and sweeps his right hand across an imaginary canvas. The apron folds in two stages and the ties swing separately. Its ten vertex colours, UVs and vertex assignment at every face corner matched the undeformed mesh throughout all 65 action frames. The angle between the apron and hem axes varied by 18.5°. The raised jacket flowers retain separate geometry. Their furthest sampled vertices stood 8.1–9.5 mm from the jacket during the same movement. The reach is posed without a brush prop.

## V424 · The Lock Baron’s Wedding Morning

The half turn takes four steps under raking studio light. The gold channel follows the fitted waist into two moving panels. The first fitting buried the centre line under the robe trim. A second check revealed a jump in weights at the waist. I recut the panel tops to meet the fitted body and gave the trim and fabric a common transition at that ring. The exported channel forms a single connected run after joining UV and normal seams for the measurement. All 257 duplicate pairs stayed coincident to the nearest micrometre. The largest relative change of a trunk edge in this half turn fell from 43.3% to 6.6%.

## Evidence and limits

The Python validator and Godot 4.8 headless smoke check passed on these four GLBs. All exported triangles had nonzero area in both model and UV space. The UVs stayed inside the unit square.

The 41 selected contact pairs had no triangle crossings across 227 integer frames per character including clip endpoints. The JSON reports include floor measurements from the two shoe meshes and action measurements on the re-imported exports. Distances sample vertices against triangles. These checks cover named contacts in the authored clips. Live wind, collision response, cloth simulation, equipment loading and arbitrary animation blends remain outside this test.

I reviewed the seven poses on each sheet after importing the rigged GLBs. These show idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three angles. I raised the electrician's shoulder plate, seated the auctioneer's rear pockets on the trousers and pressed the painter's back emblem onto the jacket after checking the first set of side views. I also fitted the floral embroidery over the curved sleeves after a detail view showed petals sinking into the elbows. I did not see obvious clipping, tearing or anatomy faults on the corrected sheets.

Run from the 3D wardrobe directory with Blender, Python and Godot available.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf_town.py -- V124 V224 V324 V424
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_elf_town.py -- --every-frame V124 V224 V324 V424
python3 src/validate_rig.py rigged/V124.glb rigged/V224.glb rigged/V324.glb rigged/V424.glb
test_dir=$(mktemp -d)
cp rigged/V124.glb rigged/V224.glb rigged/V324.glb rigged/V424.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
