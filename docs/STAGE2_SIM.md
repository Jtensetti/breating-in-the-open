# Etapp 2 · Regler och spelprov

Utgångspunkt är `design/veyr-kit-1.5.1` på 1ac5c26. Klient, server och servernoder behöver byggas tillsammans. Protokoll 3 skickar verktygsval, materialmängder och besked om kast och träff. Klient och server med version 2 behöver uppdateras tillsammans. Världsfilen får nyckeln `strand_v1` i den befintliga SQLite-boken. Ett valfritt fält `klapp` i `samhalle` bevarar utfallet från The Bellfoundry. Äldre världar utan nyckeln börjar med en orörd strand. Befintliga öars ordning, fasta objekt och nummer för tidigare Sigh är bevarade.

## Verktyg och material

Den tidigare andningsförmågan har tagits bort i både klient och server. Alla fem redskap är fast grundutrustning. Tab väljer ett redskap eller fria händer. Q hämtar material inom räckhåll och väljer redskapet som hör till källan. Höger musknapp använder det. En tom behållare kan inte ge någon effekt ens efter vila. Strid med det utrustade vapnet ligger kvar på vänster musknapp.

* [Fältutrustningen](../karna/src/verktyg.rs) följer med vid processöverlämning. Tre användningar ryms från början i varje behållare. Liksom övriga tillfälliga kroppstillstånd nollställs innehållet vid återuppvaknande och ny inloggning. Utseende, saker i väskan och frön har samma sparformat som förut.
* Bälgen har kort räckvidd. Den kan slå an kläppen och flytta ånga utan extra hopp för bäraren. En plym behåller ägare och återstående tid. Nästa ruta måste vara ledig och nåbar. Kyla ger kondens. Flaskan kan samla upp vattnet. En markruta ger högst en portion, även när två spelare ser den. Vid en nodgräns krävs att spelaren befinner sig på den nod som äger rutan. En grannod visar bara kopian. Omläggning av ägare under samma uttag kräver fler försök.
* Handens höjd följer sadeln. Vatten, glöd och is följer samma fallacceleration som kroppen. Kondensatorns korta urladdning når bara strax framför handen. Andra spelare ser redskapet. Servern skickar start och stopp för varje kast. Vid nätfördröjning kan partiklar hinna förbi en träffpunkt.
* Sikta nedåt för att prioritera en källa på marken framför en fast källa i närheten. Vid direktkontakt kan glöden tända den första rankan. Ett hinder skyddar fortfarande det som är bakom. I The Flour Vault når skopan kristallens yta från sidan. En avskärmande vägg stoppar den.
* [Simulatorproven](../server/src/verktygsprov.rs) omfattar bland annat tomma händer, väntan, släckning, is, räckvidd, förbrukning, kondens och två simuleringars rätt till samma markruta. Det sista är ett prov med två lokala kopior av fältet och samma ägarkarta. Det mäter ingen nätfördröjning.

## Spela

* **Kite's End**. Gå från 112/318 mot 115/310. Pibble hämtar felplacerade stenar och lägger tillbaka dem i egna lägen. Ta en sten med E. Bär den till linan vid 116,5/297 och tryck igen. Tunga och lätta stenar ger olika vridmoment. Ta ner vikten och lägg den på annan plats. Försök också träffa kläppen med handbälgen längs Z från några meters avstånd. Vinden påverkar försöket. En kropp i slagbanan kan stoppa kläppen.
* **Bäcken** vid Z 307. Fyll flaskan med Q och släck brinnande gräs. Den som tagit med is kan kyla bäcken till ett bärande islager. Himlaöar, yta och djup har skilda fält även där de delar X/Z. Ägaren till ett fält följer med till grannoden.
* **Old Kettle**. Stå vid stationen −12/562 och använd E för tur och retur till Little Kettle. Vid 12/562 går en andra hiss till The Flour Vault. Färden ned kräver ett aktivt folkval. Den övre hissen är fri i båda riktningarna. Hissarna flyttar kroppen direkt. Någon hissfärd i realtid finns ännu inte.
* **The Flour Vault**. Det inre utrymmet med 12 meters radie skyddar mot tryck och PvP. Gå utanför ringen och tillbaka. Maxlivet återvänder, det förlorade livet gör det inte. Tre djupband förseglar 20, 40 eller 60 med en nedre gräns på 40. Djupet saknar passiv läkning, ånga och mat fungerar. Glödtången ger ledljus när den håller glöd. Endast när Gapet är öppet släpper den norra slussen vidare mot resten av The Underfold. En retur vid 0/0 under Old Survey fungerar även efter stängning.

## Två gruppmöten

### The Bellfoundry

I sista kammaren kan vagnen skydda en spelare mot strålar. När vakten börjar sikta har gruppen 1,5 sekunder på sig. En spelare som parerar vänd mot en stråle kan rikta reflexen med sin sköld. Samma stråle kan byta riktning två gånger. Prova en 45-gradig vinkel mot repet. Kasta glöd från tången direkt på linan eller lossa den för hand med E. Vatten kan rädda en brinnande lina innan den går av.

Håll båda bromsarna och låt en tredje person kyla axeln under nedfärden. Vid för hög fart kilar vagnen fast. En person kan då hålla en broms och veva den sista sträckan. Gruppen kan öppna kistan när rummet är säkrat och vagnen nått sitt nedersta läge.

En mjuk ankomst ger Old Kettle en hel kläpp, en fastkilad vagn ger ett gjutmönster. Kistan skickar utfallet utan extra transportmoment. Besök Nella Voss. En senare hel kläpp kan ersätta mönstret. Ett nytt missöde tar aldrig ned en hel kläpp. Utfallet består tills världscykeln växlar. Samma kistmeddelande kan inte krediteras två gånger.

### The Crucible of Kharoven

När Orrek når gränsen för sin hälsa går han ner på knä. Håll fysiskt öppna luftluckor i åtta sekunder för att återställa draget. För 8–10 deltagare krävs två luckor, för 11–13 tre och för 14–16 fyra. Alla fyra kan användas, så ett lag kan välja sida. När för få luckor är öppna förlorar gruppen draget gradvis. Efter sammanlagt 24 sekunder med otillräckligt flöde reser Orrek sig med 35 procent liv och en ny sköld. Varken knäfall eller återhämtning ger byte.

### Händer och följeslagare

E tar ett grepp och ett nytt tryck släpper. Slag, verktygsbruk, parering, rullning och hopp kräver fria händer. Greppet släpper också om kroppen faller, stelnar, lämnar platsen eller försvinner. Peka mot en broms eller lucka och vissla med V för att be en följeslagare gå dit. Vissla mot den upptagna platsen för att be följeslagaren släppa. Vissla bort från alla platser för beredskap eller återgång. Följeslagare går längs samma karta som resten av gruppen.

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

Två nätprov går genom vanliga Session-klienter. I det ena hänger spelaren en sten, lossar den och pumpar bälgen mot kläppen. Greppet och verktygsvalet ska tåla varsin 780 ms lucka i indata. I det andra räcker en tung sten och en lina. Båda fick samma tid för anslaget. En riktig omstart med samma världsfil återställde anslaget, spelarens id och tiden. Testet mäter händelsen i nätet. Det mäter ingen ljudåtergivning.

`server/src/steg2.rs` provar bland annat stationsgolv, hållet E, återuppvaknande, skilda fält, väggskarvar i 360 riktningar och verklig gång genom öppen sluss. `karna/src/back.rs` provar riktning, blockering, konkurrerande händer, återhämtning och alla sex vikter.

`karna/src/mote.rs` provar mjuk ankomst, kylning, brand, fastkilning, återhämtning och luftbehov vid fyra gruppstorlekar. `server/src/sim/moten.rs` provar skydd, sköldvinkel, order, räckvidd, läger och en serie med 900 steg av eld och mycket hög skada. `server/src/hjarta.rs` provar att ett gammalt samhällstillstånd fortfarande går att läsa, att kläppen består, att dubbla transaktioner avvisas och att cykelbytet återställer byns klocka.

### Nätprov med grupper före verktygsbytet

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

### Gruppspel med verktygen

I `9b2f36f` fastnade fem provspelare i The House That Walks. Gruppen hade vatten kvar men slaggen och porten var fortfarande kvar efter 600 sekunder. En separat grupp hann igenom på 69 sekunder. Utifrån den första loggen går det inte att avgöra exakt varför gruppen fastnade. [Två riktade prov](../karna/src/hjarna.rs) avslöjade fel som kunde återskapas.

* En fiende sex meter bort bakom en stängd port fick följet att avbryta arbetet med att öppna den. Följet kontrollerar nu om det går att nå fienden. När porten öppnas ska samma fiende kunna avbryta arbetet igen. Efter ändringen i `ec378e0` klarade samtliga 16 grupper provet. Ytterligare fyra försök med fem spelare i The House That Walks tog 77, 91, 88 och 86 sekunder.
* När handen visades tre beslut för sent kunde gruppmedlemmen gå förbi flaskan och använda en tom skopa. Följet väntar nu in det valda verktyget. Om valet uteblir försöker det igen efter 0,6 sekunder. Provet omfattar både marken och Urandans rygg, fyra fördröjningar från 0,1 till 0,5 sekunder samt förlust av det första bytet i hälften av fallen. Varje försök måste använda vatten ur rätt flaska.

Den nya serien på servern ur `cd4a1c3` klarade alla 16 prov med samma nätvillkor (`--ms 100 --forlust 0.02 --tid 600 --arbete`). Varje ruta visar sekunder och fall. De 16 fallen i två grupper med 16 deltagare motiverar en ny kontroll av hur väl det går att läsa varningar och hitta tillbaka efter ett fall. [Resultat för samtliga grupper och det tidigare stoppet](stage2/mac-grupper-20261228.txt)

| Mall och plats | 5 klienter | 8 klienter | 16 klienter | En med följe |
|---|---:|---:|---:|---:|
| 0 The Bellfoundry | 87 s / 0 | – | – | 77 s / 0 (+4) |
| 1 The House That Walks | 75 s / 0 | – | – | – |
| 2 The Blind Menagerie | 43 s / 0 | – | – | – |
| 3 The Last Lantern | 58 s / 1 | – | – | – |
| 4 The Crucible of Kharoven | – | 49 s / 1 | 63 s / 16 | 47 s / 0 (+8) |
| 5 The Sea That Swallowed Heaven | – | 37 s / 2 | 39 s / 1 | – |
| 6 The Court of Hollow Kings | – | 25 s / 1 | 36 s / 5 | – |
| 7 The Mother of Thunder | – | 34 s / 0 | 36 s / 2 | – |
| 8 The Last Exhalation | – | 81 s / 9 | 83 s / 16 | – |

Tre separata grupper om fem i The House That Walks körde dessutom med `--ms 240 --forlust 0.02`. De fick 328–350 ms i uppmätt tur-och-returtid. Samtliga nådde kistan, efter 107, 124 respektive 146 sekunder. Gruppen på 124 sekunder föll två gånger. Det här är korta försök med simulerad nätstörning på en och samma Mac. De ger inget mått på serverkapaciteten.

### En skvätt på två spelare

I [nätprovet på Kite’s End](../server/tests/kites_end.rs) fyller Aster flaskan i bäcken, går till det torra gräset och häller ut en portion. Briar går fram till samma pöl. När båda klienterna ser samma våta ruta begär de vatten i samma inmatningssteg. En enda portion ska gå att ta upp. Båda ska se den försvinna och summan ska stanna på tre trots upprepade försök. Det spelar ingen roll vem som hinner först. Provet klarades fem gånger i olika lokala världar. Det säger inget om två processer som just då byter ägare till rutan.

I ett andra försök hämtar Aster vatten från bäcken. Briar tar glöd vid lägerelden. Aster häller ut en portion på en torr gräsplätt och väljer bälgen. Briar kastar en glödbit på den våta fläcken. Aster riktar bälgen mot ångan. Båda klienterna måste se en våt ruta, sedan ånga och till sist samma ånga två meter bort medan ursprungsrutan är tom. Aster har då två portioner vatten kvar i flaskan och Briar två glödbitar i tången. Provet startar en vanlig server i en ny värld. Båda spelarna går till källorna från startpunkten med vanliga knapptryckningar. Inga föremål eller positioner sätts av provprogrammet. Försöket klarades i fyra nya världar med utvecklingsbygget och en med det optimerade bygget.

## Kvar för kontrakten

EC-01–03 är inte godkända genom dessa prov. Klockan använder sex fysiska provvikter och ett enda fäste. Fria föremål, alla repformer, dynamisk strömning, hinderanpassad djurväg och hela kedjan mellan väder, ånga och vegetation återstår. Den första luftstöten kan nu flytta en ångplym en ruta. Fritt flöde, vindens fortsatta inverkan och förflyttning över nodgränser återstår. Pibble går rakt till stenen. En sten kan bara bäras på startön. Den gemensamma strandsimuleringen är reserverad för den här platsen. Prestanda för många sådana platser samtidigt, mänskliga blindprov, upplevd tydlighet och samtliga ursprungliga mål behöver mätas separat. Ingen befintlig tröskel har ändrats.

EC-05 och EC-06 kräver fler spelprov och innehåll. Vagnens acceleration beräknas längs en fixerad räls. Rummets golv är fortfarande plant. Marn, den fullständiga gjutningen, arbetarna på läktaren och de tre föregående faserna i Orreks nya förlopp återstår. Nuvarande raid använder den äldre arenans sköldstrid före Open Air. Gruppstorleken fastställs när rummet öppnas. Vid frånkoppling behöver någon annan ta över greppet. Särskilda scenarier för frivillig omstart, tillkommande personer och visuellt begriplig reflektion behöver prövas.

## Vattenskålar i år 143

I [L-02](LORE.md) läser invånarna en vindvändning i vattenytan. Vid brofästet på Kite’s End och vid varje ändpunkt av hissarna finns nu fem exemplar av samma svarvade skål. Håll utkik under de fyra stilla sekunderna före varje vändning. Signalen kommer från `vindvarsel(t)` i [varld.rs](../karna/src/varld.rs). Den använder samma tid och funktion som serverns vind, förskjuten fyra sekunder när luften står still. Inga tidtagare startas vid inloggning. Vattnet är en separat yta med lokal höjdförskjutning och ändrade normaler.

Ett Rust-prov jämför 600 tidpunkter per minut med tre olika starttider. Det kontrollerar att ringen föregår rätt vind, att utslaget växer under pausen och att signalen upphör när vinden kommer. Godot-provet räknar skålarna, kontrollerar deras placering och att vattnet har en egen materialyta. Avläsning på håll, skuggor och kontrast i dämpat ljus återstår. Be en spelare förutspå seglets rörelse före och efter ett byte av lager utan att berätta hur skålarna fungerar.

## Handel och karavaner på Mac

I ett separat nätprov med tre samtidiga klienter klarade handeln 22 av 22 krav, inklusive priser, väskor, avgift, avstånd, omstart och avstämning. Karavanprovet klarade 15 av 15. Efter att en provprocess försvunnit fick ägaren tillbaka rätt insats. En annan eskort kom fram med vinst. Samtliga spelare var datorstyrda. Öppna två riktiga fönster med olika spelare vid nästa prov och pröva återkallelse medan en annan spelare försöker köpa.

```sh
target/release/server robot prov --del handel --port 23000
target/release/server robot prov --del karavan --port 23200
target/release/server robot prov --del tak --port 23350
python3 tools/takprov.py
```

Sista serverprovet använde en ny databas med 100 000 sparade karaktärer. Nummer 100 000 loggade in och nästa nya karaktär fick id 100 001. Detta ger fyra av fyra kontroller i provet. Det mäter ingen samtidig belastning. Vid den statiska kontrollen behövde åtta träffar granskas. De gällde antal nödvändiga bromsgrepp samt höjden på innertak och valv. Efter precisering av tre lokala namn identifierade samma oförändrade kontroll 29 träffar och inga oklassificerade gränser. Den kan bara upptäcka villkor i de former den söker efter.
