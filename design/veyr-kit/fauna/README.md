# Veyr • 16 species in three dimensions

Form studies for Godot 4.8 with the same names as in the [BESTIARY](../../../docs/BESTIARY.md). Place a loaded rider beside Brindlehorn, then lead it through a gate where Bellowram has to turn its head. First test how much space the body takes up at rest. The next test requires real contact between horn and gate.

## Dimensions and attachments

Width × length × height in metres after re-import into Blender. The measurement includes protruding horns, wings, tails and plants. Orrumbel's load-bearing back is 6.5 m above the ground. For Siltwhale, the intended sand line is 1.65 m above the model's lowest point. That leaves 2.6 m up to the tip of the fin.

| File | Dimensions (m) | Triangles | Attachments and tests |
|---|---|---:|---|
| [Bellowram.glb](Bellowram.glb) | 3.98 × 4.62 × 3.80 | 4,270 | Seat1, Seat2, GripL, GripR. Follow the arcs of the horns as the head turns. Bellows controls the red throat. |
| [Brindlehorn.glb](Brindlehorn.glb) | 1.02 × 3.05 × 3.08 | 2,404 | Seat1. Check the distance between the rider's hands and the horns when Neck bends. |
| [Copperjaw.glb](Copperjaw.glb) | 3.01 × 3.84 × 1.39 | 2,164 | Seat1, Tow. Let six legs brace before MandibleL and MandibleR open. |
| [Orrumbel.glb](Orrumbel.glb) | 7.54 × 10.68 × 10.47 | 2,892 | Perch1–5, Grip1–2. Compare a load near the centre with five travellers running towards the same edge. |
| [Skerrick.glb](Skerrick.glb) | 3.36 × 4.67 × 2.92 | 1,856 | Seat1. Examine the clearance of both wingtips on landing. |
| [Gullump.glb](Gullump.glb) | 3.08 × 3.52 × 1.75 | 2,618 | Seat1, Seat2, Load. Keep air in front of Pouch throughout the leap. |
| [Siltwhale.glb](Siltwhale.glb) | 7.28 × 9.56 × 4.25 | 1,262 | GripL, GripR, Tow. The line's origin follows Dorsal during a dive. |
| [Whifflet.glb](Whifflet.glb) | 1.02 × 0.43 × 0.66 | 1,332 | The ears can be tilted independently to show where the draught turns. |
| [Vaskyr.glb](Vaskyr.glb) | 7.36 × 4.68 × 1.88 | 1,778 | Separate wrists. Raise Quills before a discharge. |
| [CradleRay.glb](CradleRay.glb) | 8.42 × 9.37 × 1.80 | 1,452 | Perch1. Show the sway in the twin trains before the bearer turns. |
| [Wickmoth.glb](Wickmoth.glb) | 0.56 × 0.52 × 0.27 | 952 | Pollen. Test how much can be seen of a single grain beneath the pale antennae. |
| [Mosswick.glb](Mosswick.glb) | 0.81 × 0.96 × 0.79 | 2,348 | Herbs moves above the back. Preserve shade for new shoots. |
| [Ferryback.glb](Ferryback.glb) | 3.74 × 5.38 × 1.76 | 2,474 | Seat1, Tow. The middle of the carapace leaves room for cargo between the snail shells. |
| [Drellak.glb](Drellak.glb) | 4.17 × 3.70 × 1.65 | 1,862 | Seat1. Six climbing legs with their own knees and gripping surfaces. |
| [Snowmantle.glb](Snowmantle.glb) | 2.13 × 4.23 × 2.36 | 2,294 | Seat1. The shoulders are higher than the rider's seat. |
| [Duneskip.glb](Duneskip.glb) | 1.96 × 3.78 × 1.35 | 1,244 | Tow. Sand combs under the chest, towing attachment on the hindquarters. |

## In Godot

Import at scale 1. The root has an identity transform. Forward is +Z, up is +Y and the animal's left side is +X. The lowest point at rest is at Y = 0. Place aquatic and flying species at the right depth or height. Put world movement on a separate parent node. The colours are in `COLOR_0` with one matte material per species. Preserve the vertex colour when changing material.

The separate meshes have rigid joints with local pivot points. `Seat` is a suggested seat, `Perch` a standing place, `Grip` a handhold and `Tow` a line attachment. `Load` and `Pollen` mark loads. L and R refer to the animal's sides. The attachments are empty nodes. Adapt pelvis, foot support, reach and saddle to the character's height. See [M-02](../../../docs/MOUNTS.md#m-02) for carrying capacity, falls and control during a server change.

```gdscript
# Example of a standalone Node3D in the gallery project.
extends Node3D
const FaunaPose := preload("res://fauna/pose.gd")
var animal := preload("res://fauna/Bellowram.glb").instantiate() as Node3D
var clock := 0.0

func _ready() -> void:
    add_child(animal)
    var seat := animal.find_child("Seat1", true, false) as Node3D
    assert(seat != null)

func _process(delta: float) -> void:
    clock += delta
    FaunaPose.pose(animal, clock)
```

[pose.gd](pose.gd) shows small movements from absolute time in seconds. Call it with 0 for the rest position. The function finds joints at runtime and is intended for individual display figures. Fetch the references once per animal in a larger scene. The gallery must never trigger a call, an attack or a leap in the simulation.

The models have no weighted skeletons, walk cycles, collision, sound, LOD variants or behaviour code. Measure overlapping joints in motion, especially at extreme rotation. Give attacks and balking animals their own advance warnings according to [ART_DIRECTION](../../../docs/ART_DIRECTION.md) and [MOUNTS](../../../docs/MOUNTS.md).

## Recreate and check

Run [build.py](build.py) in this directory with Blender 4.3.2. The script clears the current Blender scene and overwrites each GLB. Start a new background process. Omit `-- Bellowram` for all 16.

```sh
blender -b --factory-startup --python-exit-code 1 --python build.py -- Bellowram
```

In Blender, points are given in the order forward, left, up. The script converts them to Blender's coordinates when building the model. A changed length may require the attachments to be adjusted as well. After a change, read the GLB back and compare dimensions, colours, triangle count and attachments. Test the same time twice and finish at rest in Godot. Confirm that the attachments follow the right body part.

