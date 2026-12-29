# Pass 06 · The ridge road and the eastern terraces

29 December 2026. Source implementation on top of 2b80724, in an isolated branch.

## Explore

- **The High Drift — the Crooked Loom.** From the drying field, take the northern ridge road past the inspection houses and survey tower, descending through the eastern slopes to the ropewalk. The new crest adds up to 19 m of local relief. Five house-type objects reuse existing building meshes and interaction rules; the remaining objects are supplies, lamps, trees and markers. Four further folk rounds and two wildlife rounds are requested by the existing surveyed-path system. Bronwen describes the alternative route.
- **The Reach — the Weighing Shelf.** Above Cairnfall's drowned bridge, a new dry road joins the two ends of the high descent. A graded yard with remnants of the old weighing house, cargo and the signal stone forms a named destination. Two workers have separate conversations about the abandoned scale and present-day herding. The old passage and quarry remain available.
- **The Underfold — the Long Cell.** Follow the eastern orchard walk beneath White Pippin, behind the tall fungal crowns and around the abandoned retaining walls. It climbs gently in local coordinates and returns to the central work lane. A former shelter, harvestable crystals, lamps and scattered supplies give a reason to take the longer walk. Rowan mentions the route; it is not gated by the optional job. Regional lifts and the existing raid rules are unchanged.

## Source evidence

Read the world rebuild brief, world atlas, lore and prior implementation reports. Inspected actual pixels of [W093](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/wow/W093.jpg), [Z142](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73/design/world-reference/botw/Z142.webp) and [Veyr's three layers](art/layers.webp). W093 shows how a path above a valley changes the relative scale of the traveller and the surrounding walls; Z142 makes the approach and threshold part of a building's silhouette. These informed the higher return roads and the separated inspection tower. No reference images were included in the game. Existing mesh types, terrain samplers and actor rounds were reused following Ponytail and Game Development Studio guidance.

JavaScript static checks executed against the authored source fetched back from GitHub:

| Route | Plan length | New objects | Minimum new object-centre distance to route |
|---|---:|---:|---:|
| Ridge road | 335.1 m | 15 | 9.39 m |
| Weighing Shelf | 167.2 m | 9 | 9.70 m |
| Long Cell walk | 231.0 m | 16 | 6.92 m |

The sampled ridge road and all its new object centres were at least 25.77 m inside the existing coastline. The ridge road clears parsed old object and tree centres by at least 6.67 m, the Weighing Shelf clears parsed literal old object centres by at least 22.49 m. Literal Cairnfall object slots were unique. Underfold objects use fresh slots 0x2a0 onwards; the prior object-count assertion includes them. The Cairnfall conversation test now includes the two new voices. These checks are two-dimensional source checks, not physical collision tests or proof that the actor survey finds viable rounds.

## Still open

The available execution environment is Linux, not the Mac, and cannot resolve github.com for a local clone. Cargo, rustc, Godot, Claude Code, Codex, Sculta and game-dev CLI were not found on PATH. The source was edited in an isolated GitHub branch; no invocation of those models or tools, compiled build, new mesh, rendered gameplay, Mac playtest, or performance measurement is claimed. No new services or dependencies were purchased. Existing interior rules were reused, not independently verified. Run the actual client and server tests before packaging. In particular verify the ridge terrain mesh budget, northern house footings, the Weighing Shelf grade and resident paths, and the Long Cell walk's junctions, return and pressure behavior.

These are regional extensions, not the requested continental-scale geography or a finished Stage 2.
