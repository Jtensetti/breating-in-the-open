# Hornfolk women in motion

[Rig source](../src/finish_horn_women.py) · [Re-import checks](../src/review_horn_women.py) · [Static fit](horn-women-checks.json)

The motion copies use the individual patterns for their shoulder, elbow, wrist, knee and shoe pivots. Each export has looping idle, walk and run clips, a quarter turn and a separate action. Cloth, fur, spring and feather movements are baked into the skeleton.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V125](../rigged/V125.glb) | 14,414 | 44 | 3 | `action_V125_launch` | 11 | [Sheet](poses/V125.png) · [Checks](poses/V125.json) |
| [V225](../rigged/V225.glb) | 14,378 | 40 | 2 | `action_V225_gallop` | 11 | [Sheet](poses/V225.png) · [Checks](poses/V225.json) |
| [V325](../rigged/V325.glb) | 17,146 | 54 | 2 | `action_V325_taste` | 41 | [Sheet](poses/V325.png) · [Checks](poses/V325.json) |
| [V425](../rigged/V425.glb) | 17,736 | 44 | 2 | `action_V425_greet` | 14 | [Sheet](poses/V425.png) · [Checks](poses/V425.json) |

## V125 · Launch from the line

The sheer yellow sleeve, plated horn and spring are on the runner's left, following the front drawing. The separate `Saffron voile` material retains alpha blending. I tucked the inner arm inside the sleeve caps and lifted the vest over the advancing thigh.

The knee solver shortens the distance to the left ankle as the two leaves bow. The socket and axle stay rigid. At push-off the right shoe rolls around the toe. I reduced the blade compression during walking after finding a brief interval with both shoes above the ground. The final walk kept at least one sole grounded at every integer frame.

| Launch frames | Peak left shortening | Bow offset range | Right ankle angle | Peak right shoe pitch |
| --- | ---: | ---: | ---: | ---: |
| 12–38 | 40.3 mm | 38.1–96.9 mm | 82.1–131.8° | 24° |
| 38–64 | 25.5 mm | 38.1–75.3 mm | 84.4–131.8° | 24° |

The bow offset measures the middle control's distance to the knee–ankle line. The ankle angle uses the shin and foot axes. These are animation measurements. They make no prediction about actual spring stiffness or load.

## V225 · The seated race

The blue plume bends in three sections. Its tip projects 242, 252, 273 and 285 mm behind its base in head space at frames 0, 20, 32 and 50 as the rider accelerates. The tilted brim clears both horns in the sampled clips. The boots rise about 75 mm in the riding pose.

I inspected the breeches from below in the seated pose. The checker uses an elliptical footprint 180 mm wide and 130 mm deep centred on the `Seat` marker. Five upward rays hit the underside of the breeches or legs at each action frame. In that projection both seams stayed outside the ellipse. The minimum radius in units of the ellipse was 1.248. The dimensions are a test assumption. No horse mesh, saddle or pressure simulation is included.

## V325 · One clean strip and a common release

Each flowered strip has its own mesh and bone under a common row. Number 01 lifts 421 mm at its lowest point. The remaining eleven bone ends did not move during that lift. A 277 mm virtual spoon projecting from the right hand socket reaches the raised cloth during frames 24–33. The largest measured tip gap is under 0.01 mm. The left hand comes within 3.3 mm of the cloth. The probe tests reach only. No spoon geometry or grasp constraint is exported.

The strip returns and the whole row slides free together. All twelve roots descend 212 mm from their starting height as they spread around the culottes. The clip ends in this released pose. The strips remain skinned to the rig. The game would need to handle any further transfer to a separate laundry item.

## V425 · Acknowledgement

The right glove rises 522 mm. An extra view revealed fingers breaking through the upper fur. I reshaped the inside edge and added checks against both the main fur and the tips. The right grip stays still during frames 24–47. Fur vertices continue moving, with up to 124 mm displacement from the start of the hold. The largest tip movement per frame drops from 43.1 mm early in the hold to 5.1 mm near the end. The vertical gap from the main sleeve to its horn stays above 121 mm on the right and 174 mm on the left.

## Evidence and limits

I reviewed all seven poses on each sheet after importing the exported GLBs. The views show idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three angles. I also checked close views of the launch, the seated underside, the released cloths and the glove hold. I saw no obvious tearing, clipping or anatomy fault in the final sheets.

The Python validator and Godot 4.8 headless smoke check passed on all four GLBs. The exported UVs stay in the unit square. No triangle had zero area in model space or UV space. The 77 selected mesh pairs had no crossings at the 227 integer frames per character including clip endpoints. The JSON reports use the actual shoe meshes for floor height. These checks cover named pairs on the baked animations, with sampled vertex-to-surface distances. They cannot establish clearance in arbitrary blends, on slopes or under live physics.

Run in the 3D wardrobe directory with Blender, Python and Godot available.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_horn_women.py -- V125 V225 V325 V425
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_horn_women.py -- --every-frame V125 V225 V325 V425
python3 src/validate_rig.py rigged/V125.glb rigged/V225.glb rigged/V325.glb rigged/V425.glb
test_dir=$(mktemp -d)
cp rigged/V125.glb rigged/V225.glb rigged/V325.glb rigged/V425.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
