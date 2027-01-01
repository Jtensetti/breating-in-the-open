# Breathing in the Open

For any game-development task, load the `router` skill first and follow the skill it points to.

- Read `docs/SPELET.md` for design, `docs/AGANDE.md` for ownership, hosting and lifespan, `docs/TEKNIK.md` for technology and `docs/GOAL.md` for the current goal. Steam and official hosting come later under `docs/SENARE.md`.
- This is an MMORPG in an open world with **no fixed upper limit on the number of players**. Figures such as 5 and 8–16 are group sizes in dungeons and raids. They never apply to the world.
- The client uses Godot 4.8. The rules and server use Rust.
- Write all game text, documentation and new code comments in **English only**. Translate old Swedish prose when it falls within your task. Keep existing file names, identifiers, commands, save keys and protocol names unless a migration is part of the task.
- The promises in `docs/AGANDE.md` are requirements. Do not build a feature that breaks them.
- Copy nothing from Zelda, WoW or other games. This covers names, characters, items, places and music.

## Veyr

**Ground rule from 28 December 2026.** Veyr breathes. No creature can inhale elements, store them in its lungs or breathe them out. Explain every new effect with a source, a physical tool or other carrier and a path to the affected material. Empty hands or containers never produce reserve power. The rule also applies to companions and test bots. See [C-01](docs/COMBAT.md) and the [stage 2 decisions](docs/BESLUT.md). This replaces older instructions about the ability in source material and test logs.

Start in [SPELET](docs/SPELET.md). Follow the relevant requirement IDs through [GAP_ANALYSIS](docs/GAP_ANALYSIS.md) to the playtests in [GOAL](docs/GOAL.md). Preserve V-01–06, identical game rules offline and one spelling for each name under [NAMING](docs/NAMING.md). Never change a test or threshold to get a PASS. Report technical results, human playtests and concept images separately.

The projects under `design/` have their own viewers and stay separate from the playable Godot project. The client does embed selected GLB files from them at compile time through `klient/src/kit.rs`. Rebuild the client library after changing one of those files. See [STAGE2_MODELS](docs/STAGE2_MODELS.md).

## Stage 2 · current work

Read the [stage plan](docs/ETAPPER.md) for priorities and [STAGE2](docs/STAGE2.md) for tested builds and known limits. The [island notes](docs/STAGE2_ISLES.md), [map guide](docs/ATLAS.md) and [player help](docs/HJALP.md) describe the wider world and how players find their way. Check current source before repeating a count or test result from a dated report.

### Starting points

- **Appearance** offers an optional starting point for new characters. Kite's End is the neutral default. The others are Old Kettle, Brindlewick, Crow's Rest and Reedle.
- The choice sets only the first position. It must never assign a people, faction, equipment or access to work. Choosing a people remains a separate, permanent decision in the game.
- The server owns the position. It validates the choice in `karna/src/uppdrag.rs` and applies it only when creating a character. Existing characters keep their saved position. Unpledged imports start on Kite’s End. Pledged imports start near their home village.
- The menu is in `spel/skript/menyer.gd`, the login message in `karna/src/proto.rs` and character creation in `server/src/hjarta.rs`. Change the client and server together when the protocol changes.

### Local work and home stories

- Keep work on the road sparse and optional. Leave room to travel without a request. Place work where a resident has a reason to need it, and let the traveller hear it, decline it, drop it or come back later.
- Let home stories call on skills such as cooking, climbing, gliding, reading the wind and using tools. Give players something to notice and work out. Avoid spelling out the answer in the opening line or journal title. A failed guess needs a readable consequence and a way to continue.
- Allow different solutions where the world supports them. Recognise relevant actions done before the conversation. Give bearings only on request.
- The server decides what happened and what is owed. Preserve existing job numbers and saved journals. Never let a repeated hand-in pay twice.
- The catalogue in `karna/src/uppdrag.rs` holds the short requests. Most light a shared lantern when handed in. Three live at distant forks in the High Drift. Chapters, the long story with its choice, and requests tied to weather or night are in `karna/src/uppdrag/story.rs`. Check the physical proof in the simulation and the visible change in the client.

## Stage 1.5 · read before the next gameplay change

1. Start in [EXPERIENCE_CONTRACTS](docs/EXPERIENCE_CONTRACTS.md) and choose the EC row that could expose a fault in the task. Read the matching source requirement and mark what the code already supports.
2. Look up a situation in [SCREENPLAY](docs/SCREENPLAY.md), its voices in [NARRATIVE_BIBLE](docs/NARRATIVE_BIBLE.md) and its traces in [ENVIRONMENTAL_STORYTELLING](docs/ENVIRONMENTAL_STORYTELLING.md). Who knows what? What happens without the player? Who might arrive late?
3. Open the relevant series in [STORYBOARD](docs/STORYBOARD.md). Review [camera](docs/CINEMATOGRAPHY.md), [sound](docs/SOUND_DIRECTION.md) and [what the player chooses next](docs/PLAYER_JOURNEY.md). Recreate the link between an action and its visible consequence. Physics, chemistry, permissions and the player's view still apply when a moment takes a different form from the image.
4. Use G-07 and EC-01–03 as the baseline for the opening journey. Never put story control, group size or a time gate into an image reference. Test a free detour, no intervention, an unfamiliar tool and a return to a changed world. Report the revision, actual outcome, interruptions and anything that still lacks a human test.
5. Keep the local server and offline access on Windows, Linux and macOS. Prepare Steam as an optional distribution route under [T-06](docs/TEKNIK.md#t-06). Report tests on the actual platform. Store publication is outside this stage.

## Stage 1.5.1 · connect one appearance at a time

See the [model archive](design/veyr-kit/README.md) and its [catalogue](design/veyr-kit/catalog.json). Start with `godot --headless --path design/veyr-kit --script check.gd`. After import, use `try_grip.gd` as a small example of a hand grip.

Match body dimensions to G-03 and distinguish an attachment point from permission to carry. Compare actual frame time and readability in the existing Rust client before a GLB replaces an older model. A successful gallery test or [local package check](tools/desktop/) does not satisfy GOAL.
