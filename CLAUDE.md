# Breathing in the open

For any game-development task, load the `router` skill first and follow the skill it points to.

- Design: `docs/SPELET.md`. Ägande, hosting och livslängd: `docs/AGANDE.md`. Teknik: `docs/TEKNIK.md`. Nuvarande mål: `docs/GOAL.md`. Steam och hosting kommer sedan: `docs/SENARE.md`.
- Det är ett MMORPG i en öppen värld **utan fast övre gräns för antalet spelare**. Siffror som 5 och 8–16 gäller grupper i dungeons och raider, aldrig världen.
- Klient: Godot 4.8. Regler och server: Rust. Spelets text är på svenska och engelska.
- Löftena i `docs/AGANDE.md` är krav. En funktion som bryter mot dem byggs inte.
- Inget får kopieras från Zelda, WoW eller andra spel: inga namn, figurer, föremål, platser eller musik.

## Veyr

**Grundregel från 28 december 2026.** Veyr andas. Ingen varelse kan andas in, lagra i lungorna eller andas ut element. Förklara varje ny påverkan med källa, fysiskt redskap eller annan bärare och en väg till materialet som påverkas. Ingen reservkraft uppstår när händer eller kärl är tomma. Regeln gäller även följeslagare och testrobotar. Se [C-01](docs/COMBAT.md) och [besluten för etapp 2](docs/BESLUT.md). Det här ersätter äldre instruktioner om förmågan i originalunderlag och provloggar.

Börja i [SPELET](docs/SPELET.md). Följ berörda krav-ID:n via [GAP_ANALYSIS](docs/GAP_ANALYSIS.md) till spelproven i [GOAL](docs/GOAL.md). Bevara V-01–06, lika spelregler offline och samma namn i båda språken enligt [NAMING](docs/NAMING.md). Ändra aldrig ett prov eller en tröskel för att få PASS. Redovisa tekniska resultat, mänskliga spelprov och konceptbilder var för sig. Studien under `design/` är fristående från spelbygget.

## Etapp 1.5 · läs före nästa speländring

1. Börja i [EXPERIENCE_CONTRACTS](docs/EXPERIENCE_CONTRACTS.md) och välj den EC-rad som kan avslöja ett fel i uppdraget. Läs motsvarande ursprungskrav och markera vad som är belagt i kod.
2. Slå upp en situation i [SCREENPLAY](docs/SCREENPLAY.md), dess röster i [NARRATIVE_BIBLE](docs/NARRATIVE_BIBLE.md) och spåren i [ENVIRONMENTAL_STORYTELLING](docs/ENVIRONMENTAL_STORYTELLING.md). Vem vet vad? Vad händer utan spelaren? Vem kan komma sent?
3. Öppna berörd serie i [STORYBOARD](docs/STORYBOARD.md). Granska [kamera](docs/CINEMATOGRAPHY.md), [ljud](docs/SOUND_DIRECTION.md) och [vad spelaren väljer härnäst](docs/PLAYER_JOURNEY.md). Återskapa sambandet mellan handling och synlig följd. Fysik, kemi, rättigheter och spelarens blick gäller även när ett ögonblick får en annan form än på bilden.
4. Nästa föreslagna bygge börjar med G-07 och EC-01–03. Lägg ingen berättelsestyrning, gruppstorlek eller tidsgrind i en bildreferens. Prova fri avstickare, uteblivet ingripande, främmande verktyg och återkomst i förändrad värld. Redovisa revision, verkligt utfall, avbrott och vad som ännu saknar mänskligt prov.
5. Behåll lokal server och offlineåtkomst på Windows, Linux och macOS. Förbered Steam som valbar distributionsväg enligt T-06. Redovisa test på faktisk plattform. Ingen publicering i butik ingår i denna etapp.

## Etapp 1.5.1 · koppla ett utseende i taget

Se [modellarkivet](design/veyr-kit/README.md) och [katalogen](design/veyr-kit/catalog.json). Börja med `godot --headless --path design/veyr-kit --script check.gd`. Använd `try_grip.gd` efter import som litet exempel på handgrepp. Matcha kroppens mått med G-03 och skilj ett fäste från rätten att bära. Jämför verklig bildtid och läsbarhet i den befintliga Rust-klienten innan en GLB ersätter en gammal modell. Varken ett positivt galleriprov eller en [lokal paketkontroll](tools/desktop/) ger GOAL godkänt.
