# Resident appearance and loop phase

A shared, optional [Godot 4.8 library](residents.gd) for the existing wardrobe. It takes the plate and permanent resident ID supplied by the world. The same resident keeps their dye choices and starting phase after a reload or a change of clothing. This leaves casting, age, faction, lineage and job eligibility in the hands of the world simulation.

![Pass Runner with darker cloth and no cheek paint, reference, then lighter cloth](111.jpg)

**111 · The Pass Runner.** Left to right, resident/28, original, resident/29. The separate cheek paint mesh is hidden on the left. The ears, skin, eyes and hardware stay the same.

![Copper Heiress in the two resident dyes on either side of the original](V405.jpg)

**V405 · The Copper Heiress.** Same comparison on a different rig. These are Blender Cycles studies of the source GLBs, frozen at frame 9 of the idle clip to isolate the change. They use the actual colour multipliers, without the Godot weather shader, detail maps or gameplay lighting.

## Integration in a design scene

Instantiate one library for all actors. Use the regular [material binding contract](../materials/README.md) with an independently verified GLB digest. Use a permanent ID, never the transient scene index. Run the following in a scene with paths relative to this directory.

```gdscript
const Residents = preload("residents.gd")
var library := Residents.new()

func prepare(actor: Node, plate_id: String, source_sha: String, resident_id: String, player: AnimationPlayer) -> Dictionary:
    var bound := library.bind(actor, plate_id, "close", source_sha)
    if bound.is_empty() or not library.assign(bound, resident_id):
        return {}
    if not Residents.stagger(bound, player, &"idle-loop"):
        return {}
    return bound
```

- Call `Residents.stagger` once when entering an idle, walk or run loop. It plays and seeks without changing speed or mutating the shared clip. The caller owns loop playback, travel speed and transitions. When swapping levels of detail mid-stride, transfer the current playhead.
- The [shader](resident.gdshader) multiplies the source dye in linear space before the existing fibre and weather response. Cloth, trim and hair vary independently with 64 choices each. The same controls apply to all eligible sections of a garment. Mesh data, textures, rig weights, clip resources and source bindings stay intact.
- The library checks for independently modelled [cheek paint](../src/elf_women.py) and [freckles](../src/shadow_interim.py) on an explicit list of 27 plates. It can hide only a visible, childless, single-surface decoration with a validated skin binding. Pass `false` as the third argument to `assign` to keep these ornaments visible on a named character.
- Call `Residents.fade(bound, distance_m)` on close actors when the distance changes. Gain fades from full at 16 metres to neutral by 32 metres, in 64 steps. Markings return to their source visibility at the final step. The 40 m and 120 m cuts have merged surfaces, so they retain their original presentation. Check the marking transition on target hardware.
- Use this with the unmerged wardrobe. The optional skin merger and mask adapter assume the baseline shader. Revalidate their resource and instance-state handling before combining them with this candidate. The original game client has not been changed.

## Reproduce

From the wardrobe 3D directory, with Godot 4.8 and Python 3.10+ on PATH, run the base check or add `--egl` for the fragment test on Linux with Mesa, NumPy and Pillow. Use Blender 4.3.2 for the two studies.

```sh
python3 crowd/verify.py --egl
for plate in 111 V405
do
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P crowd/render.py -- "$plate" "/tmp/$plate.jpg"
done
```

The [fixture](test_residents.gd) loaded the 213 close GLBs from design revision `6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa` and checked all 8,223 surface policies, shared material inputs and 639 loop starts. Two copies of 111 shared a jacket material and retained independent colour and marking state. Both distance cuts of 111 retained their original shaders. Of the close surfaces, 2,478 cloth, 1,132 trim and 329 hair slots use 21 additional shared material resources. The remaining 4,284 slots retain their previous shaders. V108 uses an authored atlas and receives phase offsets only.

The [recorded run](evidence.json) assigned 230,000 synthetic IDs round-robin to the sorted plates. It found 209,706 distinct combinations of plate and active dye gains. This count excludes phase, markings and the 1,080 atlas-only cases. Among consecutive assignments to the same eligible plate, 109 pairs had equal gains. Different gains can look alike, especially in shade. This test generates identities without spawning 230,000 scenes. Actual settlement distribution, facial and silhouette variation, animation blending, player hardware performance and a rendered gameplay review are still open.

The optional surfaceless [GLES comparison](verify.py) used the existing [shader harness](../portrait/hero/test_egl.py) on llvmpipe. It compared 324 output planes, including two weather states, against the baseline applied to independently precoloured inputs. The largest RGBA8 difference was zero. This exercises the fragment equations outside the Godot renderer.
