# Where the character models meet the game

The models are made on `design/veyr-kit-1.5.1` by another agent. This branch only reads them. Everything the game needs from a model is listed here, with the file that reads it. A change on either side starts in this document.

## Files

| What | Format | Read by |
| --- | --- | --- |
| Full model | `rigged/<id>.glb`, metres, Y up, +Z forward, feet at 0 | [bake.gd](../../tools/residents/bake.gd), heads only |
| Distance models | `lod/40m/<id>.glb` and `lod/120m/<id>.glb`, same skeleton | `bake.gd`, bodies |
| Who it is | `design/veyr-wardrobe/catalog.json`: `id`, `title`, `people`, `region`, `role`, `motion_check` | `bake.gd` |
| Baked character | `spel/residents/<id>.res`, a [ResidentModel](../../spel/skript/resident_model.gd) | client |
| Index | `spel/residents/index.json`: id, region, body, pace, people, nose height and reach, skin, hair, joints of each arm with how far it can sink | `klient/src/residents.rs`, `klient/src/neighbours.rs` |

People and region stay apart in both lists. The model says who wears the clothes, the region says whose clothes they are. Nothing in the game derives one from the other.

## Animation

* Clips that must exist: `idle-loop`, `walk-loop`, `turn` and one whose name begins with `action`. A loop's last frame leads to its first.
* Joints that must exist: `hips`, `chest`, `neck`, `head`, `thigh`, `shin`, `foot`, `upper_arm`, `forearm` and `hand` with `.L` and `.R`.
* Clips are in place. The game moves the body. `bake.gd` measures walking pace from the reach of one foot, so a sliding walk shows up as a wrong pace.
* The game makes sitting, talking, eating and carrying itself, from the idle and walk clips and the arm joints.

## Material

* Colour comes from vertex colour times factor times texture, sampled once per vertex. Fine print is lost.
* Metallic above 0.3 is hardware. Everything that does not follow head, hand, ear, tail or wing joints is cloth, and the game may dye it.
* Skin, fur, feathers and hair are never dyed by the clothes rule.
* Light comes from [ljus.gdshaderinc](../../spel/skuggor/ljus.gdshaderinc) like everything else. Roughness and normal maps are not read.

## Physics

* A hat, horn or wing never widens a body. Size and reach come from `karna/src/kropp.rs`.
* A resident on a bench sits 0.56 m above the floor. A basket hangs 0.19 m from its middle to the hand.
* Wind, wet, fire and frost reach a figure through the shared state bits of `karna/src/kemi.rs`. A buckle conducts nothing.

## Check before taking in a model

1. `python3 tools/residents/controls.py <design/veyr-wardrobe-3d>` counts clips, face controls and triangles.
2. `bake.gd` stops with the id of any model that cannot be read or lacks its full version.
3. `godot --path spel res://prov/wardrobe.tscn` loads every baked character and fails on a missing clip, joint or mesh.

## Faults sent back

Reproduced on 1 January 2027 against `dd2e19a1`. Reviewed again the same day at `4e9161b4`: 474 new files of trials and evidence, and no changed GLB, material or client file. All three faults stand. No model has been edited here.

| Fault | How to see it | What it stops | Wanted |
| --- | --- | --- | --- |
| No model can blink or look aside | `controls.py` prints `eye joints: 0`. The only blend shapes (413, 423, 433, 443) are named `Lowered` and `Clearance` and do not touch the face | CHR-015, ANM-021 | Joints `eye.L`, `eye.R`, `lid.L`, `lid.R`, or blend shapes `blink` and `look` |
| Six of 213 can open the mouth | `controls.py` prints `jaw joints: 6 613 623 633 642 643 V108` | CHR-015, ANM-022 | A joint `jaw` in every head |
| Most 40 m meshes have lost eyes and mouths | Open `lod/40m/111.glb` beside `rigged/111.glb` and look at the head from 2 m | Worked around: heads are taken from `rigged/` | Heads left whole at 40 m |
