# Current goal

The owner's goal of 1 January 2027. Step A now names AG-12 to AG-14, so water, crowns and grass cannot be left behind in the rest of the world. Steps C and G name the new rows AG-24 to AG-26. Nothing else in the owner's text has changed. The details are in [ART_GAP](../ART_GAP.md).

```text
/goal Make Breathing in the Open look and feel like its concept art, one finished place at a time, then complete docs/MASTER_REQUIREMENTS.md.

DONE WHEN no row in docs/ART_GAP.md is OPEN or READY_FOR_REVIEW (only my explicit approval moves READY_FOR_REVIEW to CLOSED) and `python3 tools/requirements.py --check` exits 0. Print both results before you stop. If something waits on me, name it and do not call the game finished.

READ FIRST: CLAUDE.md, docs/ART_GAP.md, docs/ART_DIRECTION.md, docs/production/PROCESS.md. Look at every target plate and critique picture yourself. Load the gamedev router, then only the skills a batch needs.

FIRST
1. Reopen the record rows ART_GAP lists if they fail it. The number may fall.
2. Save "before" pictures and frame times from fixed player cameras (entry/hero view, street-level view, and close NPC/doorway view per place).

THEN, IN THIS ORDER. Finish one batch and mark its rows READY_FOR_REVIEW before starting the next.
A. Light, sky-to-ground cohesion, water clarity/foam and foliage shading for the whole world: AG-08 to AG-14, and AG-23. Enforce a warm-light / cool-shadow palette matching plates A1–R4 (no muddy grey shadows or raw neon RGB primaries).
B. Old Kettle against D1 and D2: AG-01 to AG-05, AG-07, AG-19, AG-20. Terrain and curved streets first, then plots/walls/yards, then organic houses (swept roofs, eaves, human-scale doors, masked street grass) and background landmarks (aqueduct/chimneys).
C. Kite's End against its image (A4/B4): AG-26, and AG-12 to AG-14 checked again up close.
D. People: AG-15 to AG-17. Fix plastic specular/triangle shading artefacts in shaders (matte cloth/fur, soft stylized ramp + rim light), vary NPC palettes/idle phases, ground feet with contact shadows, and use a narrower portrait FOV (~35–40°) in dialogue.
E. Crow's Rest against F1, Brindlewick against E1, Reedle against G1 and G2, then Leth. Four distinct topologies driven by landform and water, not four recoloured circles.
F. Halls and leaders against L1–L3, K1–K4, and O1/O4: AG-18. Verticality/rafters, scale, directional light shafts, steam, and emissive bounce—not flat box rooms.
G. Towns, biomes and materials: AG-06, AG-21, AG-22, AG-24, AG-25 (including readable material roughness, shoreline/stepped springs Q3, ice depth F3, and zero wild grass poking through floors or streets).
Then the remaining requirements, by dependency.

HOW TO JUDGE
- Put the game picture beside its target at the same size. Write down the three largest differences in silhouette/layout, light/value, and colour/material. Fix them and repeat until what remains is minor detail, not shape, scale, light or colour.
- Verify from all three player cameras (hero, street, doorway), by day, at dusk, at night and in rain. Walk through the place to catch floating geometry, empty cardboard interiors, and grass clipping.
- "It exists in code" is not enough. An effect nobody can see in the picture counts as missing.
- Pause briefly after posting each place's report, or if running unattended, mark rows READY_FOR_REVIEW and proceed to the next batch without closing them. Only my approval closes a row.

VILLAGES
- Replace the circles with organic road/terrace/waterfront layouts. Saved characters, quest givers, jobs, starting points, object IDs, shelter and both dungeon tracks must still work. Migrate them and test with an old save.
- Client and server build from the same deterministic layout code.
- Keep the land's slope. Use steps, retaining walls, stilt foundations and timber decks instead of large flattened terrain discs.

LIMITS
- My MacBook (A18 Pro, 8 GB, no fan) is the weakest computer. Hold 30 fps, p95 under 33 ms at 1280 × 720, after 15 minutes of sustained play (throttled state). Auto-scale detail before dropping below that.
- Keep the engine, renderer and world size. True depth of field and volumetric fog do not exist in this renderer: fake depth and atmosphere cheaply with analytic height/aerial-perspective shaders, additive light-shaft/steam meshes, depth-faded water, and portrait FOV framing.
- Use the character/prop models as they are. ChatGPT owns them: fix shading/normals/roughness in materials where possible, log mesh/rig faults clearly, and do not edit its branch.
- Veyr breathes, creatures never do. Every flame, steam cloud and gust has a physical source.
- Never weaken a test. If a test locks the old circles, explain why before you update it to test the new layout invariants.
- Copy nothing from other games. All project content in English.
- Commit locally on the development branch. Ask before you push, open a PR, publish, spend money or download anything I haven't named.

REPORT in Swedish after each place, in at most ten lines: the picture pair, what I can now do there, rows moved to READY_FOR_REVIEW or reopened, frame time cool and hot (15 min), what still differs from the target, what is next.
```
