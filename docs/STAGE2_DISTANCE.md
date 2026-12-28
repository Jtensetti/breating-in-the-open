# Långa resor i Veyr

Prov 28 december 2026 på macOS arm64. Läs [W-11](WORLD.md#w-11--bortom-de-ritade-kusterna), [T-01–05](TEKNIK.md) och [P](GOAL.md).

## Gränsen i bygget

Den spelbara terrängen tonas fortfarande ut mot havet runt 1 450 m från centrum. Översikten visar en kvadrat med sidan 3 000 m. I klientens `landskap` finns en fast ram mellan −13 och 12 för block om 128 m. Fysiken håller 32 m stora terrängbitar nära spelaren. Servern har en ägarfördelning för 48 × 48 celler om 64 m. Den klampar yttre cellnummer till kantägarna. Positioner i spelprotokollet är ännu lokala till den befintliga världen. Att skala upp översiktskartan räcker inte för att färdas utanför den.

## Vad som har provats separat

[Adress](../karna/src/adress.rs) räknar positioner i tecknade områden om 1 024 m och exakta lokala millimeter. Differensen beräknas före byte till flyttal. Rum och höjdlager är separata. [Kust](../karna/src/kust.rs) beräknar relief med heltal för samma plats oberoende av ankomstordning. Frö 5729 och generatorversion 1 används i provet. Okända versioner avvisas. Den reserverar en passage på varje gemensam kant. Referenshöjder i The High Drift och The Underfold hör till samma landskap som marken.

[Horisont](../karna/src/horisont.rs) behåller nio kartblad. Varje blad innehåller 33 × 33 höjder med 32 meters mellanrum. Ett steg över en sida återanvänder sex blad och bygger tre. Ett diagonalt steg återanvänder fyra. Ursprungliga blad lämnas orörda om nästa område inte ryms i adressformatet. Den här synkrona beräkningen används av provet, ännu inte i spelarens bildslinga.

```sh
cargo test --locked --release -p karna
cargo build --locked --release --example langresa
mkdir -p build
target/release/examples/langresa >build/ut.bin
target/release/examples/langresa baklanges >build/hem.bin
cmp build/ut.bin build/hem.bin
```

[Provet](../karna/examples/langresa.rs) flyttar kartfönstret 127 steg efter första positionen i åtta riktningar, över alla tre lager. Det upprepas med start en miljard områden bort längs respektive axel i färdriktningen. Längsta sammanhängande sträcka i kartprovet är 183,9 km diagonalt. Avståndet till den andra starten är ett adressprov. Ingen spelare gick dit.

| Observation | Ut | Hem |
|---|---:|---:|
| Byggda kartblad | 24 816 | 24 816 |
| Kontrollerade par av kanter, 33 höjdprov per par | 12 288 | 12 288 |
| Högsta antal aktiva kartblad | 9 | 9 |
| Höjddata, byte | 39 204 | 39 204 |
| Högsta residenta minne i provprocessen, byte | 1 851 392 | 1 851 392 |
| Tid i sekunder vid mätningen | 6,243 | 6,211 |

Två nystartade processer gav identiska 294 912 byte för passager, höjder, normalernas lutningar och havsstatus. Tiderna mättes på utvecklingsmaskinen med andra prov i gång. Minnet hämtades med `wait4` på Mac. Varken Godot, spelserver, sparfiler eller grafik ingår i minnestalet.

## Vad som återstår

1. Reservera de handbyggda orterna i samma geografi och säkerställ att hamnarna leder vidare. En möjlig passage över en kant bevisar ingenting om sträckan fram till den.
2. Flytta origo för kamera, fysik, ljud och nätinterpolering tillsammans. Ersätt den fasta ägarramen med glesa ägarposter. Mät stötar på bildtid och kollision vid områdesbyte, också vid fall.
3. Spara versioner, tillstånd, broar och last på beständiga adresser. Prova gammal värld på kopia. Kontrollera kostnaden för tusen besökta områden.
4. Tillför färdvägar, lokalt arbete, materiella spår och skäl att återvända. Tre grupper ska kunna resa samtidigt, jämföra sina rutter och känna igen varandras förändringar. P är fortfarande öppet.
