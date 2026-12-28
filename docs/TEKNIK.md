# Teknik: en värld utan fast spelargräns

## Vad "ingen övre gräns" betyder

- **I designen:** ingen siffra i kod, protokoll eller innehåll begränsar världens befolkning. En serverägare kan själv sätta ett tak för sin maskin.
- **I världen som helhet:** fler spelare hanteras med fler processer och maskiner.
- **På en och samma plats finns en fysisk gräns.** Om alla ställer sig på samma kulle måste alla veta vad alla gör, och arbetet växer med kvadraten på antalet. Ingen spelserver slipper det. Då sänks detaljerna för det avlägsna först, i steg. En inloggningskö är sista utvägen.

Hur många en maskin klarar är okänt tills det har mätts. Inga siffror lovas innan dess.

## Uppbyggnad

| Del | Val | Varför |
|---|---|---|
| Klient | Godot 4.8 | Fri licens. Mål för Windows, Linux och macOS enligt T-06 |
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

## Veyr · Förslag till fortsatt färd

**Status för etapp 1.** T-01–05 är en teknisk plan och provspecifikation för [W-11–12](WORLD.md). Dagens [varld.rs](../karna/src/varld.rs) har 32 m terrängbitar, elva angivna öar, fyra centrum och en yttre avtoning med `VARLD_R = 1450`. [karta.gd](../spel/skript/karta.gd) räknar positioner mot 3 000 m. En större radie skulle lämna både höjdleden, precisionen och de fasta tabellerna olösta. Behåll gamla världars regelversion. Börja med en ny provvärld.

### T-01 · En adress som håller hela vägen hem

Behåll positiv x österut och positiv z söderut. Dela vardera axeln i områden om 1 024 m. Ange området som tecknat 64-bitars heltal och lokal position i millimeter. Lägg till höjd, lager och eventuell instans. Samma adress på kartan ger tre besläktade platser. En fysisk lucka hör till ett bestämt lager och dess förbindelse. Ett flygande objekts hemadress, rörelsebana och aktuella lokala läge är olika uppgifter.

```rust
// Ett axelsteg i simuleringen. Fel lämnar föregående adress orörd.
fn advance(area: i64, local_mm: u32, delta_mm: i64) -> Option<(i64, u32)> {
    const SPAN: i64 = 1_024_000;
    if i64::from(local_mm) >= SPAN { return None }
    let next = i64::from(local_mm).checked_add(delta_mm)?;
    Some((area.checked_add(next.div_euclid(SPAN))?,
          next.rem_euclid(SPAN) as u32))
}
```

Varje sida rymmer 16 ägarceller om 64 m eller 32 terrängbitar om 32 m. Dela lokalt med 64 000 respektive 32 000 för rätt index. Ge skilda lager egna ägare när belastningen kräver det. Jämför först områdesavstånd med bred heltalsaritmetik. Dra ifrån gemensamt origo **före** konvertering till lokala flyttal. Behåll rest för delsteg under en millimeter. Positionspaket, återspelning, vägval, räddningspunkter och kartnålar behöver samma adressformat. Ett nytt nätformat kräver versionsförhandling.

| Utgång och steg i mm | Väntat resultat | Fel som fångas |
|---|---|---|
| (0, 0) − 1 | (−1, 1 023 999) | Avrundning mot noll |
| (−1, 1 023 999) + 1 | (0, 0) | Samma plats ägs två gånger |
| (7, 250) − 2 048 500 | (4, 1 023 750) | Flera hopp i ett steg |
| (1 000 000 000, 42) + 1 | (1 000 000 000, 43) | Millimetern försvinner i ett stort flyttal |
| Största områdesnummer, 1 023 999, steg +1 | Fel, föregående punkt kvar | Omslag till andra sidan världen |

Det finns en ändlig representationsgräns. Ingen sista kust ska byggas in i innehållet. På klienten flyttas origo i hela områden vid ett och samma bildsteg för kamera, fysik, ljud, tyg, partiklar, händer och alla objekt i en interpolation. Räkna hastighet mellan två lägen i samma referenssystem. Testa ett rep med fästena på olika sidor, fallande last, optiskt sikte och samtidig åska under förflyttningen.

### T-02 · Samma terräng oavsett ankomstriktning

1. Beräkna större vattendelare, kustområden och färdleder från frö, generatorversion och regionadress. Handlagda platser i atlasen anger anslutningar, höjdintervall och reserverad yta i samma system. Spara områdets grundversion så att en ny algoritm inte flyttar en befintlig hamn.
2. En gemensam kant identifieras av det ordnade paret grannadresser. Dela höjdprover, flöde, vägtyp, passage och material. Hörn får gemensam nyckel för fyra områden. För att beräkna lutningen vid gränsen behövs även nästa prov på andra sidan. Varken trådordning, språkval eller antalet inloggade får påverka resultatet.
3. Härled The High Drift och The Underfold från gemensam relief. Spara en förbindelse med källa, mål, öppningsvillkor, synligt tecken, alternativ väg och säker landning. Kontrollera lednätet för alla vindfaser och när en pelare slocknar. En redan påbörjad återresa får aldrig bli omöjlig.
4. Filtrera fram en lokal historia enligt W-11. Välj råvaror, näringar, djurspår och vägar som kan upprätthålla den. Kontrollera harmlös flyktväg och minst två sätt vidare innan en bygd godkänns. Logga återkommande kombinationer i provkörningen. Bestäm namn ur den egna kulturens ordlista, behåll plats-ID vid namnändring.

**Motprov.** Låt två processer bygga en och samma kust i omvänd ordning från tom cache. Jämför höjder, normaler, flodmynningar, kartbild, lokala namn och passager. Flyg ned rakt i ett delat hörn. Prova i de fyra kvadranterna, efter omstart och efter cachetömning. En enda spricka som blockerar en last är ett färdfel även om marken ser hel ut.

### T-03 · Endast det som behövs nu

| Avstånd och ansvar | Innehåll | När arbetet ändras |
|---|---|---|
| Inom verkan | Servern simulerar kropp, kemi, projektil, grepp, last, stöd och hot. Klienten förutsäger rörelse med samma regler. | Räckvidden inkluderar vad som kan korsa zonen innan nästa säkra uppdatering. En sak utanför kameran kan fortfarande träffa. |
| På väg in | Förbered höjder, kollision, större nät och aktuella ändringar längs möjlig bana. | Börja minst vid maximal färdhastighet gånger uppmätt 99:e percentil för hämtning och byggtid plus bromssträcka och säkerhetsmarginal. Räkna även på fall, kast, snabb färja och tvär gir. |
| Horisont och andra lager | Låg detaljgrad, avrinningslinje, ösilhuett, rök, fanor, vind, färjetid och större rörelser. | Uppdatera när tecknet ändras. Skicka inga dolda individpositioner. Prioritera kända resmål och tydliga angreppsvarsel före ornament. |
| Utom synhåll | Beständig lastbok, ändringar och tidssatta förlopp. Beräkna läge längs led på nytt vid inträde. | Väck vid uppnådd hållpunkt, möte eller ändring av väg. Utse en ansvarig process innan ett möte kan avgöras. |

Använd skilda gränser för inläsning och avlastning så att en spelare på en bro inte växlar fram och tillbaka varje bildruta. Återanvänd geometri. Mät kölängd, minnestopp, missade simuleringssteg, väntan på kollision och senaste stabila mark. Om underlaget uteblir ska resenären få en säker väntpunkt och försöket bokföras som avbrott. Att falla igenom eller tyst flyttas tillbaka är underkänt.

Kartvyn utgår från en vald adress och skala. Visa närmiljö, kända vägar och lodlinje separat. Byt höjd utan att tappa markmålet. Rendera från samma platser och leddata som världen. Spara privata markeringar separat från offentliga förändringar. En vägbeskrivning får aldrig avslöja en annan persons dolda upptäckter.

### T-04 · Orsak, överlämning och världens minne

**Exempel.** En resenär lossar en motvikt på Kite's End. Ett bronslod faller i sitt slutna schakt och drar en hiss från marken. I djupet ser man dammet när bromsen griper. Kedjan är en uppsättning uttalade mekaniska förbindelser. Skada från fredad höjd följer aldrig med. En orelaterad brand på samma kartpunkt stannar i sitt lager.

- Servern ger impulsen en identitet, orsak, starttid, riktning, mål, sista giltiga tid och tillåten verkan enligt S-02. Vid en fördröjd verkan prövas även aktuellt skydd. Ett svar i motsatt riktning får en egen orsak knuten till samma förlopp. Bryt återkoppling vid redan behandlat steg. Upprepad leverans kan aldrig flytta lodet två gånger.
- Överlämna en bärare tillsammans med passagerare, grepp, vagn och last vid samma simuleringssteg. Avlämnaren föreslår nästa ägare och stegnummer, mottagaren bekräftar underlag, hjärtat bokför ägarbytet. Gamla meddelanden med föråldrad ägarversion får ingen verkan. Återuppta senast bekräftade steg efter krasch.
- Genererad mark kan försvinna ur minnet. En fälld bro, ett betalt bygge, en förlorad last, ett tämjt djur och en återhämtningstid måste finnas kvar i världens lokala databas. Skriv händelse-ID och utfall tillsammans. Komprimera historik till en ny lägesbild först efter kontroll av ägande och ännu ej utförda följder. Spara bara data som krävs för spelet.
- Simuleringen följer aktiv världstid enligt G-06. Belägringsvarsel har egen klocka enligt S-06. Prova avstängning mitt i färden, under ett tillfälligt avtal och mellan öppning och nedstigning. Stängda servrar ger aldrig gratis gods eller förlorade hem.

### T-05 · Flytt av gamla världar och mätprotokoll

Behåll den gamla klienten och servern tillsammans. Öppna den äldre världen med rätt version. Stäng eller ta en konsekvent kopia av hela databasen före konvertering. Testa en ny fil med versionsmärkta koordinater, sparade landmärken och äldre föremåls-ID:n. Bevara den besökta kärnan i dess ursprungliga skala där ett byte skulle flytta ett hem. Kring dess gräns behövs en särskilt prövad förbindelse till den nya terrängen. Dokumentera avvikande vägar, konflikter med ny handbyggd geografi och varje påverkad ägare. Välj aldrig tyst en ersättningsplats. Misslyckas kontrollen används originalet med föregående version.

Kör [W-12](WORLD.md) i ny värld och migrerad kopia. Variera nätfri ensamresa, två klienter i motsatt riktning och samtidiga folksamlingar enligt [GOAL](GOAL.md). Avsluta processen före och efter överlämning. Logga lokalt med spelarens medgivande. Redovisa varje kombination av frö, version, maskin och färdsätt.

| Mätning | Underlag som måste finnas med |
|---|---|
| Resa | Verkligt avstånd per lager, längsta obrutna etapp, stopp, saknade farleder, sömmar och positionsfel vid återkomst. |
| Kostnad | Tid per simuleringssteg och bild i median, p95, p99 och värsta fall. CPU, GPU, nät, högsta minne, kvarvarande minne efter återresa och storlek per tusen besökta områden. |
| Beständighet | Jämför innehav, individer, baser, fartyg, kartmärken, förbindelser och pågående avtal före och efter. Verifiera även export, import och återgång till den äldre kopian. |
| Upplevelse | Tre resesällskaps vägbeskrivningar, igenkännbara orter, bortvalda mål och faktisk återkomst. En växande mängd genererad mark kan aldrig ensam godkänna W-12. |

Ingen siffra i denna plan är ett uppmätt prestandaresultat.

<a id="t-06"></a>

### T-06 · Samma värld på tre datorer

**Målbild.** Windows, Linux och macOS ska kunna starta klient och egen server utan nät. Steam ska kunna leverera motsvarande paket på varje plattform. Spelregler, världsformat, versionskontroll och skydd hålls gemensamma. Spelaren ska kunna flytta sin egen värld mellan två system när den är avstängd, behålla sitt språk och binda om styrningen på den nya datorn.

**Utgångsläge vid etapp 1.5.** [bygg.sh](../tools/bygg.sh) hanterar Linux och Windows. Dess andra gren behandlar även okända mål som Windows. Kör aldrig skriptet med argumentet `macos` i detta skick. [Exportvalen](../spel/export_presets.cfg) och [GDExtension](../spel/klient.gdextension) saknar Mac. [huvud.gd](../spel/skript/huvud.gd) letar först efter servern bredvid programmet. Behåll förregistreringen av tillägget före första import även på nya byggmaskiner.

| Mål | Föreslagen leverans och startprov | Vanligt falskt positivt resultat |
|---|---|---|
| Windows x86-64 | `breathing.exe`, separat PCK, `klient.dll`, `server.exe`. Installera i en katalog med mellanrum. Starta utan Rust eller Godot på maskinen. | En lokal utvecklingsserver hittas i källträdet. |
| Linux x86-64 | `breathing.x86_64`, separat PCK, `libklient.so`, körbar `server`. Prova skiftlägeskänsliga sökvägar, skrivskyddad installation och verklig grafik. | Filen finns men kan inte köras efter uppackning. Ett prov utan grafik bevisar ingen bildfrekvens. |
| macOS | Föreslagen universell `.app`. Bygg server och `libklient.dylib` för `aarch64-apple-darwin` och `x86_64-apple-darwin` på Mac. Sammanfoga respektive par med `lipo`. Lägg servern med klienten i `Contents/MacOS/`, tillägget i `Contents/Frameworks/` och PCK i `Contents/Resources/`. Kontrollera Godots faktiska sökvägar från den packade appen. | Start i redigeraren döljer saknad binärdel, sökväg eller signering i en nedladdad app. Test på Apple Silicon säger inget säkert om en fysisk Intel-Mac. |

**Nästa byggändring.** Validera målnamn före borttagning av gamla byggkataloger. Ge Mac ett eget exportval och matchande debug- och releasebibliotek. Ersätt Linuxbundna verktyg och flaggor i Mac-steget. Kontrollera båda arkitekturerna i samtliga tre binärer. Färdigställ allt innehåll före signering, inklusive server, bibliotek och licenser. Signera inifrån och ut och kontrollera den leveransväg som faktiskt ska användas. Pröva nedladdning, första start, omstart, serverstopp och sparning på ren dator. Utgå från [Godots exportguide för macOS](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_macos.html) och verifiera valen i den låsta motorversionen. Detta är byggarbete som återstår.

**Provmatris.** Låt vart och ett av de tre systemen stå värd. Låt alla tre ansluta till varje värd. Flytta last och byt cell under gemensam färd. Avsluta kontrollerat medan en annan klient lämnar. Läs in en kopia på nästa system och jämför världsversion, individ, ägare, tillstånd, skydd och språkval. Kör sedan privat utan nät eller Steam på var och en. Upprepa på de levererade paketen efter uppdatering samt med spelkontroll och återansluten skärm. Håll lokala världar i skrivbar användarkatalog. Flytta en konsistent kopia av en stängd databas. Synka aldrig en öppen världsfil via en butikstjänst.

Redovisa exakt revision, operativsystem, processor, grafik, styrsätt, direktstart eller Steam, inläst tillägg, startad serverversion, stopp och nästa laddning. Separera skapad fil, godkänd paketstruktur, lyckad start och spelprov. Rapportera okörda kombinationer som ej prövade. [EC-14](EXPERIENCE_CONTRACTS.md) och [Mål 2](SENARE.md) gäller även leverans från butik.

**Tillägg på modellgrenen 1.5.1.** [Lokala verktyg](../tools/desktop/README.md) innehåller en första Mac-implementation som arbetar i en temporär projektkopia. De ordinarie exportvalen i `spel/` och det ordinarie byggskriptet är oförändrade. Kontrollera strukturen på varje paket med `check.py` och granska tre separata leveranser med `steam_preview.py`. Verifiering på verkliga målsystem återstår.
