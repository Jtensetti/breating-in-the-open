# Streaming Veyr while the world keeps moving

28 December 2026 · [Stage 2](STAGE2.md) · [Travel measurements](STAGE2_ROADS.md)

A traveller can turn back in mid-dive. The ground beneath them must still be solid, the fire still hot, and the tree someone just felled still gone. Loading the next hillside should never decide whether a hit, landing, trade or harvest happened. A larger map needs a bounded working set on the Mac and an independent simulation on the host.

## What runs today

| Layer | Work and ownership |
|---|---|
| World | The same [movement](../karna/src/kropp.rs), terrain and [material interactions](../karna/src/kemi.rs) drive local and hosted worlds. The host resolves consequences. A client predicts its own movement and reconciles it with the host. A visual mesh cannot grant footing or an item. |
| Nearby life | [Roads and wildlife](../server/src/innehall/roads.rs) use stable identities and local cell queries. The server activates nearby bodies. Long-lived changes belong in world state and character records. A faraway animal does not need an individual animation tick. The region has finite authored boundaries. |
| Ground | The collision cache uses 32 m cells. The [visual factory](../klient/src/terrang.rs) builds 128 m terrain tiles on three Rust workers. Generated terrain, water and prop data come back to the [main thread](../klient/src/lib.rs) for Godot resource and scene changes. The two grids have different lifetimes. |
| Drawing | Terrain has three levels of detail. Grass is batched in spatial groups within a tile. Repeated objects share geometry. Distant tiles omit small props and terrain shadows. Visibility, collision and ownership have separate tests. |

### What changed after the longer rides

The [scheduler](../klient/src/streaming.rs) measures horizontal velocity. At walking and jogging speeds it uses the present position. Above 4 m/s it also considers a point 2.4 seconds ahead, at most one tile away. A 96 km/h glide advances that point 64 m. A 191.3 km/h dive covers about 128 m along its trajectory in that time, less on the horizontal plane. The forecast changes work order and detail within the existing footprint. It does not expand the residency radius.

1. Fill missing tiles within 192 m first. Elsewhere, prefer gaps and approaching detail over reductions behind the traveller. Hold detail for an extra 40 m on retreat to limit churn at boundaries.
2. Allow 12 outstanding jobs in total and only one per layer and tile. A turn, a change in view distance or a descent into the Underfold can invalidate work. Drop replies outside the current set. A first usable mesh can fill a hole while better detail is pending. An obsolete level cannot displace an existing mesh.
3. Process at most three tile installations per frame. Check elapsed time between installations and stop at 2 ms. One expensive upload can exceed that target. Discarding obsolete replies frees slots for new orders without spending an installation.
4. Apply the latest set of removed object IDs when a result arrives. Track changes by identity, including regrowth on one tile and harvest on another in the same tick. Refresh an affected resident batch near the traveller first. This update has its own one-batch allowance. Full tile retirement and GPU work can still cause spikes.

[Graphics settings](../spel/skript/huvud.gd) offer 700, 1,300 and 2,100 m viewing distances, independently of quality. The Underfold caps the radius at 520 m. The detail rings use tile centres and include an edge allowance. Near detail extends 150, 200 or 290 m by quality and drops out more than 90 m above the surface. Medium detail reaches 620 m. The lowest setting draws the 3D view at 75% on each axis with reduced grass and no directional shadows. The two higher settings use full resolution, 2× or 4× MSAA and shadow distances of 80 or 140 m.

## What to build as the content grows

### Stage 3 · Keep play continuous

- **Destination first.** For a portal, room transition or return from a save, prepare the authoritative destination and collision, nearby silhouettes, traveller, interactions and interface before control resumes. Stream ornament, secondary animation and distant gear afterwards. If a necessary asset is late, keep a safe arrival surface and a visible fallback. Never accept damage hidden by a missing warning.
- **Simulation at distance.** Save ownership, timers and meaningful changes when a cell goes quiet. Advance work against world time when it wakes. Activity such as an impact, a spread of fire, a new neighbour or a player entering should wake only the affected cells. Test the handoff with two observers on opposite sides. A lit hearth lifting a wing and water quenching the flame must agree at low and high quality.
- **Measure work in bytes and time.** Add separate counters for queued reads, worker generation, pending upload bytes, time to first useful tile, replacements discarded, time spent freeing nodes and the longest frame. Put ceilings on decoded data and reuse staging buffers. The current job limit bounds job count only. A change to view distance can retire many tiles together.
- **Choose a spatial index by measurement.** Keep regular cells for contacts and nearby terrain. If distant land dominates work, compare a hierarchy of coarse region meshes with the current rings on the same recorded path. A distant coast needs a recognisable profile before it needs individual leaves.

### Stage 4 · Materials, light and image quality

- **Asset packs.** Keep authored assets in Godot exports. If measured patch or seek cost warrants additional packs, use stable logical IDs mapped to versioned assets and independently readable compressed groups by region and use. Share common meshes and materials across islands. Keep mutable save data separate. The CASC and BLTE examples in the design notes motivate indexing and small reads. They are no dependency for Veyr.
- **Background I/O.** Use [threaded resource requests](https://docs.godotengine.org/en/stable/tutorials/io/background_loading.html) for sizeable authored resources. Poll until ready before retrieving a resource. File access and decompression can overlap simulation. Throttle scene changes and uploads on the main thread. A cache hit for a file does not establish that its first draw is cheap.
- **Texture pressure.** Mipmaps filter minified textures. They alone do not guarantee that only selected levels occupy memory. Start with low-resolution material sets and upgrade by screen coverage and approach speed. Retain the previous representation through a turn, evict cold upgrades first and use separate high and low thresholds. Measure actual residency and process memory on the 8 GB unified-memory Mac. Do not count RAM and GPU memory as separate free pools there. No per-mip residency manager is implemented.
- **Draw cost.** Use [visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html) for distant assemblies and [spatial MultiMeshes](https://docs.godotengine.org/en/stable/tutorials/performance/using_multimesh.html) for repeated objects. A single archipelago-wide batch frustrates culling. Reduce distant rig updates, overlapping translucent grass, smoke and redundant allied effects before reducing the visibility of fire, landing edges, hostile attacks or a moving bell.
- **First use.** Test first and repeat draws of fire, water, wet metal, cloth and spell fields after updates. The current Compatibility renderer cannot rely on Godot’s Forward+/Mobile [pipeline precompilation or shader baker](https://docs.godotengine.org/en/stable/tutorials/performance/pipeline_compilations.html). Measure representative material warm-up on each backend before committing to it.
- **Lighting and resolution.** Compare golden hour, PBR roughness, displacement, emissive bloom, water reflections, volumetric light, particles, optional motion blur and grading at fixed exposure on matching routes. Preserve readable silhouettes, correct depth and contact on displaced surfaces. Use [3D resolution scaling](https://docs.godotengine.org/en/stable/tutorials/3d/resolution_scaling.html) with the interface at native resolution. Only use adaptive scaling after showing the GPU limits the frame. Sharpening cannot recover missing geometry.

## Diagnose the hitch before selecting a remedy

| Symptom | Compare on the same route |
|---|---|
| Bare patches during a dive | Time to first tile, oldest job age, skipped replies, horizontal forecast and camera turns. Verify collision independently. |
| Stalls at a harbour | Cold and warm file reads, decode time, main-thread mesh installation, first material draw, shader compilation, frees and server tick time. |
| Blurry surfaces on every return | Upgrade/eviction rates, screen coverage, process memory, GPU allocations and memory pressure across repeated crossings. |
| Busy market slow even while standing still | Actor simulation and animation time, submission count, shadow passes, transparency and 3D resolution. |
| Rubber-banding or missing purchases | Compare world ticks, transport, worker transfer and receipts. Check the same save after reconnect before changing any rendering setting. |

Repeat the Old Kettle road, a reversal above a moving island, the Rift descent and a return to the same bridge. Use cold and warm runs with identical hardware, renderer, quality, resolution, speed and time of day. Record median, p95, p99 and worst frame, plus peak and settled memory. Repeat with another player changing an object out of view. A headless count validates simulation and cache bounds. Only presented frames can show a hitch, an occluded warning or objectionable pop-in.

## Reference scope

The three project research notes cover simulation and chemistry, world organisation and streaming, and asset residency. They informed the design choices above. Descriptions of other games’ internal pipelines remain hypotheses. The [community graphics guide](https://www.reddit.com/r/wow/comments/uiwwaw/guide_how_to_make_world_of_warcraft_look_wow/) suggests useful comparisons of scale, sharpening, AA, shadows, clutter and combat readability. Its settings are not measurements of Veyr. No third-party game content is required.
