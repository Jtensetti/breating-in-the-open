# Etapp 2 · Regler och spelprov

Utgångspunkt är `design/veyr-kit-1.5.1` på 1ac5c26. Klient, server och servernoder behöver byggas tillsammans. Protokoll 2 utökar världens lägesbilder. Världsfilen får nyckeln `strand_v1` i den befintliga SQLite-boken. Ett valfritt fält `klapp` i `samhalle` bevarar utfallet från The Bellfoundry. Äldre världar utan nyckeln börjar med en orörd strand. Befintliga öars ordning, fasta objekt och nummer för tidigare Sigh är bevarade.

## Spela

* **Kite's End**. Gå från 112/318 mot 115/310. Pibble hämtar felplacerade stenar och lägger tillbaka dem i egna lägen. Ta en sten med E. Bär den till linan vid 116,5/297 och tryck igen. Tunga och lätta stenar ger olika vridmoment. Ta ner vikten och lägg den på annan plats. Försök också träffa kläppen med en luftpuff längs Z från några meters avstånd. Vinden påverkar försöket. En kropp i slagbanan kan stoppa kläppen.
* **Bäcken** vid Z 307. Andas in vatten, kyl det till ett bärande islager eller släck brinnande gräs. Himlaöar, yta och djup har skilda fält även där de delar X/Z. Ägaren till ett fält följer med till grannoden.
* **Old Kettle**. Stå vid stationen −12/562 och använd E för tur och retur till Little Kettle. Vid 12/562 går en andra hiss till The Flour Vault. Färden ned kräver ett aktivt folkval. Den övre hissen är fri i båda riktningarna. Hissarna flyttar kroppen direkt. Någon hissfärd i realtid finns ännu inte.
* **The Flour Vault**. Det inre utrymmet med 12 meters radie skyddar mot tryck och PvP. Gå utanför ringen och tillbaka. Maxlivet återvänder, det förlorade livet gör det inte. Tre djupband förseglar 20, 40 eller 60 med en nedre gräns på 40. Djupet saknar passiv läkning, ånga och mat fungerar. Mörker påverkar återhämtningen av ande. Endast när Gapet är öppet släpper den norra slussen vidare mot resten av The Underfold. En retur vid 0/0 under Old Survey fungerar även efter stängning.

## Två gruppmöten

### The Bellfoundry

I sista kammaren kan vagnen skydda en spelare mot strålar. När vakten börjar sikta har gruppen 1,5 sekunder på sig. En spelare som parerar vänd mot en stråle kan rikta reflexen med sin sköld. Samma stråle kan byta riktning två gånger. Prova en 45-gradig vinkel mot repet. Andas ut eld direkt på linan eller lossa den för hand med E. Vatten kan rädda en brinnande lina innan den går av.

Håll båda bromsarna och låt en tredje person kyla axeln under nedfärden. Vid för hög fart kilar vagnen fast. En person kan då hålla en broms och veva den sista sträckan. Gruppen kan öppna kistan när rummet är säkrat och vagnen nått sitt nedersta läge.

En mjuk ankomst ger Old Kettle en hel kläpp, en fastkilad vagn ger ett gjutmönster. Kistan skickar utfallet utan extra transportmoment. Besök Nella Voss. En senare hel kläpp kan ersätta mönstret. Ett nytt missöde tar aldrig ned en hel kläpp. Utfallet består tills världscykeln växlar. Samma kistmeddelande kan inte krediteras två gånger.

### The Crucible of Kharoven

När Orrek når gränsen för sin hälsa går han ner på knä. Håll fysiskt öppna luftluckor i åtta sekunder för att återställa draget. För 8–10 deltagare krävs två luckor, för 11–13 tre och för 14–16 fyra. Alla fyra kan användas, så ett lag kan välja sida. När för få luckor är öppna förlorar gruppen draget gradvis. Efter sammanlagt 24 sekunder med otillräckligt flöde reser Orrek sig med 35 procent liv och en ny sköld. Varken knäfall eller återhämtning ger byte.

### Händer och följeslagare

E tar ett grepp och ett nytt tryck släpper. Slag, andetag, parering, rullning och hopp kräver fria händer. Greppet släpper också om kroppen faller, stelnar, lämnar platsen eller försvinner. Peka mot en broms eller lucka och vissla med V för att be en följeslagare gå dit. Vissla mot den upptagna platsen för att be följeslagaren släppa. Vissla bort från alla platser för beredskap eller återgång. Följeslagare går längs samma karta som resten av gruppen.

Gruppen säkrar en lägereld genom att en spelare kommer inom 4,2 meter och avdelningen med alla tidigare avdelningar är avklarad. Villkoren kan uppfyllas i valfri ordning. Spelaren återvänder vid en säkrad eld i den längst framskridna avdelningen. Andra lokala framsteg består under försöket.

## Teknik och prov

Samma simulering används lokalt och online. Noden som äger en kropp skickar dess närkontakt, grepp och luftstrålar till världens gemensamma simulering av stranden. Grepp prövas på nytt mot aktuell position och ägare. Världen fortsätter med 30 steg per sekund utan åskådare. En tyst hand släpper efter 0,6 sekunder. Vid återstart släpps händerna, medan fastsatta vikter och kläppens tillstånd sparas. Världen som startas lokalt av spelet får morgonljus vid första starten och återupptar sin sparade tid. En publik server behåller väggklockan. En hissfärd skickar en sparpunkt direkt till världens ägare före eventuellt cellbyte. Ett avbrott i indata stoppar rörelse efter 300 millisekunder. E och V släpps först när klienten verkligen skickar släppt knapp.

Kör från rotmappen med Rust enligt projektets verktygskedja.

```sh
cargo test --release --locked -p karna -p server
cargo build --release --locked -p server
target/release/server robot rum --mall 0 --n 5 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 8 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 16 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 0 --n 1 --fyll 4 --ms 100 --forlust 0.02 --tid 600 --arbete
target/release/server robot rum --mall 4 --n 1 --fyll 8 --ms 100 --forlust 0.02 --tid 600 --arbete
```

På macOS arm64 klarade releasebygget 61 kärnprov, 24 serverprov och ett separat nätprov med två vanliga Session-klienter. De skapade varsin spelare. Den första gick till stranden, tog en sten, behöll greppet genom 780 millisekunders avbrott i indata, hängde upp den, lossade den och sköt luft mot klockan. Båda fick samma tid för anslaget. En riktig omstart med samma världsfil återställde anslaget, spelarens id och tiden. Testet mäter händelsen i nätet. Det mäter ingen ljudåtergivning.

`server/src/steg2.rs` provar bland annat stationsgolv, hållet E, återuppvaknande, skilda fält, väggskarvar i 360 riktningar och verklig gång genom öppen sluss. `karna/src/back.rs` provar riktning, blockering, konkurrerande händer, återhämtning och alla sex vikter.

`karna/src/mote.rs` provar mjuk ankomst, kylning, brand, fastkilning, återhämtning och luftbehov vid fyra gruppstorlekar. `server/src/sim/moten.rs` provar skydd, sköldvinkel, order, räckvidd, läger och en serie med 900 steg av eld och mycket hög skada. `server/src/hjarta.rs` provar att ett gammalt samhällstillstånd fortfarande går att läsa, att kläppen består, att dubbla transaktioner avvisas och att cykelbytet återställer byns klocka.

### Nätprov med grupper

Alla 14 gruppstorlekar i F och två extra försök med följeslagare nådde utgången med `--ms 100 --forlust 0.02 --tid 600 --arbete`. Uppmätt RTT var 160–180 ms. Tabellen visar sekunder till seger och antal fall för en körning per grupp på macOS arm64. Den här serien kördes före den sista ändringen av sparpunkten vid hissfärd. Kör om med rätt mallnummer och antal klienter enligt kommandona ovan.

| Mall och plats | 5 klienter | 8 klienter | 16 klienter | En med följe |
|---|---:|---:|---:|---:|
| 0 The Bellfoundry | 86 s / 0 | – | – | 80 s / 0 (+4) |
| 1 The House That Walks | 73 s / 0 | – | – | – |
| 2 The Blind Menagerie | 40 s / 0 | – | – | – |
| 3 The Last Lantern | 42 s / 0 | – | – | – |
| 4 The Crucible of Kharoven | – | 45 s / 2 | 67 s / 9 | 44 s / 0 (+8) |
| 5 The Sea That Swallowed Heaven | – | 35 s / 2 | 31 s / 1 | – |
| 6 The Court of Hollow Kings | – | 30 s / 1 | 33 s / 4 | – |
| 7 The Mother of Thunder | – | 35 s / 0 | 36 s / 3 | – |
| 8 The Last Exhalation | – | 77 s / 7 | 73 s / 5 | – |

Fem klienter fick vagnen i mål utan fastkilning. Gruppen med fyra följeslagare fick i stället bända loss den. Vid Orrek höll en följeslagare och spelaren varsin lucka från sekund 27 till 35. Proven visar vad datorstyrda deltagare klarar. Läsbarhet, trivsel och svårighetsgrad för människor behöver utvärderas vid spelbordet.

## Kvar för kontrakten

EC-01–03 är inte godkända genom dessa prov. Klockan använder sex fysiska provvikter och ett enda fäste. Fria föremål, alla repformer, dynamisk strömning, hinderanpassad djurväg och hela kedjan mellan väder, ånga och vegetation återstår. Luftpuffen skingrar fortfarande ångan. Nästa steg är att pröva om puffens riktning kan flytta ångan till en ledig ruta i samma lager med bibehållen livstid och ägare, utan att passera väggar. Pibble går rakt till stenen. En sten kan bara bäras på startön. Den gemensamma strandsimuleringen är reserverad för den här platsen. Prestanda för många sådana platser samtidigt, mänskliga blindprov, upplevd tydlighet och samtliga ursprungliga mål behöver mätas separat. Ingen befintlig tröskel har ändrats.

EC-05 och EC-06 kräver fler spelprov och innehåll. Vagnens acceleration beräknas längs en fixerad räls. Rummets golv är fortfarande plant. Marn, den fullständiga gjutningen, arbetarna på läktaren och de tre föregående faserna i Orreks nya förlopp återstår. Nuvarande raid använder den äldre arenans sköldstrid före Open Air. Gruppstorleken fastställs när rummet öppnas. Vid frånkoppling behöver någon annan ta över greppet. Särskilda scenarier för frivillig omstart, tillkommande personer och visuellt begriplig reflektion behöver prövas.
