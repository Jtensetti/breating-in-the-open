# Pass 07 · One Chair Too Many

29 December 2026. [Playable Mac source](https://github.com/Jtensetti/breating-in-the-open/commit/a362cfd94cdd4fdec77533367d3c46a41ca7bb98) follows the reviewed pass 06 tip `6aa9c75`. [The later rail and chart changes](https://github.com/Jtensetti/breating-in-the-open/commit/2fbca04079146a32125794a837c18d0be0643990) are in source only. Keep the two sets of evidence separate.

## Where to go

Walk a few steps west of the Tuning Gate on **Kite’s End**. Look for an ochre rail with brass on both faces. Stand beside it and read the field note. There is a gap in the third pair of screws. Mara Finch, the sailmaker, has a receipt. Asking about it leaves the compass alone.

Etta Brill keeps the register beside **the Low Ferry** in Cairnfall. From the slip, take the upper return at Split Quarry. Jude Snow works at Wedge House. A break in the trench leads to a discarded casting. The smithy and the byre both have working doors.

At **Ladles**, the freight cage descends to the Inkwell. Follow the lamp road to the pump and look down from the gallery. Wade out to the schoolroom. Look at the chair or stand under the bell rope. These discoveries can precede meeting Etta. She accepts either one alongside the rail inscription. The existing regional descent rules still apply. The investigation adds no pledge, compulsory job, route or travel power.

Personal notes survive declining and returning. Each traveller can collect one payment. The lamp belongs to the world. In the later source, lighting it also brings Mara’s work back to the rail. Twenty-eight short strips of salvaged sailcloth pick up the light twice each. After a pause, the long strip catches it once. Visitors see the same roll call without inheriting the investigator’s notes. Reduced motion keeps the cloth still. One nearby MultiMesh carries the strips, with a 42 m display limit and a 48 m release distance.

Elsewhere, take either side of **the Crooked Loom** to the old weaving frame or ride the watch fire on an open wing. Below **Pillowbank**, the high path at the Green Lid climbs through the mushroom canopy. There is enough deadwood above the glade to help Merrin without cutting the living stems. The drying hearth can lift a wing back over the caps. **White Pippin** has a separate orchard walk behind the retaining wall of the Long Cell.

## Continuity and references

- [The school](LORE.md#one-chair-too-many), [the receipt and Calder’s list](SCREENPLAY.md) and [the environmental clues](ENVIRONMENTAL_STORYTELLING.md) place the original hall at The Drowned Bells. This pass uses a **full-size reconstruction** in the flooded pump yard, based on the floor cast. The source follow-up explains that choice, names the buyer on the receipt and distinguishes Mara Chalk from Mara Finch. The ZIP still describes the room as the original and wrongly attributes the purchase to Mara. The original lake, diver, counterweight, salvage and variable water level remain open.
- Inspected [W054](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W054.jpg) for the narrow shore framed by broken uprights and [Z266](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/botw/Z266.webp) for the change from an exposed bridge to a cloth-lined court. At the same reference commit the regional reviews used W097 for the ridge edge, W090 for the quarry approaches and W074 for the deep canopy. [Veyr A4](https://github.com/Jtensetti/breating-in-the-open/blob/2b80724e7d9f1466bebc9ab9b0691f38b8e3a50b/docs/plates/A4.webp) informed the forked gutter ends, pale uprights and brass. No outside asset or branch script was imported.
- Claude Code reported `claude-opus-5-6` for the story review. Codex integrated and tested the regions. The four-view [school model](../design/veyr-models/school.sculta) study informed the proportions. It is separate from the procedural client mesh.

## Mac evidence at a362cfd

[Recorded package runs](stage2/mac-school-20261229.txt)

Apple silicon, Godot 4.8.0, local ad hoc signed development ZIP. Local filename `outputs/Veyr-Stage-2-One-Chair-Too-Many-macOS.zip`. SHA-256 `258ae049e4eca6000c7da4150ae14a0682b149d0ed4ca031422b589814a81942`.

- `python3 -B tools/desktop/build_macos.py --godot "$VEYR_WORK/godot"` and `python3 -B tools/desktop/check_macos_archive.py "$ZIP"` passed. Verified both architectures of the client, server and extension, payload, guides and strict signature after unpacking. Runtime tests used arm64 only.
- Each launch used `python3 -B tools/desktop/prova_macos.py --route NAME "$ZIP"` under the exclusive night lock. Read the four status files before each launch. Their last lines were RUN south, WAIT, WAIT and WAIT. The old processes were gone and only the new queue wrapper held the lock. The old mill and harbour failures and the pending archive 32 → 34 → 32 rehearsal remain separate.
- `school` passed 6/6 in 42.1 s. Finch arrived without evidence, read the rail on foot, left the clerk and job unknown, rejoined outside, asked Mara about the receipt and switched to a second character with no inherited clue.
- `revisit` passed 9/9 in 125.1 s. The pilot reached Reedwake, launched on cooking fire alone during quiet pressure, landed without damage twice and crossed the bridge again as the same unpledged traveller.
- `genomspelning` passed in 880.1 wall seconds at 4×. The same pilot visited Old Kettle, cleared the Bellfoundry and all four pillar encounters, forged and equipped the three items, went through the Rift into the Underfold and cleared The Last Exhalation. The final report recorded zero Sighs and four hearts. This was an automated local journey. It did not visit every optional location.

## Simulation and failure history

- `cargo test --frozen --workspace --lib --bins --no-fail-fast -- --test-threads=2` passed 129 core, 70 client and 115 server tests. The compiler reported unused `ALLA_OBJEKT` and `valt`. The two wet aisle approaches, either discovery order, register conversation, abandoned investigation, journal restoration, one reward per traveller and shared lamp were exercised in simulation. The Mac school pilot covers only the opening.
- The first rail forced a climb on the bridge approach. Moving it 3.8 m west restored both directions and kept the clue off the direct route. A line-of-sight ray could cross the thin roof. The hall now uses the finer partition interval while keeping the rope opening clear.
- On the Loom, trimmed Bronwen’s overlong reply, cleared doorways, repaired actor rounds and gave the discarded loom its own object type. A 2,070.4 m coast and ridge walk crossed ten doorways in 1,626.3 simulated seconds. Fire lifted the wing 12.69 m. All 592 island actors moved in 900 ticks, including 37 on the Loom. Near turf fell from 106,240 to 88,268 triangles under the unchanged 100,000 budget. Maximum sampled height errors were 0.26 m overall and 0.20 m on stone.
- Regraded the ferry approach and moved the register clear of riders. The 1,592.5 m quarry, 3,002.4 m ferry and 830.7 m Weighing Shelf journeys passed on foot and mounted. The first drying shelf barely cleared the canopy. Raising it 4 m yielded 3.6–4.2 m clearance in five pressure conditions, all with 1.9 m/s touchdown. All six lower quay round trips passed, including separate checks for pressure recovery and buried saves.
- `python3 -B tools/textprov.py` passed 558 labels, 57 name pairs, 38 jobs and 180 island stories. `python3 -B -m unittest discover -s tools/desktop` passed 64. `python3 -B -m unittest discover -s tools -p test_textprov.py` passed 5. `sculta lint --json design/veyr-models/school.sculta` passed. The quad study used `sculta eval --strict --critique --profile visual --scene --render loom-hall-fit.png --view quad --size 720 < design/veyr-models/school.sculta`.

## Follow-up at 2fbca04

The Mac offloaded the temporary checkout’s Git pack. A fresh isolated clone at the same upstream revision passed `git fsck --strict --no-dangling`. All 38 changed files matched the built checkout byte for byte and all other index entries matched. The initial headless editor import returned cache errors. A standalone executable copy exited 137. A complete isolated Godot bundle and fresh editor cache imported the project cleanly. The Rust toolchain was also offloaded. The compiler launcher exited 137 and direct invocation returned permission denied. The later Rust changes were checked as string literals only and have yet to be recompiled.

Using the verified package’s native extension, the updated scripts and an isolated project, ran `godot --headless --audio-driver Dummy --language en --path project --quit-after N res://prov/SCENE.tscn`. These scenes did not launch a server.

- `roll_call`, N = 300, passed 9,536 checks with a synthetic host. First runs exposed the outside tails clipping the posts and the long strip intersecting its support. Recut the spacing and hang angle. Waiting for the audio autoload to stop cleared the shutdown warning.
- `people`, N = 5,000, passed 72/72 with fixture records, including all 38 voices and Mara’s three replies. `textprov.py` caught a missing placeholder declaration for the lower quay. After registering it, all 559 labels passed and the five checker tests passed again.
- `atlas`, N = 14,000 and `--max-fps 100`, passed 8,974 checks with native map data. The previous run failed 12 of 7,270 because the sealed chart test expected only one point. The new assertion requires the exact public list, all six works and six quays, and no remote dial while sealed. Reaching a regional quay no longer reveals the dial. **Fit route** frames a marked deep site and its serving quay without changing the bearing. Checked three canvas sizes, four type scales and both Rift states.

## Next

Restore the native toolchain in an unsynchronised build directory, rebuild both architectures and replay the latest scripts with the compiled dialogue. Take the same traveller from the rail through the Ladles descent and back to Etta, then observe the cloth with a second client. Compare rendered frames at the bridge, Wedge House, the pump and the canopy in a permitted graphical session. Check the screw spacing, boots in the aisle, water contrast, cloth visibility and frame times. There is no rendered gameplay, Intel runtime or notarisation verdict for this pass. Stage 2 remains open.
