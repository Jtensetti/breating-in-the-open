# Pass 08 · The Buried Mill's two banks

29 December 2026. Source implementation based on 5e3b34a. The centre of this pass is Greasewater's existing regional descent, not a new progression gate.

Follow the lower quay to Edda Soot's mill. Two joined routes now run around the old works: the upper court rises behind the retaining wall and a lower dry race cuts through the yard. Both return to the old lamp road. The inner route crosses the circuit's ends rather than dead-ending. The old mill and Edda's timber job are retained. The new objects include a timber snag, hearths, mineral veins, retained walls and existing building types; their interior interaction is not claimed. A group of four surviving delivery markers above the mill and Bronwen's revised Crooked Loom conversation connect the former industry to the other two layers without adding a compulsory quest or teleport.

Reference pixels examined: [W054](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/wow/W054.jpg) (broken uprights framing the view, shoreline, trees hiding the next path) and [Z170](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/botw/Z170.webp) (wide grass foreground, dispersed buildings, long-distance silhouettes and distinct ridge levels). Read LORE and the world rebuild brief and pass 07. No reference assets imported. Existing terrain/physics and harvest object types are reused. Consulted Game Development Studio; its CLI is absent.

## Executed source checks

- The upper circuit measures 270.5 m in local plan coordinates; its inner branch measures 131.7 m.
- 27 new underground object centres are at least 9.26 m from either path. Existing parsed mill object centres are at least 15.25 m from both paths. These are centre-distance checks, not collision/mesh clearance guarantees.
- New objects have their own slot range starting at 0x2c0, and the surface remnants start at 0x2e0. Existing slot assignments are unchanged. Existing objects-count test adjusted, new shared simulation test authored to exercise the actual descent, both routes, pressure and return ascent.
- The same footprint participates in clearing procedural growth and regional recovery. Existing pressure and chemistry code is unchanged.

## Limitations

The execution environment is Linux; github.com does not resolve for a local clone, and cargo, rustc, Godot, Claude Code, Codex, Sculta and game-dev are not on PATH. Edits are staged from an immutable Git commit and pushed via GitHub rather than a Mac checkout. No compiler, rendered gameplay, Mac build, Claude model invocation, Astra Pro identity, Ponytail execution or Sculta render is claimed. No costs incurred intentionally and no main changes. The new physical test has not run. Verify terrain joins, object collision, pressure/saves, native rendering, and return to the quay; do not treat the source check as proof. This is a mill-region expansion and narrative connection, not a continental rebuild or a new sky settlement. Stage 2 stays open.
