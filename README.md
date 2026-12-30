# Breathing in the Open

Ett MMORPG i en öppen värld utan fast övre gräns för antalet spelare. Du andas in eld, vatten, köld och blixt ur världen och andas ut dem någon annanstans.

![Konceptbild av den planerade starten på Kite's End](docs/art/kites-end.webp)

**Veyr · Etapp 1.5.** Bilden visar vart vi vill med spelstarten. [Läs om spelet](docs/SPELET.md) eller börja med [den första kvällen](docs/VISION.md). [Skillnaden mot dagens kod](docs/GAP_ANALYSIS.md) visar vilka löften som fortfarande måste byggas och prövas.

[Atlas över tre lager](docs/WORLD.md) · [Konst och modellblad](docs/ART_DIRECTION.md) · [Fristående 3D-studie för Godot 4.8](design/veyr-study/) · [Godkännandekrav](docs/GOAL.md)

**[Veyr wardrobe atlas](design/veyr-wardrobe/README.md)** · [213 illustrated character sheets](design/veyr-wardrobe/index.md) · [Faction recognition study](design/veyr-wardrobe/recognition.md)

**[Blender wardrobe production](design/veyr-wardrobe-3d/production/index.md)** · [Original eight studies](design/veyr-wardrobe-3d/README.md) · [Cast at one scale](design/veyr-wardrobe-3d/renders/collection.jpg) · [GLB exports](design/veyr-wardrobe-3d/glb/)

## En kväll i Veyr

[![En Pibble visar sin blå sten vid bäcken](docs/plates/B1.webp)](docs/STORYBOARD.md#b)

[Bildmanus i 72 rutor](docs/STORYBOARD.md) · [18 öppna scener på två språk](docs/SCREENPLAY.md) · [Alla åtta dokument och 14 spelprov](docs/EXPERIENCE_CONTRACTS.md)

Öppna `design/veyr-boards.html` från en nedladdad gren. Välj en serie och bläddra med pilarna. Albumet fungerar utan nät. Kör `python3 design/boards.py --check` efter ändringar i bildmanuset. Utelämna `--check` för att återskapa albumet.

Windows, Linux och macOS är mål för spelet, både fristående och via Steam. [Plattformsplanen](docs/TEKNIK.md#t-06) skiljer byggvägar från bekräftade spelprov. Mac-export behöver prövas på en Mac. Steamdistribution återstår.

## Etapp 1.5.1 · pröva modellerna

[![Sexton djur ur modellarkivet, renderade i Blender](design/veyr-kit/renders/fauna.webp)](design/veyr-kit/)

[Modellarkivet](design/veyr-kit/) innehåller 39 nya GLB-filer med 90 fästpunkter, Blenderkällor och en fristående visare. Öppna med `godot --path design/veyr-kit` i Godot 4.8. Välj ett djur och tryck F. [Paketverktygen](tools/desktop/) ger en separat byggväg att pröva på Mac, kontroller för tre system och lokala SteamPipe-definitioner för förhandsgranskning. Ingen av studierna laddas av spelklienten.

## Nuvarande spelversion

[Spelarhjälp – första flygturen, kontroller och utrustning](docs/HJALP.md)

För att **spela på din egen dator**, starta `breathing`, skriv ett namn och välj *Spela på den här datorn*. Inget nät, inget konto och ingen Steam behövs.

| Vill du | Gör så |
|---|---|
| Bygga för Linux och Windows | `tools/bygg.sh` (hämtar Godot 4.8 om den saknas). Resultatet hamnar i `build/` |
| Köra en egen server, ensam eller på flera maskiner | [docs/SERVER.md](docs/SERVER.md) |
| Köra de automatiska kontrollerna | `tools/verify.sh` (ren klon, ungefär 20 minuter på fyra kärnor) |
| Läsa om spelet, tekniken och ägandet | [SPELET](docs/SPELET.md), [TEKNIK](docs/TEKNIK.md), [AGANDE](docs/AGANDE.md), [BESLUT](docs/BESLUT.md) |

`karna/` är reglerna, `server/` är servern och robotarna, `klient/` ritar och låter, `spel/` är Godotprojektet. Allt innehåll står i [CREDITS.md](CREDITS.md).
