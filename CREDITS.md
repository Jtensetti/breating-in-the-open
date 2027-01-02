# Sources and licences

**Created for the game, in code:** 3D characters, landscapes, effects, sound, music, text, the icon and the map. The code is in `klient/src/` and `spel/`. Nothing is taken from other games.

**Settlement plans and architecture** were created for Veyr in `karna/src/varld/towns/`, `klient/src/streets/` and `klient/src/modeller/towns/`. The street lettering, glazing, palace ornaments, building meshes and paving are original procedural geometry and materials. The city reference photographs are not distributed with the game.

**Illustrations** in `spel/bilder/` were created for the game with OpenAI's image generator. The loading image, the portraits of the peoples, the item icons and the field guide are used by Godot through `spel/skript/menyer.gd` and `bilder.gd`.

**Painted textures** `spel/bilder/paint.png` and `clouds.png` are drawn from fixed seeds by `tools/paint/make_textures.gd`. They contain no outside or AI-generated imagery.

**Townsfolk** in `spel/residents/` are baked by `tools/residents/bake.gd` from the 213 Veyr characters in `design/veyr-wardrobe-3d/` on the branch `design/veyr-kit-1.5.1`.

**Fonts**

| File | Author | Licence |
|---|---|---|
| Inter-Medium.otf, Inter-Bold.otf | The Inter Project Authors | SIL Open Font License 1.1, `licenses/Inter.txt` |
| Caladea-Bold.ttf | Carolina Giovagnoli and Andrés Torresi for Huerta Tipográfica | SIL Open Font License 1.1, `licenses/Caladea.txt` |

**Software**

| Component | Licence |
|---|---|
| Godot 4.8 | MIT |
| godot-rust (`godot` and its components) | MPL 2.0, unmodified. Source code: github.com/godot-rust/gdext |
| SQLite (via `rusqlite`) | Public domain, `rusqlite` is MIT |
| Other Rust libraries in `Cargo.lock` | MIT, Apache 2.0, BSD-3-Clause (`ed25519-dalek`), Zlib, Unlicense or Unicode-3.0 |

The full texts ship with the game in `licenses/Godot.txt` and `licenses/Rust.txt`. After a change in `Cargo.lock`, run `python3 tools/licences.py`.

**Development skills** in `.claude/skills/`: github.com/gamedev-skills/awesome-gamedev-agent-skills. They are not shipped with the game.

## Veyr · Illustration and model studies

The following was produced for the project's design work. The files are outside Godot's game project in `spel/`. They add no external textures, fonts, sounds or music.

| Content | Origin and use |
|---|---|
| [Kite's End](docs/art/kites-end.webp), [the four roles](docs/art/roles.webp), [Pibble and Bellowram](docs/art/bestiary.webp), [the three layers](docs/art/layers.webp) | New illustrations created with OpenAI's image generator for this design. The references in [ART_DIRECTION](docs/ART_DIRECTION.md) describe visual choices. No assets from the references are included. |
| [The Godot study](design/veyr-study/), Pibble.glb and TheTuningGate.glb | Original geometry and materials created for Veyr in models.gd and exported with Godot 4.8. No third-party models or external add-ons. |
| [The model comparison](docs/art/geometry.webp) | Rendering of the project's two GLB files in Blender, each at its own scale. |

The studies are the project's own working material. No separate third-party licence or new general distribution licence has been added through this stage.

## Stage 1.5

The 72 original illustrations in [docs/plates](docs/plates/) were created for Veyr with OpenAI's image generator. Eighteen image sheets with four compositions each were split up and saved as separate WebP files. The [storyboard](docs/STORYBOARD.md) describes choices, deviations and function. The eight documents and the [album](design/veyr-boards.html) were produced with AI support. The album reuses the image files locally. No new music, voice recording, game texture or external model is included in 1.5. Account separately for working material and what actually ships with the game before any store release.

## Stage 1.5.1

The [model archive](design/veyr-kit/) contains original geometry and vertex colours produced with AI support for Veyr. The [people](design/veyr-kit/people/people.py), [animals](design/veyr-kit/fauna/build.py) and [props](design/veyr-kit/props/build.py) were built in Blender 4.3.2. The 39 GLB files and five renderings in [renders](design/veyr-kit/renders/) use these models. No external game model, sound file or texture is included. The standalone archive uses Godot 4.8 and system fonts. The [packaging tools](tools/desktop/) include neither a Steam SDK nor Apple's build tools.

## Stage 2

The original eight prop models in `spel/verkstad/` are game copies from the project's own `design/veyr-kit/`. The residents, animals and equipment in `klient/src/kit.rs` are also based on the same archive. The villages, trees, bells, sails and foundry mechanics are built with the project's code. Parts of the code, tools and review in this stage were produced with Codex and Claude Code. The artistic influences are references. No models or recordings from them are included.

The harbour signal lantern in `spel/verkstad/Signal.glb` was modelled for Veyr with Sculta. Its source is `design/verkstad/Signal.sculta`.

## Veyr wardrobe atlas

The 213 [character turnarounds](design/veyr-wardrobe/README.md) were generated for Veyr with OpenAI’s image generator. The English visual notes and design studies were written with AI assistance. The numbered references identify the project owner’s research collections. Those source photographs are excluded. The [rear-view study](design/veyr-wardrobe/recognition.md) records an AI review of still images. The game client does not load these drawings.

## Veyr character models

The [eight character studies](design/veyr-wardrobe-3d/README.md) interpret eight original plates from the wardrobe atlas. The mesh geometry, materials and display case were authored with AI assistance using Blender 4.3.2 and the included Python sources. All nine previews are Blender renders. The eight GLB exports were checked in Godot 4.8. No third-party character meshes, textures or reference photographs are embedded. The models are design studies outside the playable client.

The [production register](design/veyr-wardrobe-3d/production/index.md) extends the same collection with individual Blender models, mesh scripts, rendered sheets and Godot-tested GLBs. These are AI-assisted originals based on the Veyr wardrobe drawings. The register distinguishes static studies from characters tested in motion.

The creature design studies listed in the [concept register](design/veyr-kit/fauna/concepts/concepts.json) were made for Veyr with OpenAI’s image generator.
