# Etapp 2 · Regler och spelprov

Utgångspunkt är `design/veyr-kit-1.5.1` på 1ac5c26. Klient, server och servernoder behöver byggas tillsammans. Protokoll 2 utökar världens lägesbilder. Världsfilen får nyckeln `strand_v1` i den befintliga SQLite-boken. Äldre världar utan nyckeln börjar med en orörd strand. Befintliga öars ordning, fasta objekt och nummer för tidigare Sigh är bevarade.

## Spela

* **Kite's End**. Gå från 112/318 mot 115/310. Pibble hämtar felplacerade stenar och lägger tillbaka dem i egna lägen. Ta en sten med E. Bär den till linan vid 116,5/297 och tryck igen. Tunga och lätta stenar ger olika vridmoment. Ta ner vikten och lägg den på annan plats. Försök också träffa kläppen med en luftpuff längs Z från några meters avstånd. Vinden påverkar försöket. En kropp i slagbanan kan stoppa kläppen.
* **Bäcken** vid Z 307. Andas in vatten, kyl det till ett bärande islager eller släck brinnande gräs. Himlaöar, yta och djup har skilda fält även där de delar X/Z. Ägaren till ett fält följer med till grannoden.
* **Old Kettle**. Stå vid stationen −12/562 och använd E för tur och retur till Little Kettle. Vid 12/562 går en andra hiss till The Flour Vault. Färden ned kräver ett aktivt folkval. Den övre hissen är fri i båda riktningarna. Hissarna flyttar kroppen direkt. Någon hissfärd i realtid finns ännu inte.
* **The Flour Vault**. Det inre utrymmet med 12 meters radie skyddar mot tryck och PvP. Gå utanför ringen och tillbaka. Maxlivet återvänder, det förlorade livet gör det inte. Tre djupband förseglar 20, 40 eller 60 med en nedre gräns på 40. Djupet saknar passiv läkning, ånga och mat fungerar. Mörker påverkar återhämtningen av ande. Endast när Gapet är öppet släpper den norra slussen vidare mot resten av The Underfold. En retur vid 0/0 under Old Survey fungerar även efter stängning.

## Teknik och prov

Samma simulering används lokalt och online. Noden som äger en kropp skickar dess närkontakt, grepp och luftstrålar till världens gemensamma simulering av stranden. Grepp prövas på nytt mot aktuell position och ägare. Världen fortsätter med 30 steg per sekund utan åskådare. En tyst hand släpper efter 0,6 sekunder. Vid återstart släpps händerna, medan fastsatta vikter och kläppens tillstånd sparas. Världen som startas lokalt av spelet får morgonljus vid första starten och återupptar sin sparade tid. En publik server behåller väggklockan.

Kör från rotmappen med Rust enligt projektets verktygskedja.

```sh
cargo test --locked -p karna -p server
cargo test --locked -p server --test kites_end -- --nocapture
```

På macOS arm64 klarade första delbygget 56 kärnprov och 17 serverprov. Det tillkommande nätprovet kördes separat på 7,53 s med två vanliga Session-klienter. De skapade varsin spelare. Den första gick till stranden, tog en sten, hängde upp den, lossade den och sköt luft mot klockan. Båda fick samma tid för anslaget. En riktig omstart med samma världsfil återställde anslaget, spelarens id och tiden. Testet mäter händelsen i nätet. Det mäter ingen ljudåtergivning.

`server/src/steg2.rs` provar bland annat stationsgolv, hållet E, återuppvaknande, skilda fält, väggskarvar i 360 riktningar och verklig gång genom öppen sluss. `karna/src/back.rs` provar riktning, blockering, konkurrerande händer, återhämtning och alla sex vikter.

## Kvar för kontrakten

EC-01–03 är inte godkända genom dessa prov. Klockan använder sex fysiska provvikter och ett enda fäste. Fria föremål, alla repformer, dynamisk strömning, hinderanpassad djurväg och hela kedjan mellan väder, ånga och vegetation återstår. Pibble går rakt till stenen. En sten kan bara bäras på startön. Den gemensamma strandsimuleringen är reserverad för den här platsen. Prestanda för många sådana platser samtidigt, mänskliga blindprov, upplevd tydlighet och samtliga ursprungliga mål behöver mätas separat. Ingen befintlig tröskel har ändrats.
