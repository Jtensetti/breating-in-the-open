# Källor och licenser

**Skapat för spelet, i kod:** 3D-figurer, landskap, effekter, ljud, musik, texter, ikonen och kartan. Koden finns i `klient/src/` och `spel/`. Inget är hämtat från andra spel.

**Illustrationer** i `spel/bilder/` skapades för spelet med OpenAI:s bildgenerator. Laddningsbilden, folkporträtten, föremålsikonerna och fälthandboken används av Godot via `spel/skript/menyer.gd` och `bilder.gd`.

**Typsnitt**

| Fil | Upphov | Licens |
|---|---|---|
| Inter-Medium.otf, Inter-Bold.otf | The Inter Project Authors | SIL Open Font License 1.1, `licenser/Inter.txt` |
| Caladea-Bold.ttf | Carolina Giovagnoli och Andrés Torresi för Huerta Tipográfica | SIL Open Font License 1.1, `licenser/Caladea.txt` |

**Program**

| Del | Licens |
|---|---|
| Godot 4.8 | MIT |
| godot-rust (`godot` och dess delar) | MPL 2.0, oförändrad. Källkod: github.com/godot-rust/gdext |
| SQLite (via `rusqlite`) | Allmän egendom, `rusqlite` är MIT |
| Övriga Rust-bibliotek i `Cargo.lock` | MIT, Apache 2.0, BSD-3-Clause (`ed25519-dalek`), Zlib, Unlicense eller Unicode-3.0 |

**Skills för utvecklingen** i `.claude/skills/`: github.com/gamedev-skills/awesome-gamedev-agent-skills. De följer inte med i spelet.

## Veyr · Illustrations- och modellstudier

Följande är framtaget för projektets designarbete. Filerna ligger utanför Godots spelprojekt i `spel/`. De tillför inga externa texturer, typsnitt, ljud eller musik.

| Innehåll | Ursprung och användning |
|---|---|
| [Kite's End](docs/art/kites-end.webp), [de fyra rollerna](docs/art/roles.webp), [Pibble och Bellowram](docs/art/bestiary.webp), [de tre lagren](docs/art/layers.webp) | Nya illustrationer skapade med OpenAI:s bildgenerator för denna design. Förlagorna i [ART_DIRECTION](docs/ART_DIRECTION.md) beskriver bildval. Inga resurser från förlagorna ingår. |
| [Godot-studien](design/veyr-study/), Pibble.glb och TheTuningGate.glb | Egna geometrier och material skapade för Veyr i models.gd och exporterade med Godot 4.8. Inga tredjepartsmodeller eller externa tillägg. |
| [Modelljämförelsen](docs/art/geometry.webp) | Rendering av projektets båda GLB-filer i Blender, var och en i sin skala. |

Studierna är projektets eget arbetsmaterial. Ingen separat tredjepartslicens eller ny generell distributionslicens har lagts till genom denna etapp.

## Etapp 1.5

De 72 originalillustrationerna i [docs/plates](docs/plates/) skapades med OpenAI:s bildgenerator för Veyr. Arton bildark med fyra kompositioner vardera delades upp och sparades som separata WebP-filer. [Bildmanuset](docs/STORYBOARD.md) beskriver val, avvikelser och funktion. De åtta dokumenten och [albumet](design/veyr-boards.html) är framtagna med AI-stöd. Albumet återanvänder bildfilerna lokalt. Ingen ny musik, röstinspelning, speltextur eller extern modell ingår i 1.5. Särredovisa arbetsmaterial och det som faktiskt följer med spelet inför ett butikssläpp.

## Etapp 1.5.1

[Modellarkivet](design/veyr-kit/) innehåller originalgeometri och vertexfärger framtagna med AI-stöd för Veyr. [Människorna](design/veyr-kit/people/people.py), [djuren](design/veyr-kit/fauna/build.py) och [föremålen](design/veyr-kit/props/build.py) byggdes i Blender 4.3.2. De 39 GLB-filerna och fem renderingarna i [renders](design/veyr-kit/renders/) använder dessa modeller. Ingen extern spelmodell, ljudfil eller textur ingår. Det fristående arkivet använder Godot 4.8 och systemtypsnitt. [Paketverktygen](tools/desktop/) inkluderar varken någon Steam-SDK eller Apples byggverktyg.

## Veyr wardrobe atlas

The 213 [character turnarounds](design/veyr-wardrobe/README.md) were generated for Veyr with OpenAI’s image generator. The English visual notes and design studies were written with AI assistance. The numbered references identify the project owner’s research collections. Those source photographs are excluded. The [rear-view study](design/veyr-wardrobe/recognition.md) records an AI review of still images. The game client does not load these drawings.

## Veyr character models

The [eight character studies](design/veyr-wardrobe-3d/README.md) interpret eight original plates from the wardrobe atlas. The mesh geometry, materials and display case were authored with AI assistance using Blender 4.3.2 and the included Python sources. All nine previews are Blender renders. The eight GLB exports were checked in Godot 4.8. No third-party character meshes, textures or reference photographs are embedded. The models are design studies outside the playable client.

The [production register](design/veyr-wardrobe-3d/production/index.md) extends the same collection with individual Blender models, mesh scripts, rendered sheets and Godot-tested GLBs. These are AI-assisted originals based on the Veyr wardrobe drawings. The register distinguishes static studies from characters tested in motion.
