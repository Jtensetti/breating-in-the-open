# World rebuild pass 03 — Regional freight shafts

Base: `b688892fd12d0457c7082f8aa223d3158a1a4b36`. Reference images inspected directly: [Z181](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/botw/Z181.webp) (ruined crossings, cliff and distant waterfall); [W085](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/wow/W085.jpg) (inhabited terrain at multiple heights); [Veyr layers](art/layers.webp) (vertical connections and illuminated lower settlements). The design choice is to make the lower world accessible from inhabited regional harbours, rather than a single central entrance.

## Implementation
- Six bidirectional mechanical freight shafts at Hullfast, Pillowbank, Easting, Greasewater, Ladles and White Pippin. Existing sky-to-harbour routes now connect to the six deep excursions through the same authoritative interaction and save path as the original stations. Allegiance remains required for descent.
- Six 12 m pressure pockets, flattened station landings blended into the surrounding rock, vegetation clearance and graded northern approach lanes matching the southern ones. Paired lamps and boundary rings (96 new fixed objects) reuse existing assets and reserve separate slots.
- Client station meshes, map destinations, shelter circles, location names and contextual interaction prompts use the shared station table.
- The four-pillar central passage remains necessary to start the final raid; regional shafts do not open it. Existing raid rejoin path and central station indices remain unchanged.
- Added a core station/ID regression and expanded the existing server station interaction test to all eight station pairs.

## Evidence and limits
Pinned source files were edited in an isolated in-memory checkout; exact replacement anchors, shared text keys and all 96 proposed IDs were checked before the atomic commit. The tests were authored, not executed. This environment has no verified Mac, Godot, Rust compiler, Claude Code Opus 5.6, Codex or Sculta access. No rendered gameplay, compilation, model invocation or successful runtime tests are claimed. No new costs or main-branch changes. The terrain grades change existing local northern terrain; load an existing save and check footing in the actual game before distribution. Client and server must be rebuilt from the same commit.

Next: compile, walk both directions through every new station and excursion, verify the final raid gate and pressure markers in a graphical playthrough, then develop larger inhabited terrain and interiors rather than more station variants.
