# Veyr · Model archive 1.5.1

[Animated field studies · 21 rigs and 48 clips](fauna/animated/README.md) · [Resident variations](../veyr-wardrobe-3d/crowd/README.md) · [Asset tools](asset-tools.md)


[![Sixteen animals of Veyr, rendered from GLB](renders/fauna.webp)](fauna/README.md)

**39 new models** in a standalone Godot 4.8 project. Click an image to go to dimensions, parts, movements and source code. Renderings from Blender show geometry and colour in studio light. The camera in the real game, the terrain, the atmosphere and the shadows need tests of their own.

| Collection | GLB | Attachments | Try first |
|---|---:|---:|---|
| [People](people/README.md) | 11 | 22 | Compare the four sets of equipment against [H](../../docs/STORYBOARD.md#h) and move a lantern between hands. |
| [Animals](fauna/README.md) | 16 | 28 | Set the traveller's dimensions against Orrumbel's back. Check the clearance of Bellowram's two horns. [I](../../docs/STORYBOARD.md#i) |
| [Props](props/README.md) | 12 | 40 | Move the clapper at its suspension. Follow the flour from the seam of the sack to the grate. [B–D](../../docs/STORYBOARD.md#b) |

The two earlier models, [Pibble and The Tuning Gate](../veyr-study/), remain in their own study. They are not counted among the 39. SkyBell is a separate, smaller bell for investigating attachments and contact. Keep the gate's own dimensions.

## View the models

Run from the repo root with Godot 4.8 on the path, or open [project.godot](project.godot) in the editor and press F5. No server, Rust compilation or add-ons are needed. The gallery reads GLB straight from disk.

```sh
godot --path design/veyr-kit
godot --path design/veyr-kit -- --model Orrumbel --sockets --still
godot --path design/veyr-kit -- --model Weaver --clean
```

| Action | Control |
|---|---|
| Switch collection and model | 1, 2, 3 or Tab. Click a name, or switch with Q/E and up/down. Scroll over the list of names to show more. |
| Examine outline and height | Drag with the left mouse button or use left/right. W/S tilts. Drag with the right or middle button to pan. Wheel or +/− zooms. R resets. |
| Read attachments and size | F shows the attachments. The dimensions are width, height and depth in metres in the base pose. The archive frames each body individually. Use the scale bar when comparing two bodies. |
| Rest, clean image, quit | Space switches between base pose and idle movement for animals and people. H shows or hides the interface. Esc leaves the clean view or quits. |

[![Ward, Weaver, Windshot, Steamer and Mara Finch](renders/people0.webp)](people/README.md)
[![Nella Voss, Bram Oakes, Edda Quill, Tallis Reed and Edwin Rook](renders/people1.webp)](people/README.md)

## From image to scene

| Game test | Set out | Also check |
|---|---|---|
| EC-01–02 · SC-01–03 | Traveler, MaraFinch, AppleStall, WindSail, SkyBell. Fetch Pibble separately. | Drop an apple too early. A body can block the view or obstruct a strike. |
| EC-03 · SC-04–05 | Brindlehorn, RoadBasket, NellaVoss, FlourSack, BrokenCart | Check the carrying position, the cart's loose wheel, the sack's Spill and a clear path through the draught. |
| EC-04–05 · SC-08, 10, 12 | EddaQuill, FerryChair, TallisReed, RedLantern, Bellowram | Both the hand signal and the handover must be visible even if a person is already holding a tool. |
| EC-08 · SC-14 | BramOakes, BrokenCart, SealedCrate | Show a break at BreakPoint only after the right message. A loose wheel axle is never enough to prove betrayal. |
| EC-09–11 · SC-15, 17–18 | SurveyPipes, CopperBasin, LongTable, EdwinRook | Fewer than four working pipes, an empty bowl, a vacant place. Make it possible to turn back before the meal. |

[![Twelve props with attachments for hands, loads and environment](renders/props.webp)](props/README.md)

## Connect an appearance to the client

The [model catalogue](catalog.json) ties a path to the original file's SHA-256, triangles, named attachment points, the relevant game rule and an image for comparing mood or function. The image in `context_plate` can show the environment where a species is tested. `name` is the model's technical name, not a display-name table. The game, for example, writes **Cradle Ray**. An empty `mount_kind` creates no new entry in the server's register.

- [modeller.rs](../../klient/src/modeller.rs) currently builds meshes in Rust. Keep the existing alternative in a comparison. For a close-up, you can import a chosen GLB under Godot's game root and instantiate a PackedScene under a separate appearance node. Reuse the same loaded resource and give each body its own instance. Never copy the archive's project.godot over the game's.
- The four test wearers correspond to clothing choices 1 Ward, 2 Weaver, 3 Windshot and 4 Steamer. Traveler can be tested as everyday clothing 0. The seven earlier kinds 10–16 are connected according to [M-01](../../docs/MOUNTS.md#m-01). Keep the numeric values when the file names change. The player's identity, body and training are decided elsewhere.
- One unit is one metre. +Y up, +Z forward, lowest point at zero. Turn the appearance node half a turn around Y for a wearer walking towards −Z. Leave the server's transform and collision volume on the parent. Preserve `COLOR_0`. Avoid duplicate transform updates in both movement code and animation code.
- The bodies have rigid joints. 27 have short test movements using absolute time. The 12 props are static with named parts. Weighted rigs, walking and combat, ground contact, cloth, LOD, collision and behaviours remain. In particular, measure the number of calls for all the small meshes with 200 participants. [A-07](../../docs/ART_DIRECTION.md) decides whether the form is good enough in play.

### A lantern from one hand to another

[attachment.gd](attachment.gd) aligns a local handle with an empty attachment. [try_grip.gd](try_grip.gd) uses real PackedScene instances of Traveler and RedLantern. The test tries to hand over to an occupied hand, then tries a free one and checks that the lantern stays in the same world position when released. The visual demonstration runs without a change of ownership in any game.

```gdscript
# Inside a Node3D in the archive. All instances are already in the tree.
const Grip := preload("res://attachment.gd")

func show_pickup(traveler: Node3D, lantern: Node3D) -> bool:
    var palm := traveler.find_child("GripR", true, false) as Node3D
    var handle := lantern.find_child("Grip", true, false) as Node3D
    return Grip.connect_visual(lantern, handle, palm)
```

Look up the attachments once per model. Try other orientations and check fingers against the bail. In the game, distance, permission and load must be settled before the handover. Let the simulation supply velocity and owner on release. An attachment in the gallery grants no such authority.

## Rerun the checks

```sh
godot --headless --path design/veyr-kit --script check.gd
godot --headless --path design/veyr-kit --import
godot --headless --path design/veyr-kit --script try_grip.gd
godot --headless --path design/veyr-kit --quit-after 8 -- --model Bellowram --sockets
```

[check.gd](check.gd) reads every file, compares it with the catalogue, and checks colours, ground plane, attachment points and triangle count. It tests both repeated time and the return to the base pose. The baseline is **106,590 triangles** for one of each model. This is an inventory, not a measured frame time. The test runs without a graphics window judge neither shadows nor game feel.

Blender sources and rebuilding are described in each collection. Use a separate Blender process for each script. Rebuild contact images, check dimensions and update changed entries in the catalogue when geometry is deliberately new. Do not save local Godot cache files in the branch.

[![Traveler, Mara Finch, Nella Voss, Edda Quill and Tallis Reed](renders/people2.webp)](people/README.md)
