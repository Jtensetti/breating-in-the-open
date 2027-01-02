# Consolidated wardrobe skins

Use this optional preparation step on immutable, material-bound close characters that do not need independent garment visibility. One batcher can serve many actors. Invoke it during asset preparation or a loading screen since it reads mesh arrays and uploads geometry.

```gdscript
const SkinBatch = preload("materials/skin_batch.gd")
var batcher := SkinBatch.new()  # shared across all actors

# First call the existing materials.bind and handle binding failure.
var batch := batcher.attach(actor, binding)
# An empty batch leaves the original material-bound geometry in place.
# Send weather through the same binding as before.
materials.set_state(binding, weather, wear)
# Before fitting, hiding, reparenting or changing individual garments
if not batch.is_empty():
    batcher.detach(binding)
```

The merger retains the original Skeleton3D, skin, identity attachment transform and mesh settings. It concatenates indexed triangles sharing the exact same opaque wardrobe material resource. It leaves unsupported nodes in place, including blend shapes, material overlays, authored special surfaces, nonidentity attachments, per-mesh LODs, unsupported vertex channels and shadow proxies. It declines actors with animation tracks outside skeleton bone transforms. Hundreds of interchangeable actors can reuse the merged geometry if their instanced scenes reference the same immutable Mesh and material resources. A bounded weak cache uses those resource identities. Detach first and call `clear_cache()` before in-place source edits.

The original mesh nodes remain hidden while active. This trades extra mesh memory for reversible fitting and fewer visible surfaces. The optimization can alter occlusion and culling granularity. For a character that needs frequent independent garment changes, retain the original layout. Runtime instance uniforms remain local to each actor and are restored on detach. There is no change to imported GLBs or game client behavior until a host opts in.

## Audit

From the wardrobe directory, run `python3 materials/tests/run_skin_audit.py` with Godot 4.8 available on PATH or choose `--godot /path/to/godot`. The output is `materials/evidence/skin-batch.json`. Regenerate when the source models or material bindings change. Each GLB is checked against the material registry at import. The report includes hashes for the relevant scripts, bindings and profiles.

The audit checks every transferred position, dye color, UV, bone index and skin weight, every rebased triangle index, source-to-output ranges, material identities and all protected surfaces. Godot re-encodes normals and tangents during ArrayMesh construction. The suite measures normal vector and tangent component error with a ceiling of 0.0002. All five clips advance for each source rig at 41% of their duration. For each merged source surface and each clip a corresponding point is independently skinned from the original and the merged arrays. The suite checks reversible detachment, independent wet and dry uniforms on two actors sharing a mesh, transformed-node exclusion and refusal of a fixture containing a non-bone animation.

Read the before and after counts as visible surfaces across individually imported characters. Actual GPU submission counts depend on visibility, passes, renderer and scene layout. Measure GPU and CPU time, memory, draw calls, shader pixels, culling and transition behavior on shipping hardware before enabling this path by default.
