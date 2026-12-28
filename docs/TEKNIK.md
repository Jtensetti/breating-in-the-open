# Teknik: en värld utan fast spelargräns

## Vad "ingen övre gräns" betyder

- **I designen:** ingen siffra i kod, protokoll eller innehåll begränsar världens befolkning. En serverägare kan själv sätta ett tak för sin maskin.
- **I världen som helhet:** fler spelare hanteras med fler processer och maskiner.
- **På en och samma plats finns en fysisk gräns.** Om alla ställer sig på samma kulle måste alla veta vad alla gör, och arbetet växer med kvadraten på antalet. Ingen spelserver slipper det. Då sänks detaljerna för det avlägsna först, i steg. En inloggningskö är sista utvägen.

Hur många en maskin klarar är okänt tills det har mätts. Inga siffror lovas innan dess.

## Uppbyggnad

| Del | Val | Varför |
|---|---|---|
| Klient | Godot 4.8 | Fri licens, Windows och Linux |
| Regler (`karna`) | Rust-bibliotek | Samma kemi, rörelse och strid i klient och server, skriven en gång |
| Server | Rust | Många spelare per kärna, inget spelmotorfönster |
| Koppling | godot-rust (GDExtension) | Klienten förutsäger med exakt samma regler |
| Lagring | SQLite, bara bakom en process (hjärtat) | En fil är hela världen: lätt att köra hemma, kopiera och ge bort |

**Klienten ansluter alltid till en server.** När du spelar ensam startar spelet den medföljande servern på din dator. Det finns alltså bara ett spel att underhålla, och ensamläget kan inte ruttna.

- Världen delas i celler. En process äger en eller flera celler, och tunga celler delas eller flyttas under drift.
- Varje spelare får bara data om det som är nära eller viktigt.
- Spelare byter process utan laddningsskärm när de passerar en cellgräns.
- Dungeons och raider är egna instanser.
- Servern bestämmer allt. Klienten skickar avsikter.
- Föremål och handel sparas som transaktioner, så att inget dubbleras vid krasch eller cellbyte.

## Kontrollerat i utvecklingsmiljön

- Godot 4.8 startar och renderar, med mjukvarugrafik.
- En klass skriven i Rust (godot 0.5.6) laddas och svarar i Godot 4.8.
- **Importkraschen är löst.** Godot kraschar om `--import` hittar tillägget för första gången mitt i importen. Skapa `spel/.godot/extension_list.cfg` med raden `res://klient.gdextension` före importen. Uppmätt: 0 krascher av 6 med filen, 3 av 3 utan. `tools/bygg.sh` gör det.

## Ordning

Skalningen bevisas med robotspelare innan innehållet byggs. Den går inte att lägga till i efterhand.
