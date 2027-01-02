# Breathing in the Open

In Veyr, air, heat and water move between the sky, the ground and the depths. By the brook on Kite's End the wind drops. A ring moves across a shallow bowl. Which way will the leaves go when the trees start to stir again?

*Breathing in the Open* is an MMORPG in development. You can run the world on your own computer. The goal is a shared world with no fixed cap on the number of players.

The [terrain pass](docs/STAGE2_GEOGRAPHY.md) spans a single 800 × 800 km world. Builders who run the project from Godot can fly over it with [F8 on the title screen](docs/STAGE2_GEOGRAPHY.md#terrain-viewer-for-builders). Most people, quests and buildings are still on the central home chart.

[![Kite's End in the running Mac client](docs/stage2/market-brook.png)](docs/STAGE2.md)

**[Play Stage 2 on Mac](docs/STAGE2.md)** · [Development results and remaining work](docs/STAGE2_ACCEPTANCE.md) · [The road to The Bellfoundry](docs/STAGE2_ROADS.md) · [World streaming](docs/STREAMING.md)

Start at Kite’s End or choose one of four home villages. Follow the brook to the bell, trade with Hollis and step inside the mill, or ride the rising air to Sawtooth Quarry. There are [176 islands](docs/STAGE2_ISLES.md) and [twelve harbours](docs/STAGE2_DISTANCE.md). From Old Kettle, visit all three layers, take companions to The Bellfoundry and Mount Orrek or [find a mount](docs/HJALP.md#finding-a-mount) for the road to Greasewater. The settlements reuse building plans and the world has a finite charted coast.

![Concept image of the planned opening at Kite's End](docs/art/kites-end.webp)

The image above is a concept for the opening. [Read about the game](docs/SPELET.md) or start with [the first evening](docs/VISION.md). The [gap analysis](docs/GAP_ANALYSIS.md) tracks which promises still have to be built and tested. The [stage plan](docs/ETAPPER.md) sets priorities for stages 2 to 4.

[World and three layers](docs/WORLD.md) · [How to read the maps](docs/ATLAS.md) · [Art direction and model sheets](docs/ART_DIRECTION.md) · [Standalone 3D study for Godot 4.8](design/veyr-study/) · [Acceptance requirements](docs/GOAL.md)

## Play

To play on your own computer, start the game, enter a name and choose **Play on this computer**. You need no network, account or Steam. The world is saved locally. Use the same name to continue.

The [player help](docs/HJALP.md) covers the first flight, controls and equipment.

### Choose where to start

Open **Appearance** before you enter the world to choose a scarf and, if you like, a **Starting point** for a new character. Kite's End is the default.

| Starting point | Where you arrive |
|---|---|
| Kite's End | Neutral ground in The High Drift |
| Old Kettle | Home village of The Hearthbound |
| Brindlewick | Home village of The Merefolk |
| Crow's Rest | Home village of The Skeld Watch |
| Reedle | Home village of The Stormkin |

A starting point sets only where a new character first appears. It does not choose a people or lock you to a faction. That is a separate decision made in the game, and it is permanent once you confirm it. An existing character returns to its saved position whatever the menu shows. Imports retain their allegiance. A pledged traveller arrives near their people’s village, and an unpledged traveller arrives at Kite’s End.

[See the four arrivals in the running Mac game](docs/STAGE2_HOMES.md). If you start on Kite’s End, head north past the bell and glide down to Reedwake. Watch what happens to the sparks over Fen’s cooking pot when the grate falls quiet.

### Work along the way

You can travel without taking a job. Fifty-six named residents have a first request each, spread across Kite's End, Little Kettle, the four home villages, Leth, the islands, twelve harbours, the towns and the Underfold. Harbour requests lead out along the side roads to nearby workplaces.

Some of them have more to say once you know each other. Etta at The Low Ferry and Ephra Vale at Crow's Rest share a story in six chapters that ends at Bram's table, and the traveller decides where one sheet of paper will hang. Each home also asks for help with an instance, a Breath Pillar and an errand to the next people along. A few requests wait for rain, nightfall or a waking pillar. Nobody is turned away because of their people.

You can hear a request before you commit, carry several at once or drop one. The server recognises relevant things you did before the conversation. The journal shows a bearing only when you ask for one.

In Brindlewick, Edda wants to loosen a knot without scorching her sister’s net. In Reedle, Toma has wagered a year’s rent on rain in clear weather. Both jobs use the same tools. You can experiment with them before speaking to anyone.

In the outer towns anybody at their bench will trade. Prices follow what each town makes and lacks, so ore bought cheaply in the hills sells well where the smithies are.

Failed deliveries and conflicts between residents belong to [stage 3](docs/ETAPPER.md).

## Build and run

| Task | Where to start |
|---|---|
| Build for Mac | [Local universal package and ZIP](tools/desktop/README.md) with the server included |
| Build for Linux and Windows | Run `tools/bygg.sh` on Linux. It fetches Godot 4.8 if needed and writes to `build/`. Windows builds also need mingw-w64. |
| Run your own server on one or more machines | [Server guide](docs/SERVER.md) |
| Run the automated checks | `tools/verify.sh` tests committed work in a clean clone. Allow about 20 minutes on four cores. |
| Read about the game, technology and ownership | [Game design](docs/SPELET.md), [technology](docs/TEKNIK.md), [ownership](docs/AGANDE.md) and [decisions](docs/BESLUT.md) |

Update the client and server together. They must use the same protocol version to connect.

Windows, Linux and macOS are targets for both standalone play and Steam. The [platform plan](docs/TEKNIK.md#t-06) separates build paths from confirmed playtests. The Mac export has been built locally with Godot 4.8 and run on Apple Silicon. Intel Macs, the other platforms in this stage and Steam distribution remain untested.

The full `tools/verify.sh` run has not been completed for stage 2. Passing it would cover technical requirements A–J. Human playtests K–Q are judged separately in [GOAL](docs/GOAL.md).

## An evening in Veyr

[![A Pibble shows its blue stone by the brook](docs/plates/B1.webp)](docs/STORYBOARD.md#b)

[Storyboard in 72 frames](docs/STORYBOARD.md) · [18 open scenes](docs/SCREENPLAY.md) · [Experience guide and 14 playtests](docs/EXPERIENCE_CONTRACTS.md)

Open `design/veyr-boards.html` from a downloaded branch. Choose a series and use the arrows to browse. The album works offline. Run `python3 design/boards.py --check` after editing the storyboard. Omit `--check` to rebuild the album.

## Try the models

**[Veyr wardrobe atlas](design/veyr-wardrobe/README.md)** · [213 illustrated character sheets](design/veyr-wardrobe/index.md) · [Faction recognition study](design/veyr-wardrobe/recognition.md)

**[Blender wardrobe production](design/veyr-wardrobe-3d/production/index.md)** · [Original eight studies](design/veyr-wardrobe-3d/README.md) · [Cast at one scale](design/veyr-wardrobe-3d/renders/collection.jpg) · [GLB exports](design/veyr-wardrobe-3d/glb/)


[Creature concept register](design/veyr-kit/fauna/concepts/concepts.json) · [World reference studies](design/world-reference/INDEX.md) · [Old Kettle pilot](docs/OLD_KETTLE_PILOT.md)

[![Sixteen animals from the model archive, rendered in Blender](design/veyr-kit/renders/fauna.webp)](design/veyr-kit/)

The [model archive](design/veyr-kit/) contains 39 GLB files with 90 attachment points, Blender sources and a standalone viewer. Open it with `godot --path design/veyr-kit` in Godot 4.8. Choose an animal and press F to show its attachment points. The playable client uses [selected models and attachment points](docs/STAGE2_MODELS.md) from the studies.

The [desktop tools](tools/desktop/) include the Mac build, package checks for three systems and local SteamPipe definitions for preview.

## Repository

| Path | Contents |
|---|---|
| `karna/` | Game rules shared by the client and server |
| `server/` | Server and test bots |
| `klient/` | Rendering and sound |
| `spel/` | Godot project, menus and interface |
| `design/` | Storyboard album and model studies |
| `docs/` | Design, requirements and test records |

All writing for the project is in English. Some Swedish file names, code identifiers and commands remain for compatibility. Content sources and licences are listed in [CREDITS.md](CREDITS.md).
