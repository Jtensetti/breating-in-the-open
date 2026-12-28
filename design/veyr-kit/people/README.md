# People of Veyr

Four test wearers of equipment, a traveller and six people from [LORE](../../../docs/LORE.md). The silhouettes are based on [ART_DIRECTION](../../../docs/ART_DIRECTION.md). A role can have any wearer. Choose among the figures to test scale, camera angles and recognition in a first playable scene.

| File | Height with equipment | Triangles | Movement to try |
|---|---:|---:|---|
| [Traveler.glb](Traveler.glb) | 1.749 m | 3,734 | Let the golden scarf show the crosswind with a small twist of `ScarfTail`. |
| [Ward.glb](Ward.glb) | 1.835 m | 4,816 | Shift the weight before the strike. The angle of the shield should be readable from the side. |
| [Weaver.glb](Weaver.glb) | 1.980 m | 4,164 | Turn the staff. Let `Plumb` seek the vertical with a short follow-through swing. |
| [Windshot.glb](Windshot.glb) | 1.776 m | 4,398 | Turn `SailL` and `SailR` outwards before a jump. Make sure the bow stays clear. |
| [Steamer.glb](Steamer.glb) | 1.876 m | 4,260 | Let the ladle lead the movement while `Flask0` to `Flask2` swing after it. |
| [MaraFinch.glb](MaraFinch.glb) | 1.690 m | 4,268 | Raise the wrench towards a jammed sail. Move the fruit basket to a bench. |
| [NellaVoss.glb](NellaVoss.glb) | 1.718 m | 3,718 | Follow the draught at the oven with the bread peel. Do not light the red lantern until dusk. |
| [BramOakes.glb](BramOakes.glb) | 1.795 m | 3,640 | Inspect a load with the ledger in the right hand and the city keys in the left. |
| [EddaQuill.glb](EddaQuill.glb) | 1.686 m | 4,310 | Compare marks on the dock with the chalk lines. Show the door knocker to a diver. |
| [TallisReed.glb](TallisReed.glb) | 1.806 m | 4,698 | Let `Crow` react when a new shadow passes over the ice. |
| [EdwinRook.glb](EdwinRook.glb) | 1.734 m | 3,996 | Follow a fresh footprint with the eyes. Take notes only once the animal has moved on. |

The traveller's golden scarf and green tunic should stand out against a bright sky. Mara wears a blue work apron and a white headband so that you can tell the two apart even when their hands are empty.

## Add to Godot

Import the chosen GLB as a scene. One unit is one metre. The origin is on the ground between the feet. The model faces +Z, with +Y up. Turn the appearance half a turn around Y if the player walks along local −Z. Keep the colour attribute `COLOR_0` when changing material. Each model has one material with vertex colour and 17–21 separate meshes. Large numbers of players call for fewer meshes, simplification at a distance and measurement according to A-07.

`Hips` carries `Chest`, `ThighL` and `ThighR`. The chest carries `Head` and the arms. The chain from the shoulder is named `ArmR`, `ForearmR`, `HandR`, `GripR`. The same names with L apply to the figure's left side. `GripL` and `GripR` are attachment points for the hands. The tools sit there as children. Use the scene node itself as the root. The importer may add a digit to the root name.

[pose.gd](pose.gd) shows small movements in the gallery. Call `preload("res://people/pose.gd").pose(figure, seconds)` once per frame with the imported figure's root and elapsed time in seconds. The value zero restores the rest pose. The function overwrites the joint angles, so turn it off when another animation takes over.

The example detaches the basket from Mara's hand and keeps its visible position. Call it only once the scene and the table are in the tree. Then move the basket to the table's actual supporting surface.

```gdscript
func put_down(mara: Node3D, table: Node3D) -> void:
    var basket := mara.find_child("FruitBasket", true, false) as Node3D
    if basket and basket.get_parent().name == "GripR":
        basket.reparent(table, true)
```

These are jointed, rigid form studies. They have no finished animation clips, soft tissue, cloth simulations, light effects, skeleton weights or collision shapes. Small rotations can be shown directly. With large movements, cloth, hair and tools may cut through one another. Choose new attachment points and check the support before climbing, riding and combat. The server decides what is really carried, supported and handed over. Keep game rules outside the appearance nodes.

## Rebuild

Run the following in this directory with Blender 4.3.2. The script [people.py](people.py) builds the geometry, paints the surfaces and overwrites the eleven GLB files. Both hand positions are given in centimetres per figure in `POSES`. Scale and clothing colours are in `PEOPLE`. No external models or textures are needed.

```sh
blender -b --factory-startup --python-exit-code 1 -P people.py
```

The table values were measured after loading the GLB files in Godot 4.8 without a graphics window. They describe the outermost height in the rest pose. Use separate measurements for the body's reach and collision.
