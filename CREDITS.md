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
