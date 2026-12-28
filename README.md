# Breathing in the Open

I Veyr går luft, värme och vatten mellan himlen, marken och djupet. Vid bäcken på Kite’s End lägger sig vinden. En ring rör sig i en grund skål. Vilket håll tar löven när träden börjar röra sig igen?

*Breathing in the Open* är ett MMORPG under utveckling. Du kan köra världen på din egen dator. Målet är en delad värld utan ett fast tak för antalet spelare.

[![Kite’s End i den körande Mac-klienten](docs/stage2/resa_meny.png)](docs/STAGE2.md)

**Etapp 2 pågår.** [Spela, se bilder från motorn och läs provresultaten](docs/STAGE2.md). En ny resenär kan följa bäcken till klockan, glida ner till Old Kettle, besöka tre lager och ta följeslagare till The Bellfoundry och Mount Orrek. [Stora avstånd](docs/STAGE2_DISTANCE.md) provas separat. Slutkvalitet och mänskliga spelprov återstår.

![Konceptbild av den planerade starten på Kite's End](docs/art/kites-end.webp)

**Veyr · Etapp 1.5.** Bilden visar vart vi vill med spelstarten. [Läs om spelet](docs/SPELET.md) eller börja med [den första kvällen](docs/VISION.md). [Skillnaden mot dagens kod](docs/GAP_ANALYSIS.md) visar vilka löften som fortfarande måste byggas och prövas.

[Atlas över tre lager](docs/WORLD.md) · [Konst och modellblad](docs/ART_DIRECTION.md) · [Fristående 3D-studie för Godot 4.8](design/veyr-study/) · [Godkännandekrav](docs/GOAL.md)

## En kväll i Veyr

[![En Pibble visar sin blå sten vid bäcken](docs/plates/B1.webp)](docs/STORYBOARD.md#b)

[Bildmanus i 72 rutor](docs/STORYBOARD.md) · [18 öppna scener på två språk](docs/SCREENPLAY.md) · [Alla åtta dokument och 14 spelprov](docs/EXPERIENCE_CONTRACTS.md)

Öppna `design/veyr-boards.html` från en nedladdad gren. Välj en serie och bläddra med pilarna. Albumet fungerar utan nät. Kör `python3 design/boards.py --check` efter ändringar i bildmanuset. Utelämna `--check` för att återskapa albumet.

Windows, Linux och macOS är mål för spelet, både fristående och via Steam. [Plattformsplanen](docs/TEKNIK.md#t-06) skiljer byggvägar från bekräftade spelprov. Mac-exporten har byggts lokalt med Godot 4.8 och körts på Apple Silicon. Intel, övriga plattformar i denna etapp och Steamdistribution återstår.

## Etapp 1.5.1 · pröva modellerna

[![Sexton djur ur modellarkivet, renderade i Blender](design/veyr-kit/renders/fauna.webp)](design/veyr-kit/)

[Modellarkivet](design/veyr-kit/) innehåller 39 nya GLB-filer med 90 fästpunkter, Blenderkällor och en fristående visare. Öppna med `godot --path design/veyr-kit` i Godot 4.8. Välj ett djur och tryck F. [Paketverktygen](tools/desktop/) ger en separat byggväg att pröva på Mac, kontroller för tre system och lokala SteamPipe-definitioner för förhandsgranskning. Den spelbara klienten använder nu [utvalda modeller och fästpunkter](docs/STAGE2_MODELS.md) ur studierna.

## Nuvarande spelversion

[Spelarhjälp – första flygturen, kontroller och utrustning](docs/HJALP.md)

För att **spela på din egen dator**, starta `breathing`, skriv ett namn och välj *Spela på den här datorn*. Inget nät, inget konto och ingen Steam behövs.

| Vill du | Gör så |
|---|---|
| Bygga för Mac | [Lokalt universellt paket och ZIP](tools/desktop/README.md) med medföljande server |
| Bygga för Linux och Windows | `tools/bygg.sh` (hämtar Godot 4.8 om den saknas). Resultatet hamnar i `build/` |
| Köra en egen server, ensam eller på flera maskiner | [docs/SERVER.md](docs/SERVER.md) |
| Köra de automatiska kontrollerna | `tools/verify.sh` (ren klon, ungefär 20 minuter på fyra kärnor) |
| Läsa om spelet, tekniken och ägandet | [SPELET](docs/SPELET.md), [TEKNIK](docs/TEKNIK.md), [AGANDE](docs/AGANDE.md), [BESLUT](docs/BESLUT.md) |

`karna/` är reglerna, `server/` är servern och robotarna, `klient/` ritar och låter, `spel/` är Godotprojektet. Allt innehåll står i [CREDITS.md](CREDITS.md).
