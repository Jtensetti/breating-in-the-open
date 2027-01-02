# Optional portrait fibre weather

Keep the shader and both scripts together. In Godot 4.8 load a portrait GLB at
one metre per unit with its source vertex order, UV channels and skin intact.
Use one controller per actor and reuse the world's shared materials library.

```gdscript
var fibres = preload("portrait_fibres.gd").new()
var library = preload("../materials/library.gd").new()
# record is this model's entry in portrait.json. Hash the exact loaded portrait.
var ok = fibres.bind(actor, record, FileAccess.get_sha256(glb_path), library)
if ok:
    fibres.set_kemi_flags(flags, snow, char_amount, dirt, corrosion)
    fibres.step(delta, air_world, actor_velocity)
```

Bind once before display. A matching cardless portrait succeeds as a no-op.
On failure leave the imported material in place. The controller checks skin,
material, vertex layout and available length data before installing a local
override. It reuses the atlas, vertex dye, two-sided cutout and source threshold.
Call `unbind()` before recycling the actor to restore the override and bounds.

Refresh weather on change. Alternatively use `set_state(Vector4(wet, frost,
snow, char_amount), Vector2(dirt, corrosion))` with unit values. BLOT and FRUSEN
are bits 2 and 4. Char is accumulated separately. Fibres ignore corrosion.
The coefficients come from the shared hair, feather, fox or bear profile.

Call `step` after animation with seconds (0 to 0.25) and world velocities in m/s,
including carrier motion. Reset with `reset_motion()` after seeks or teleports.
Wetness damps motion. Full frost holds the last world offset. Only tip vertices
move, with inward normal motion removed. At unit scale the nominal cap is
3 mm or 30% of the shortest bind-pose side segment, whichever is smaller.
UV2.x stores that segment length divided by 10 mm, capped at one.
Legacy cards without UV2 share the mesh minimum.

Run from the 3D wardrobe directory with the generated GLBs and portrait.json together.
Append plate codes after the materials path for a subset.

```sh
godot --headless --script "$PWD/portrait/test_portrait_fibres.gd" -- "$PWD/output" "$PWD/materials"
```

This tests real imports, binding, parameters, state transitions and cleanup.
It does not measure rendered alpha, collision clearance or GPU performance.
The effect is visual and does not change gameplay physics or chemistry.
