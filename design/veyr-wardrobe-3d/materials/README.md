# Veyr wardrobe material library — revision 3

The [source verification](evidence/source-verification.json) records the exact design commit and number of GLBs checked. The library matches all 213 close rigs and the accepted distance cuts in that snapshot by hash. This package never modifies them. It installs surface overrides on the actual imported scenes; rigging, baked animation, dye vertex colours, geometry and authored special shaders stay intact.

## What ships in this checkpoint

Revision 3 expands the shared palette and records 105 exact source-reviewed assignments. All 8,223 close surfaces have a binding or an explicit preservation policy. Of 68 mixed close surfaces, the [optional mask adapter](optional/README.md) has reviewed and at least partly partitioned all 68 using verified triangle dyes (including six partially separated lamellar rows and one three-profile lower-body section), including wing coverts, skin and textiles. Uncertain shared ivory, facial and lamellar regions remain composite; all mixed surfaces remain flagged for art review. The neutral distance slots cover already consolidated geometry. The [V406 exact-source material partition trial](../production/refinement/V406-wing-material/README.md) separately assigns the formerly indistinguishable ivory breast and wing-root polygons, using authored face identity and the atlas. It is an isolated candidate: the current approved registry and 68 mixed close surfaces are unchanged. The staged alternate registry has 67 mixed surfaces; the trial has two extra surface submissions and no rendered hardware performance claim.

- 27 profiles include Foxfolk and Bearfolk sharing a fur map, cut fur trim, cordage, embroidery, shell, foliage and jewels. The values express artistic response curves. Measurements for physical constants would require independent calibration.
- 13 original deterministic 256×256 repeatable data maps. RG = tangent normal XY, B = roughness modulation, A = dye modulation; alpha is data, **not transparency**. No third-party textures. Full RGBA8 mip chains would occupy approximately 4.33 MiB before driver overhead/compression. Import as **linear, channel-packed, repeat/mipmapped data**, no sRGB transform, premultiply or alpha-border fix; do not strip alpha. Engine import configuration must be checked on the actual target renderer. External diagnostic loader uses raw PNG and generates mipmaps.
- One shared opaque shader, discrete UV repeat scales from glTF triangle-area/UV-area ratio, and three shading tiers. Close samples tangent normal + colour/roughness, mid omits normal detail, far/unknown UV skips the detail sample. UV charts were not reauthored, so grain scale/orientation can still be uneven. Material caches share ShaderMaterial/texture resources between actors; individual surface state is stored in geometry-instance uniforms. State is quantized to 8 bits and sent only on change.
- All verified files have hash-checked per-surface bindings. See the [Godot import results](evidence/godot-all.json) for the latest counts by distance, the applied overrides and the preserved surfaces. The importer validated each original material, node, count and tangent/UV presence; stale hashes reject without scene mutation. Matching the registry does not constitute art approval. The binding builder uses the tested Godot 4.8 node spelling for Blender dot-suffixed names (e.g. Folding hood.001 becomes Folding hood_001); semantic names and artist override keys still use the original glTF names. Runtime-name collisions abort generation. This correction was required by both imported 413 hood morph meshes.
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

BRAND is active fire, not permanent char. Charring, corrosion, dirt, snow and liquid coverage require explicit trusted inputs. Do not turn these renderer values into damage, mass, conductivity or temperature; the simulation remains authoritative. No weather or chemistry state replicates from this code; provide it from the real game. The [six fitted elf hair profiles](../response/live/elf-hair-fit.md) have sampled pair evidence. All other contact relationships require separate validation. Use `material_mechanics.gd` to register a **manually calibrated** chain with a real guard and a contact pair with measured effective mass; see tests for a synthetic example.

For engine export, package the JSON files explicitly (non-resource export filter) and the maps as imported texture resources or raw source data. Review the renderer support for per-instance shader uniforms and imported data map settings. Do not automatically switch a material to the custom shader when the imported source has additional/unsupported attributes.

## Optimization measurements

The [optional merge](SKIN-BATCH.md) reduced the number of visible mesh surfaces from 8,223 to 2,008 in the close inventory. This test kept the optional two-tone adapter off. The merge retains the originals for detachment and increases geometry memory. The [crowd benchmark](CROWD.md) checks CPU animation and skeleton evaluation separately from rendering. In the 213-actor test, median wall time went from 3.234 ms to 3.207 ms and p95 from 3.876 ms to 3.585 ms. Host noise and block order matter. See [measurements](evidence/crowd-cpu.json) for all sizes, including the small 30-actor p95 regression.

## Reproduce

From the wardrobe directory, Python 3 + NumPy + Pillow and Godot 4.8:

```sh
python3 materials/build_library.py --root "$PWD"
python3 materials/tests/test_semantics.py
godot --headless --script "$PWD/materials/optional/test_masks.gd" -- "$PWD"
python3 materials/tests/verify_registry.py
godot --headless --script "$PWD/materials/tests/test_mechanics.gd"
godot --headless --script "$PWD/response/live/test_live_layer.gd"
# With a real graphics backend/display (NOT --headless):
godot --script "$PWD/materials/tests/test_render.gd" -- "$PWD" /tmp/veyr-material-render
```

After each new accepted distance pair, rebuild the bindings and rerun `verify_registry.py`. It matches the registry, GLB digests, material slots and Godot imports. To refresh the evidence, supply `--save-evidence` with the full source commit whose registry is being checked. Review the diff before publishing.

The test_render script captures two actual Foxfolk instances before and after independent state changes and tests left/right pixel differences; it refuses dummy rendering. It could not be run with a graphics display in this environment. Blender render proxy uses the exact maps/coefficient values in an existing staged group scene, not Godot shader compilation or a gameplay capture. See `tests/render_skeld.py`. The proxy has no live weather state, no fur groom, no geometry improvements, and no screen-space weather VFX.

## Release gates still open

1. **Art:** review queued fallback and mixed areas, author per-face semantic masks where original material identity was lost; individually review the entire wardrobe from actual gameplay distances. PBR microstructure does not add fur fibers, hair cards, feathers, creases, silhouette detail, displacement, anatomy or higher quality terrain.
2. **Runtime:** shader compilation on actual target GPU and each supported renderer, numerical/pixel isolation, wide dynamic weather, clipping and collision geometry for every approved secondary chain. Connect Kärna state, fixed simulation units and audio to game client through a reviewed integration.
3. **Performance.** Use the [quality registry](../production/quality-status.json) for current distance coverage. Validate the remaining pairs at 40 and 120 metres. Profile the LOD switch in a real mixed crowd with shadows, materials and animation. Record rendered frame time, draw calls, memory, transitions and per-platform budgets.
4. **Shipping.** Client integration, renderer verification, visual sign-off and hardware testing remain separate gates.
