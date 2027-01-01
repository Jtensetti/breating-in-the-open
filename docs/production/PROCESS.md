# How the work is done

Checked with git on 1 January 2027. The commands are given so that anyone can repeat them.

## Branches

`git branch -a --format='%(refname:short) %(objectname:short) %(committerdate:short)'`

| Branch | Latest commit | Use |
| --- | --- | --- |
| `development/veyr-stage-4-light` | see `git log` | All work on this record. First pushed on 1 January 2027, when the owner asked for it |
| `development/veyr-stage-2` | 6e918d78 | Base of stage 4. Fully contained in it |
| `design/veyr-kit-1.5.1` | 5217ce73 | Character models, wardrobe, motion contract. Owned by another agent, read only. The game uses dd2e19a1. The commits after it add trials and evidence, and change no model |
| `design/veyr-vision-stage-1` | 00e6cf18 | Vision plates |
| `docs/wow-botw-spatial-references` | c334cd73 | Field study of two reference games |
| `development/veyr-pass-05-commons`, `veyr-pass-06` | 2b80724e, 6aa9c75d | Older passes, contained in this branch |
| `claude/gracious-wright-ldrwl5`, `claude/admiring-galileo-4fwe4l` | 06b1b830, 79840349 | Other agents' branches. The first holds two commits and a merge that are not here. Left untouched |

* The reflog holds no reset and no forced update. The branch goes to the remote with an ordinary push and only when the owner asks.
* `git diff --diff-filter=D --stat origin/development/veyr-stage-2 HEAD` prints nothing. No file from stage 2 has been deleted.
* Commits to the design branch: none. Faults in its models are logged as defects on the rows that meet them (CHR-015, ANM-021, ANM-022).

## Read before building

| Source | What it gave |
| --- | --- |
| `CLAUDE.md`, `docs/AGANDE.md`, `docs/GOAL.md`, `docs/ETAPPER.md`, the stage 2 files | Ground rules, promises and limits. These win when sources disagree |
| `docs/TEKNIK.md`, `docs/SERVER.md`, `docs/STREAMING.md`, `docs/STAGE2_SIM.md` | Architecture of rules, server, client and streaming |
| `design/veyr-wardrobe/catalog.json` | 213 plates with people, faction, role, habitat and a `motion_check` each |
| `design/veyr-wardrobe-3d/README.md`, `BUILD.md`, `FINISHING.md`, `MECHANICS.md` | Model production, bone names, clip names, weights, what a garment may react to |
| `design/world-reference/` on the reference branch | 110 views of World of Warcraft and 166 of Breath of the Wild, used for distances and choices. Nothing is copied |
| `docs/REFERENCE_STUDY.md`, `docs/ART_DIRECTION.md`, the plates on the design branch | Shapes, colours and building types |

## What was kept

`git diff --stat origin/development/veyr-stage-2 HEAD -- docs/SPELET.md docs/AGANDE.md docs/COMBAT.md docs/WORLD.md docs/LORE.md docs/NARRATIVE_BIBLE.md docs/ART_DIRECTION.md docs/NAMING.md docs/SCREENPLAY.md design` prints nothing. Vision, world history, peoples, factions, combat rules, names and every design folder read exactly as they did when stage 2 closed.

Two rule documents have changed since. `docs/BESLUT.md` gained the decisions of stage 4 and `docs/HJALP.md` explains what players can now do. Where a requirement asks for more than an older document, the older document is corrected and the row in the record says so.

## Where it was tested

| Part | Version |
| --- | --- |
| Computer | MacBook, Apple A18 Pro with 6 cores, 8 GB shared memory, macOS 27.0.1 |
| Game | Godot 4.8 stable, Compatibility renderer over OpenGL 4.1, 1280 × 720 unless a log says otherwise |
| Models | `design/veyr-kit-1.5.1` at dd2e19a1 |
| Server | The release build from the commit on each row, on the same computer |

Windows, Linux, a second graphics card, a real network and a human player have not been part of any test here. Rows that need them say so.

## Skills

The catalogue at github.com/gamedev-skills/awesome-gamedev-agent-skills is installed for development and never ships. All 82 skills and the router were weighed against one question: does it teach something about Godot 4.8, Rust rules or an online world that this project needs?

| Verdict | Skills |
| --- | --- |
| Used | `router`, `game-visuals`, `shader-programming`, `godot-shaders`, `godot-3d-essentials`, `create-game-assets`, `performance-optimization` |
| Fits, opened when its subject comes up | `godot-animation`, `godot-audio`, `godot-export`, `godot-gdscript`, `godot-gdscript-headless-testing`, `godot-nodes-scenes`, `godot-physics`, `godot-resources`, `godot-signals-groups`, `godot-ui-control`, `ai-behavior-trees-utility-ai`, `audio-design`, `camera-systems`, `dialogue-systems`, `game-ai`, `game-docs`, `game-feel`, `game-loop`, `game-ui-ux`, `input-systems`, `level-design`, `physics-tuning`, `procedural-gen`, `rpg`, `save-systems`, `survival-crafting` |
| Wrong for this design | `godot-multiplayer` (the network is our own Rust protocol), `godot-csharp`, `godot-2d-movement`, `godot-tilemap` |
| Another engine | every `unity-`, `unreal-`, `roblox-`, `threejs-` and `phaser-` skill, `pixijs-rendering`, `web-game-playtest`, `bevy-ecs`, `defold-core`, `ebitengine-game`, `love2d-core`, `pygame-core` |
| Another kind of game or task | `card-game`, `fps-shooter`, `platformer`, `puzzle`, `roguelike`, `tower-defense`, `visual-novel`, `game-jam`, `prototype-fast` |
| Later | `steam-publish`, `itch-publish`. Publishing waits for the project owner |

How they were adapted: the client draws with Godot's Compatibility renderer, so advice that needs Forward+ (SDFGI, volumetric fog, screen-space reflections) was left out and the same look is made in the project's own shaders. No script from a skill has been run. No package was added because of a skill.

## The loop

Every batch ends with a commit and an updated `docs/production/record.json`. `git log --oneline` shows them in order. A row becomes VERIFIED only through `tools/requirements.py --set`, which refuses a missing method, result, commit or evidence file, and refuses concept art as evidence. Some examples of a failed check that led to a fix and a new run:

* Errands from Kite's End: 16 of 17, then 17 of 17 after the pilot read trust from the save ([pilots](evidence/pilots.txt)).
* Visiting a counter stopped the timers of the HUD: 16,678 script errors, then 0 after the fix in `huvud.gd`.
* A day in the districts missed one of 17 trades in the sample. The sample grew, the demand stayed.
