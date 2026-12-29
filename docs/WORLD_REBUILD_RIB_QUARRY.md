# The old rescue quarry · 29 December 2026

Later Mac verification is recorded in [The First Windfall](WORLD_REBUILD_PASS_11.md). The original development notes below describe the earlier build.

Source: [353607d](https://github.com/Jtensetti/breating-in-the-open/commit/353607d8026912668960a016639856820eb86865), dialogue: [76a7ef0](https://github.com/Jtensetti/breating-in-the-open/commit/76a7ef0b2b74131067ec3ec28b54aa7bf9aff9a8).

Take the Hullfast freight shaft down. Follow the little lamps towards the Rib Vault. Before the rescue stones, turn left towards the rising quarry rim. The outer road leads past a tower, tall rescue markers and scattered crystal veins; the inner crossing cuts through the old quarry floor beside a forge, store and shelter. Either road rejoins the approach beyond the original stones. Sera mentions the alternate road, but neither taking nor completing her existing job is necessary to explore it. The original job's goal and reward are unchanged.

The shared terrain sampler adds an 18 m rim term and a 13 m quarry depression term, graded along the new paths and yard. The new path and regional recovery footprint use the same local coordinates. Thirty fixed pieces occupy unused site-0 slots starting at 0x300; earlier slot identities remain unchanged. The two paths total 614.02 m in plan coordinates. The nearest new piece centre is 9.61 m from either route centreline; this is not collider clearance. The authored placement test and terrain grade test must still run natively.

Actual reference pixels inspected: [W072](https://github.com/Jtensetti/breating-in-the-open/blob/docs/wow-botw-spatial-references/design/world-reference/wow/W072.jpg), [Z244](https://github.com/Jtensetti/breating-in-the-open/blob/docs/wow-botw-spatial-references/design/world-reference/botw/Z244.webp), and [Veyr's layers](art/layers.webp). The settlement sits below a larger rim landmark, not on a uniform grid. No reference assets copied into the game.

## Verification boundary

JavaScript checked path distances and literal placements; the first placement of one obelisk was moved away from the road before the commit. The new Rust test samples the terrain every two metres and checks grade, layer, clearance mask and regional recovery classification; it has not executed. The existing fixed object count assertion includes the appended quarry ledger. Building entry, actual collision, procedural growth, native compile, lighting, frame time, multiplayer and saves remain unverified. No new interiors, NPCs, wildlife or quests claimed. No physics or chemistry implementation changed.

This run had Linux, Git and the GitHub connector, but DNS prevented a local clone, and no Rust, Godot, Claude, Codex, Sculta or game-dev CLI was found on PATH. The connector used current blob SHAs for the requested development branch only. No additional paid calls or changes to main. No native build or rendered playtest is claimed. The earlier [Pass 10](WORLD_REBUILD_PASS_10.md) records 358 Rust tests and three headless packaged Mac routes for source 8d70bba, not the new quarry commits.

Stage 2 remains open. Next native review: walk both routes, validate slope and colliders, render the approaches and test recovery. This pass is a local Underfold expansion, not a continental rebuild.
