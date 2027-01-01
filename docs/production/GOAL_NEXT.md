# Next goal

Paste the block into Claude Code. It replaces the earlier goal. The details are in [ART_GAP](../ART_GAP.md).

```text
/goal Make Breathing in the Open look and feel like its concept art, one finished place at a time, then complete docs/MASTER_REQUIREMENTS.md.

DONE WHEN no row in docs/ART_GAP.md is OPEN and `python3 tools/requirements.py --check` exits 0. Print both results before you stop. If something waits on me, name it and do not call the game finished.

READ FIRST: CLAUDE.md, docs/ART_GAP.md, docs/ART_DIRECTION.md, docs/production/PROCESS.md. Look at every target plate and critique picture yourself. Load the gamedev router, then only the skills a batch needs.

FIRST
1. Reopen the record rows ART_GAP lists if they fail it. The number may fall.
2. Save "before" pictures and frame times from fixed player cameras, one per target.

THEN, IN THIS ORDER. Finish one before starting the next.
A. Light for the whole world: AG-08 to AG-11, and AG-23.
B. Old Kettle against D1 and D2: AG-01 to AG-05, AG-07, AG-19, AG-20. Terrain and streets first, then plots, then houses.
C. Kite's End against its image: AG-12 to AG-14.
D. People: AG-15 to AG-17.
E. Crow's Rest against F1, Brindlewick against E1, Reedle against G1 and G2, then Leth. Four different plans, not four colours.
F. Halls and leaders against L2 and K1 to K4: AG-18.
G. Towns and materials: AG-06, AG-21, AG-22.
Then the remaining requirements, by dependency.

HOW TO JUDGE
- Put the game picture beside its target at the same size. Write down the three largest differences. Fix them and repeat until what remains is detail, not shape, light or colour.
- Use the normal player camera, by day, at dusk, at night and in rain. Walk through the place as well.
- "It exists" is not enough. An effect nobody can see in the picture counts as missing.
- Show me the pair after each place. My approval closes its art. Work on the next place while you wait.

VILLAGES
- You may replace the circles. Saved characters, quest givers, jobs, starting points, object IDs, shelter and both dungeon tracks must still work. Migrate them and test with an old save.
- Client and server build from the same layout code.
- Keep the land's slope. Use steps, walls and timber decks.

LIMITS
- My MacBook (A18 Pro, 8 GB, no fan) is the weakest computer. Hold 30 fps, p95 under 33 ms at 1280 × 720, after 15 minutes of play. Lower detail by itself before dropping below that.
- Keep the engine, renderer and world size. Depth of field and volumetric fog do not exist in this renderer. Write small shaders where a target needs them.
- Use the models as they are. ChatGPT owns them: log faults, do not edit its branch.
- Veyr breathes, creatures never do. Every flame, steam cloud and gust has a source.
- Never weaken a test. If a test locks the old circles, explain why before you change it.
- Copy nothing from other games. All project content in English.
- Commit locally on the development branch. Ask before you push, open a PR, publish, spend money or download anything I haven't named.

REPORT in Swedish after each place, in at most ten lines: the picture pair, what I can now do there, rows closed or reopened, frame time cool and hot, what still differs from the target, what is next.
```
