# Breathing in the Open

Ett MMORPG i en öppen värld utan fast övre gräns för antalet spelare. Du andas in eld, vatten, köld och blixt ur världen och andas ut dem någon annanstans.

![Konceptbild av den planerade starten på Kite's End](docs/art/kites-end.webp)

**Veyr · Etapp 1.** Bilden visar vart vi vill med spelstarten. [Läs om spelet](docs/SPELET.md) eller börja med [den första kvällen](docs/VISION.md). [Skillnaden mot dagens kod](docs/GAP_ANALYSIS.md) visar vilka löften som fortfarande måste byggas och prövas.

[Atlas över tre lager](docs/WORLD.md) · [Konst och modellblad](docs/ART_DIRECTION.md) · [Fristående 3D-studie för Godot 4.8](design/veyr-study/) · [Godkännandekrav](docs/GOAL.md)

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
