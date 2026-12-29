# Pass 04 · The Crooked Loom, Cairnfall and the Inkwell

29 December 2026 · [Playable source cf4b7dc](https://github.com/Jtensetti/breating-in-the-open/commit/cf4b7dc6fca9496f99723199ede1da3277b22131) on top of 1f24302. Build the client and server together.

## Where to go

- **Sky** — Travel north from Bellwether Downs via Pinchgate. At the Crooked Loom the washing yard still has water, while the drying field has risen above it. Follow the wash bridge to the east ropewalk, climb to the drying terrace or cut through the orchard to the old press. The 626 m span holds 26 walk-in buildings, 16 townspeople and 10 Ragbocks. The two new islands follow the original 178 in the catalogue.
- **The Reach** — In Cairnfall follow the salvaged rail to Drovers' Rest and descend past East Rail Yard to The Low Ferry. Five new buildings and four converted shells have usable doorways. Two more residents share the route with wildlife. A rider can take the road and dismount to explore. Fixed a separate collision mismatch at Old Wick.
- **The Underfold** — Take the freight shaft from Ladles and walk out from the lower quay. The high bank looks down on a brass pump wheel, a partly drowned race and an intake island. Go round dry, wade the crooked shoal, swim or freeze a crossing. Water can fill a flask and extinguish a fire. Mara Chalk wants deepglow from any vein. The yard is accessible without her job. The existing pledge rule for descent and the central raid gate still apply.
- Death on the regional approaches now keeps the traveller near their own station. A returning save at the new basin resolves raised ground and swimming. A regional descent cannot unlock the final raid.

## Art direction and iteration

Studied the pixels of [W022, W074, W085, Z185 and Z243](https://github.com/Jtensetti/breating-in-the-open/tree/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference) at c334cd73 and Veyr's [layers](art/layers.webp), [D1](plates/D1.webp) and [J1](plates/J1.webp) at 1f24302. Used layered settlement silhouettes, canopy scale, water cutting across former workplaces and paths that disappear behind high ground. No reference code or assets were merged.

Codex implemented the changes in an isolated Mac checkout. Claude Code reported `claude-opus-5-6` for the Inkwell design review. The return gallery and dry overlook let a traveller read the water before committing. Two standalone pump studies informed the bronze wheel, open spokes and opal bearings in the runtime mesh. [The final model study](../design/veyr-models/inkwell.sculta) has ten watertight parts. Its renders are model studies, not game frames.

The first rim walk caught a hard landing on an obelisk. Relocating it and a crystal cleared the way. A Cairnfall approach and resident round needed clearance from a vent and an edge. The first pump mesh exceeded its distance budget. Simpler distant spokes retain the 520 and 1,000 triangle limits. A sparse terrain mesh missed the Downs by 1.53 m. Recursive refinement overflowed the stack. Bounded refinement now measures worst sampled near-mesh triangle-centre errors of 0.29 m on the Downs and 0.27 m on the Loom (28,792 and 94,010 turf triangles). These are sampling results, not bounds on every point or a performance sign-off.

## Checks on Apple silicon

- `cargo test --frozen --workspace --lib --bins --no-fail-fast -- --test-threads=2` passed 123 core, 68 client and 105 server tests. The cloth courier covered 2,838.5 m, including four flights and 1,511.1 m on the Loom, visited the press and returned. Peak landing impact was 3.8 m/s. All 581 island actors moved in a 30-second simulation. The Reach tests exercised nine doorways and foot and mounted approaches. The six regional freight runs exercised the shafts, residents, discoveries and return walks. Basin checks included dry and wet travel, flask, fire, ice, saves and three water mesh detail levels.
- `python3 -B -m unittest discover -s tools -p test_textprov.py` passed 5 checks. `python3 -B -m unittest discover -s tools/desktop -p 'test_*.py'` passed 64. The catalogue now expects exactly 180 distinct island names. Archived reports retain their original counts.
- `python3 -B tools/desktop/build_macos.py --godot "$VEYR_WORK/godot"` and `python3 -B tools/desktop/check_macos_archive.py "$archive"` passed. The local ad hoc signed universal archive is `outputs/Veyr-Stage-2-The-Crooked-Loom-macOS.zip`, SHA-256 `a9bce45146457e6e255e3bbb729fbf796b17c9241e982dac311a20caaf0c0401`. The previous package remains intact.
- The night 31–34 status files still ended at south or waiting. Their queue processes were gone. Checked the exclusive lock and open descriptors before testing one fresh world at a time. This run leaves the earlier failures and incomplete batches separate.
- `python3 -B tools/desktop/prova_macos.py --route islander "$archive"` passed 9/9 in packaged Godot 4.8 headless. Checked the catalogue, optional market trade, mill entry, indoor reload with goods and exit on foot.
- `python3 -B tools/desktop/prova_macos.py --route harbours "$archive"` passed 4/4 in packaged Godot 4.8 headless. The pilot climbed to 428.2 m, landed without damage and crossed the spring bridge to the east bank. Archive 31's earlier failure remains on its own record.

## Still open

The two Mac routes use the starting islands. The new journeys were exercised in shared simulation. No rendered game frames, Intel execution, notarization, full campaign replay on this archive or frame-time measurements are claimed. Keep Stage 2 open. Next, walk the three new sites in the packaged client, check the brass wheel from both banks and the old press from the wash bridge, and measure near-mesh arrival cost on the Mac. Compare those frames with the references before judging the art.
