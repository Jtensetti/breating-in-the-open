# Props from Veyr

Twelve standalone GLB studies for the [scenes in the screenplay](../../../docs/SCREENPLAY.md). The dimensions were measured after export with all parts in place. Each model has a root with the name of the file, under it `Body`, and under that separate parts and attachment points. Y points up, +Z forward and +X to the prop's left. One unit is one metre. The lowest point is at Y = 0. Hang the bell from `Suspension` so that the clapper swings free.

| File | Scene | Width × depth × height in metres | Triangles | Attachment points in Godot | Detail to follow |
|---|---|---|---:|---|---|
| AppleStall.glb | 01–02 | 2.534 × 1.650 × 2.623 | 4,332 | Counter, HookL, HookR | Three trays with 36 individual apples. Follow one of them when the bench is shaken. |
| SkyBell.glb | 03 | 1.002 × 1.002 × 1.217 | 2,656 | Suspension, Strike, Pull | Separate Clapper with its origin at the suspension inside the bell. |
| WindSail.glb | 02–03 | 2.717 × 0.373 × 2.768 | 1,650 | Bearing, Clamp, Tether | Curved canvas, two crossbars and a plumb weight that shows the direction of the line. |
| RoadBasket.glb | 04 | 0.715 × 0.425 × 0.537 | 2,868 | Carry, CordL, CordR | Lining and Line can be hidden separately. Both loaves follow the cloth. |
| FlourSack.glb | 05 | 0.457 × 0.369 × 0.674 | 904 | Tie, Spill | Hang it by the knot. The white seam should show against a red crown. |
| BrokenCart.glb | 05, 14 | 2.278 × 2.717 × 1.182 | 2,536 | Axle, Hub, Bed, ShaftL, ShaftR | LooseWheel lies beside the propped-up cart. One spoke is missing. |
| FerryChair.glb | 08 | 0.733 × 0.538 × 1.030 | 1,360 | Seat, Pin, CarryL, CarryR | The wide chair with the oar fitting belongs to the twenty-ninth place. |
| RedLantern.glb | 10, 15 | 0.252 × 0.252 × 0.516 | 1,410 | Grip, Wick | The grip follows the bail. Hide Flame when the wick goes out. |
| SealedCrate.glb | 14 | 0.908 × 0.586 × 0.541 | 1,554 | GripL, GripR, Cargo, BreakPoint | Separate lid and seal. Let the server's message decide when the seal is broken. |
| SurveyPipes.glb | 12, 15 | 2.460 × 2.460 × 1.768 | 4,444 | Dial, Mouth1–Mouth4 | The number of rings indicates which pipe you are looking at. Use the mouth for dust and sound. |
| CopperBasin.glb | 12, 17 | 0.764 × 0.634 × 0.261 | 1,968 | GripL, GripR, Fill | Carry it by the handles. Hide Water in an empty vessel. |
| LongTable.glb | 17 | 2.918 × 0.911 × 1.149 | 1,704 | CarryL, CarryR, Serve | Carry the table out empty. Hide Runner, including jug and bread, and Bowl1–Bowl6. |

## Try in Godot 4.8

Import any GLB and add the instance to the scene tree. The following code moves the lantern to the hand, taking the current position of the bail into account. Both parameters are nodes in the tree.

```gdscript
func place_lantern(lantern: Node3D, hand: Node3D) -> void:
    var grip := lantern.find_child("Grip", true, false) as Node3D
    assert(grip != null)
    var local_grip := lantern.global_transform.affine_inverse() * grip.global_transform
    lantern.global_transform = hand.global_transform * local_grip.affine_inverse()
```

The attachments are empty Node3Ds. All twelve models have been test-imported in Godot 4.8 and all 40 attachments have been checked after instantiation. The colours are in `COLOR_0` with one matte material per file. The flame needs a light source in the scene. The water is a coloured volume. Canvas, line and plumb weight show a still image. Collisions, mass, movement, heat, sound, LOD and ownership remain to be done in the client and simulation. With many stalls, untouched apples can be drawn in groups as long as the identity follows the apple that is taken.

## Rebuild

Run from the repo root with Blender 4.3.2. [build.py](build.py) uses the geometry and export functions in [fauna/build.py](../fauna/build.py). No external packages are needed. Omit everything from `--` onwards after the script name to rewrite all twelve files.

```sh
blender -b --factory-startup --python-exit-code 1 --python design/veyr-kit/props/build.py -- SkyBell WindSail
```

