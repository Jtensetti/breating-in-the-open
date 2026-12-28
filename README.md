# Breathing in the open

Ett MMORPG i en öppen värld utan fast övre gräns för antalet spelare. Du andas in eld, vatten, köld och blixt ur världen och andas ut dem någon annanstans.

[Spelarhjälp – första flygturen, kontroller och utrustning](docs/HJALP.md)

**Spela på din egen dator:** starta `breathing`, skriv ett namn och välj *Spela på den här datorn*. Inget nät, inget konto och ingen Steam behövs.

| Vill du | Gör så |
|---|---|
| Bygga för Linux och Windows | `tools/bygg.sh` (hämtar Godot 4.8 om den saknas). Resultatet hamnar i `build/` |
| Köra en egen server, ensam eller på flera maskiner | [docs/SERVER.md](docs/SERVER.md) |
| Kontrollera allt | `tools/verify.sh` (ren klon, ungefär 20 minuter på fyra kärnor) |
| Läsa om spelet, tekniken och ägandet | [SPELET](docs/SPELET.md), [TEKNIK](docs/TEKNIK.md), [AGANDE](docs/AGANDE.md), [BESLUT](docs/BESLUT.md) |

`karna/` är reglerna, `server/` är servern och robotarna, `klient/` ritar och låter, `spel/` är Godotprojektet. Allt innehåll står i [CREDITS.md](CREDITS.md).
