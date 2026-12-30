# Veyr wardrobe material library v1 — production pipeline checkpoint

**Source:** design branch `9ccfbb1b50559a7d626c5e7812ae6100ae176abe`. The 213 close GLBs and both released V121 distance GLBs match the source registry byte-for-byte. This package never modifies them. It installs surface overrides on the actual imported scenes; rigging, baked animation, dye vertex colours, geometry and authored special shaders stay intact.

## What ships in this checkpoint

Visual revision 2 adds broader grain and stronger material-specific microstructure after the first offline group review. It retains the same physical-response coefficients and source binding identities. This remains a material pass, not a reconstruction of high-detail geometry.

- 21 parameters/presets (neutral fallback, skin, Foxfolk/Bearfolk variants of one shared fur map, hair, feather, scale, wool, linen, canvas, silk, leather, metal, ceramic, wood, rubber, eyes, membrane, glass, emissive, composite). These are artistic normalized first-pass values, not measured physical constants.
- 13 original deterministic 256×256 repeatable data maps. RG = tangent normal XY, B = roughness modulation, A = dye modulation; alpha is data, **not transparency**. No third-party textures. Full RGBA8 mip chains would occupy approximately 4.33 MiB before driver overhead/compression. Import as **linear, channel-packed, repeat/mipmapped data**, no sRGB transform, premultiply or alpha-border fix; do not strip alpha. Engine import configuration must be checked on the actual target renderer. External diagnostic loader uses raw PNG and generates mipmaps.
- One shared opaque shader, discrete UV repeat scales from glTF triangle-area/UV-area ratio, and three shading tiers. Close samples tangent normal + colour/roughness, mid omits normal detail, far/unknown UV skips the detail sample. UV charts were not reauthored, so grain scale/orientation can still be uneven. Material caches share ShaderMaterial/texture resources between actors; individual surface state is stored in geometry-instance uniforms. State is quantized to 8 bits and sent only on change.
- All 215 released mesh assets have hash-checked per-surface bindings. 8,227 surfaces (including four distance surfaces), 8,087 overrides, 140 authored special surfaces intentionally untouched. The importer validated each original material, node, count and tangent/UV presence; stale hashes reject without scene mutation. Matching the registry does not constitute art approval.
- Names/race and original hardware are inputs to semantic assignment. Some authored sections contain more than one physical material; no shader can reconstruct missing semantic masks from a flattened dye alone. Review records are in `evidence/review-queue.json`; unresolved opaque areas stay at conservative neutral treatment, special transparent/emissive/atlas surfaces are preserved. Source-reviewed exact overrides are recorded in `overrides.json`, with SHA, original material and reason. Never silently update a stale override. Use per-face mask authoring for mixed sections (e.g. ivory + leather lamellar).
- `material_mechanics.gd` bridges the same material parameters to **explicitly fitted and guarded** secondary bone chains and contact cues. Shared material flexibility, absorbency and damping tune the bounded additive driver; freeze still holds the previous secondary bend. No registration from a heuristic mesh name. Existing no-profile calls retain prior behavior. Metal, fur or fabric contact produces different cue/damping through the existing driver. No sound recording, injury, gameplay chemistry or collision geometry is fabricated.

## Bind to an imported actor (Godot 4.8)

Create **one** library per world, use the exact source SHA-256 from the validated asset registry, and call before placing an actor. If loading from external GLB bytes, compute once at ingest, e.g. `FileAccess.get_sha256(path)`; do not hash every spawn. Do not fork a copy of the shared assets per NPC.

```gdscript
const Materials = preload("materials/library.gd")
var materials := Materials.new() # shared
# actor is a generated/imported GLB scene, source_hash is independently verified.
var bound := materials.bind(actor, "711", "close", source_hash)
if bound.is_empty():
    push_error(materials.last_error)
    return
# Normalized authoritative display state (wet, frost, snow, char) and (dirt, corrosion)
materials.set_state(bound, Vector4(0.7, 0.3, 0.0, 0.0), Vector2(0.2, 0.0))
# Alternatively, consume existing BLOT/FRUSEN status bits:
materials.set_kemi_flags(bound, current_flags, snow, char_amount, dirt, corrosion)
```

BRAND is active fire, not permanent char. Charring, corrosion, dirt, snow and liquid coverage require explicit trusted inputs. Do not turn these renderer values into damage, mass, conductivity or temperature; the simulation remains authoritative. No weather or chemistry state replicates from this code; provide it from the real game. No live profile for the 213 models has been certified for collision-safe material wind. Use `material_mechanics.gd` to register a **manually calibrated** chain with a real guard and a contact pair with measured effective mass; see tests for a synthetic example.

For engine export, package the JSON files explicitly (non-resource export filter) and the maps as imported texture resources or raw source data. Review the renderer support for per-instance shader uniforms and imported data map settings. Do not automatically switch a material to the custom shader when the imported source has additional/unsupported attributes.

## Reproduce

From the wardrobe directory, Python 3 + NumPy + Pillow and Godot 4.8:

```sh
python3 materials/build_library.py --root "$PWD"
godot --headless --script "$PWD/materials/tests/test_all.gd" -- "$PWD"
godot --headless --script "$PWD/materials/tests/test_mechanics.gd"
godot --headless --script "$PWD/response/live/test_live_layer.gd"
# With a real graphics backend/display (NOT --headless):
godot --script "$PWD/materials/tests/test_render.gd" -- "$PWD" /tmp/veyr-material-render
```

The test_render script captures two actual Foxfolk instances before and after independent state changes and tests left/right pixel differences; it refuses dummy rendering. It could not be run with a graphics display in this environment. Blender render proxy uses the exact maps/coefficient values in an existing staged group scene, not Godot shader compilation or a gameplay capture. See `tests/render_skeld.py`. The proxy has no live weather state, no fur groom, no geometry improvements, and no screen-space weather VFX.

## Release gates still open

1. **Art:** review queued fallback and mixed areas, author per-face semantic masks where original material identity was lost; individually review the entire wardrobe from actual gameplay distances. PBR microstructure does not add fur fibers, hair cards, feathers, creases, silhouette detail, displacement, anatomy or higher quality terrain.
2. **Runtime:** shader compilation on actual target GPU and each supported renderer, numerical/pixel isolation, wide dynamic weather, clipping and collision geometry for every approved secondary chain. Connect Kärna state, fixed simulation units and audio to game client through a reviewed integration.
3. **Performance:** distance meshes exist for only V121. Shading LOD alone does not reduce geometry, draw calls or skinning cost. The close catalog has thousands of primitive surfaces, so share materials, then consolidate compatible skinned surfaces, preserve face masks, validate 40m/120m silhouettes and animation, and capture 30/100/213 actor CPU/GPU p95 frame time, draw calls, texture/VRAM usage and visual transition QA on representative shipping hardware. No GPU or crowd timing was measured here.
4. **Shipping:** this is a design-branch checkpoint, not a game client release. Do not label production-ready or reopen the game portal based on headless, synthetic or offline visual checks.

