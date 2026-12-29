# Working atlas of the Reach

Generate an offline reader from the same world data as the server. In a checkout with the Rust dependencies prepared, run the following from the repository root. Allow the other world tests to finish first. Use a new output directory for each candidate.

```sh
mkdir -p build/atlas
VEYR_SURVEY="$PWD/build/atlas/wards.json" cargo test --frozen -p server --bin server export_ward_survey -- --ignored --nocapture --test-threads=1
python3 -B tools/cartography/ward_atlas.py build/atlas/wards.json build/atlas/Veyr-Coastal-Atlas.html
python3 -B -m unittest discover -s tools/cartography
```

Open the generated HTML file locally. It contains the finished charts and needs no server. The checked-in HTML is a template. The optional exporter uses a temporary simulation, reads the English voice catalogue at compile time and never loads a player's profile.

## Reading the sheets

- **Terrain** looks inland along the approach. Check the compass before comparing with the north-up [overview](../../docs/stage2/ward-atlas.svg). The square covers 480 m each way. Floor samples are two metres apart, rounded to the centimetre. Shading interpolates between them. Each sheet uses its own palette and height range. Compare absolute heights with the pointer.
- **Street** numbers the seven building footprints. A pale circle marks the centre of each doorway. The survey includes the three speakers and mount on this street. A trader at a counter or a stranger on the road may also be present in the game.
- **Yard** shows the collision footprint of the load, the worker, the two local mounts and the shelter of the flying creatures. The flock is only drawn in the game when the traveller comes near. The road and river lines have symbolic widths. The roof plans, bridge decks and cargo are to scale.
- **Patrol** enlarges the actual routes of the outcrop party in this district. It excludes other patrols and procedural spawns beyond the survey. A ring marks the turn at the far end of each individual's round.
- **Spring to sea** appears at the eight river crossings. Drag the slider or use the arrow keys to advance along the entire centreline, including stretches outside the terrain sheet. The north-up plan and the water height profile share the same position. The time integrates the swimming current over eight substeps per segment, just like floating debris in the client.

Use the survey to check a local decision before a playtest. For instance, follow the road at Graft Hollow, choose an end of the fallen tree and plan a quiet approach to the herd. Then try the trip on foot with the atlas closed. The map contains no collision solver, visibility test or live population state.
