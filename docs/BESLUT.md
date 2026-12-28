# Beslut

Val som gjordes under bygget och som går att ändra. Se [GOAL](GOAL.md) för krav och godkännande. Tabellen nedan gäller den äldre implementationen. För målbilden, se avsnittet om Veyr längst ned.

| Val | Varför |
|---|---|
| Allt i världen är ett material med ett tillstånd, och en enda funktion (`kemi::paverka`) avgör vad som händer | Nytt innehåll blir en rad i en tabell, inte ny kod. Reglerna gäller alla lika |
| Landskapet räknas fram ur koordinaterna, i klient och server med samma kod | Inget behöver skickas eller lagras. Bara det som är nära finns i minnet |
| Vandrande öar, labyrintväggar och världens andning är funktioner av klockan | Alla ser samma sak utan nättrafik |
| 30 steg i sekunden, 10 uppdateringar i sekunden till klienten | Klienten räknar själv ut sin rörelse med serverns regler |
| Världen är delad i rutor om 64 m som delas mellan processer efter belastning | Fler spelare möts med fler processer |
| Det avlägsna skickas mer sällan, aldrig inte alls | En trång plats blir grövre på håll i stället för att stänga någon ute |
| Hjärtat äger alla föremål i en dubbel bokföring. Först disk, sedan svar | En krasch kan varken dubblera eller tappa något |
| Följeslagare, robotar i proven och autopiloten har samma hjärna | Det som provas är det som spelas |
| Klientens nätkod är samma för människor och robotar | Robotarna har inga genvägar |
| **Trafiken är inte krypterad än.** Inloggningen använder en nyckel som skapas på din dator och som servern bara sparar hashad, men den som avlyssnar nätet ser trafiken | Hemma och på eget nät spelar det mindre roll. Måste lösas före en officiell värld, se SENARE.md |
| Faller du i kriget om vindpelarna vaknar du i ett fältläger bakom ditt folks sida | Slaget fortsätter i stället för att tunnas ut |
| Trötta armar tappar inte vingen, du sjunker bara fortare | En ny spelare ska överleva sin första färd ner från himlen |
| Fiende eller inte avgörs av platsen där den andre står | Samma svar som skadan ger. I en fredad by är ingen röd |
| Huvudklientens modellbygge, effekter, ljud och musik är koddrivna. Illustrationer och fristående modellstudier har egna källor | Se [CREDITS](../CREDITS.md). Håll studier utanför spelets export tills prestanda och spelbarhet är prövade |
| Klienten använder Godots enklare grafikläge | Ska gå på äldre datorer. Inte provat på riktigt grafikkort |
| En världsfil är låst medan den är öppen | Två servrar på samma fil skulle skriva över varandra |
| Din egen blixt kan kedja tillbaka till dig om du är blöt | Så står det i SPELET.md. Hjärnan för följeslagare och robotar undviker det |
| Den som reser försvarar sig men jagar inte, och springer med halva livet kvar | Hjärnan kunde fastna i en strid på vägen |
| Servern säger REDO först när en process har tagit hand om världen | Annars nekades den som loggade in snabbast |
| En process anmäls till hjärtat innan dess första meddelande läses | Meddelandet kunde komma först och kastas. Då stod processen utan arbete: 184 av 63 665 starter, efter ändringen 0 av 227 002 |
| Musens känslighet är densamma i alla fönsterstorlekar | Godot räknar annars om rörelsen till menyernas mått |
| Träffblixten på en boss tänds högst en gång i sekunden | Annars är den vit hela tiden när många slår |

## Karaktärsfiler och fusk
En karaktärsfil ligger på spelarens egen dator och går därför att ändra. Import är på i den egna världen, och filen måste vara oförändrad för att sakerna ska följa med (se underskriften nedan). I en värld som är öppen för andra (`--publik`, `--noder` över 1 eller `hjarta`) är import av tills ägaren väljer `--import`. Även när import är på sätter servern gränser för styrka och tar bort klan och utrustning på kroppen.

## Prov som ändrades efter att de fallit, och återställdes
GOAL.md säger att prov och krav aldrig får ändras för att få PASS. Sex prov hade ändrats så. Alla är tillbaka i sin första form, och spelet rättades i stället.

| Prov | Vad som ändrades i spelet i stället |
|---|---|
| Inget tak (C) | Koden skriver inte längre formuleringen som fällde granskaren |
| Kapacitet (D) | Inget. De första antalen mäts igen, plus högre |
| Väskor mot boken (E), 3 s | Maten går åt vid första tuggan, efter 1 s. Förut gick den åt när måltiden var klar, precis när jämförelsen gjordes. Blir du avbruten efter tuggan är maten förbrukad utan verkan |
| Märkt inför hela världen (G) | Ett besked skickas direkt till alla i stället för att vänta på varje spelares tur |
| Ändrad karaktärsfil ger inga saker (H) | Världen skriver under filen (Ed25519). En äkta fil tar med sig allt, enligt löfte 5. Ändras en siffra följer bara namn och folk med |
| Musen vrider blicken utan skärm (I) | Spelet håller själv reda på om musen styr blicken |

**Gränsen för underskriften.** Den visar att filen inte ändrats sedan en värld sparade den. Den som driver en egen värld kan fortfarande ge sig själv saker där och spara en giltig fil. Därför är import fortfarande av i öppna världar tills ägaren väljer det. Nyckeln bor i världsfilen: den som har världsfilen kan skriva under i dess namn.

## Veyr · Etapp 1

Följande är designbeslut och provvärden för nästa bygge. Behåll [ursprunglig beskrivning](https://github.com/Jtensetti/breating-in-the-open/blob/7984034950e216e371e2e41ffa3c25b79e1d4538/docs/SPELET.md) som jämförelse. Källnycklar och kända avvikelser finns i [GAP_ANALYSIS](GAP_ANALYSIS.md). Inget i denna lista innebär att en sparfil redan har flyttats.

| Fråga | Val och motiv | Risk och kontroll |
|---|---|---|
| Namn | Behåll arbetstiteln Breathing in the Open. Veyr får egna eller engelska namn även i svensk text. Namnbyten kopplas till befintliga ID:n enligt N-04. | En spelare med en gammal väska ska känna igen sina saker. Följ nummer, symbol och egenskap hela vägen till import. |
| Omfång | Fyra hemländer förblir tätt sammanbundna kring The Common. Nya kuster, vägar och samhällen kan fortsätta utanför tolv yttre landskap och fyra hav. Samma karta på tre höjder. | Tomma mil och kopior ska falla i W-12. Flytta aldrig en befintlig gård vid ett versionsbyte utan en verifierad övergång enligt T-05. |
| Makt | Skilj fyra regionala Breath Pillars från fem Windspires i The Common. Endast de fem senare räknas vid övermakt. | En ny raid eller kontinent får aldrig späda ut tröskeln på fyra av fem. S-04 och G-06. |
| Förtroende | Ett gemensamt beslut från servern vid 33 och 67. Värdet 65 ger Wary på ytan. Road Oath kan ge två följen högst 20 minuters vapenvila. | Skylt, karta, sikte och faktisk träff ska överensstämma även vid återanslutning. S-02–03. |
| Svek | Bilaga 04 låter ett enda rån vända hela relationen direkt. I försöket utlöser ett brutet sigill omedelbar konflikt på vägen, med 30 s för reträtt och fortsatt gruppskydd. Två oberoende avtalsbrott kan tända hela folkparet. | En del av chocken försvinner. Pröva om vännerna vid utgången fortfarande måste fatta ett svårt beslut och om en ensam sabotör kan förstöra hela serverns kväll. |
| Djupet | Föreslagen ändring från baslinjen. Allians ger inget automatiskt skydd mellan främmande folk utanför grupp, klan och säkra platser i The Underfold. Överordnade skydd enligt S-02 gäller. | Visa risken före nedfärden och låt passagerare lämna. Prova märkning, vapenvila och indirekt skada. |
| Färd | Bilaga 03 begränsade motorfordon. Det senare vägvalet i 04 ger vind, dragdjur och fysisk rörelse före motorer. Allt rörligt ska reagera på ett ridförsök enligt M-02. | En liten kropp kan dra en tråd. En tung kropp kräver balans. Särskilt prov för fem aktiva arbetsuppgifter i M-03. |
| Kraft | Ett tungt slag bryter is med spelets befintliga faktor 2,5. Bilaga 03 angav dubbelt. Prova tydliga motdrag och skydd mot upprepning. | Nuvarande regel för lätt träff behöver granskas. Testa sida vid sida i C-07. P-01 föreslår avtagande kroppsliga fördelar. Redovisa påverkan på äldre karaktärer före beslut om migrering. |
| Utseende | Den gyllene lunden är riktmärke för Kite's End. Varje annat hem får egna material och silhuetter. A-02 fördelar de fyra förlagornas funktion. | Silhuett och spelhandling måste gå att läsa i skugga, på håll och i trängsel med låg grafik. Jämför verkliga spelbilder med A-07. |
| Godkännande | A–J behålls och K–Q kräver observationer i spel. Fristående 3D-studier är underlag för skala. | En robot kan pröva korrekthet. Endast människor kan visa att en avstickare var lockande eller att samarbetet kändes meningsfullt. |

Vid ändring av en rad, lägg till datum, versionslänk, tidigare avsikt, vad som gick förlorat och ett jämförbart försök. Bevara även misslyckandena.

## Veyr · 2026-12-28 · Etapp 1.5

Jämför med [etapp 1](https://github.com/Jtensetti/breating-in-the-open/tree/77614b426f323aeb18256d300deabe881ed91672). [Prov och källor](EXPERIENCE_CONTRACTS.md).

| Fråga | Tidigare läge och beslut | Vad vi riskerar och hur det syns |
|---|---|---|
| Spelarens frihet | Etapp 1 gav G-02 och G-07. SC-01–18 ger konkreta möjligheter, lika användbara ur ordning, mitt i en cykel och utan repliker. | En förberedd höjdpunkt kan utebli. Gå därifrån, låt någon annan ingripa, kom tillbaka och försök läsa följden. EC-01–03, 08–11. |
| Bild och ljud | Fyra konceptmålningar och två formstudier får sällskap av 72 bildrutor. Avvikande proportioner, dolda händer och varierande väder är vanliga i materialet. | Följ A-04–07, M-01–05 och de verkliga förvarningarna i C och D. Prova avstängt ljud och låg grafik från spelarens position. EC-04, 05, 13. |
| Datorer och butik | J gällde Windows och Linux. Lägg till macOS. Steam ska erbjuda alla tre parallellt med fristående spel. | Fler kombinationer att underhålla. Varje leverans måste kunna starta sin egen server. Testa utan Steam installerat. EC-14, T-06 och samtliga ägandelöften. |

## Etapp 2 · 28 december 2026

* Utgångsgren `design/veyr-kit-1.5.1`, arbetsgren `development/veyr-stage-2`. Vi bevarar de handlagda platserna i den spelbara kartan medan en separat generator prövar navigering på stora avstånd. Dess yttersta provadress är ingen spelbar hamn.
* En ny lokal värld börjar på morgonen. En återöppnad värld behåller tiden. En spelare som väljer att stanna på ön kan vänta med folkvalet.
* Pibble, vikterna och kläppen hör till världen och kan observeras av flera klienter. Utfallet i The Bellfoundry kan höras i Old Kettle. Vi prövar först ett begränsat antal föremål och en fysisk upphängning.
* Den permanenta raden med tangentkommandon fanns i den äldre klienten. Spelaren ska få se bäcken och djuret innan någon ger ett råd. Kontrollerna finns kvar i inställningarna och spelarhjälpen. `Visa råd` styr även tangentpåminnelsen i siktet.
* Ingen i Veyr kan andas in element. Veyrs kretslopp märks i vind, vatten och tryck. Förändringar i världen kräver en källa och en fysisk väg. Den gamla reservmätaren är borttagen, liksom gratis luft när en behållare är tom. Världens väder och kropparnas vanliga andning finns kvar.
* I den spelbara versionen får varje ny resenär samma uppsättning med handbälg, glödtång, vattenflaska, isskopa och kondensator. Det är ett första balansförsök. Redskapen sitter på resenären och kan ännu inte byta ägare. Pröva vad en spelare förstår av en flaska vid bäcken och av en lös sten vid klockan innan vi låser vilka redskap en ny resenär ska bära.
* Utspridning av eld följer en fast ordning för aktiva rutor. Tidigare kunde iterationen över en HashMap tilldela samma slumptal till olika rutor trots identisk start. Ett upprepat prov misslyckades en gång på 64. Efter rättningen klarade både ursprungsprovet och det nya ordningsprovet vardera 64 oberoende körningar.
* Kartan, gruppstorleken i valda instanser och världens samtidiga befolkning har olika tekniska gränser. Inget nytt befolkningstak införs. Storskalig drift måste fortfarande provas.
* Rörelseoskärpa är valfri och avstängd från början. Flödet för filmsekvenser och försök med reflektioner, bloom och volymetriskt ljus står i SENARE.md för etapp 4.
* Skålarna vid bäcken och stationerna utgår från L-02, år 143. Utan nya råd ska en invånare kunna se att vinden snart vänder. Riktning och utseende behöver ett läsbarhetsprov.
* En annons tillhör en säljare. Tidigare kunde samma klient visa ägarens knapp efter ett namnbyte tills en ny lista kom. Servern tolkar samma kommando från en annan spelare som köp. Klienten hämtar nu en ny lista vid öppning, rensar ägarskap, frågor och chatt vid utloggning och visar pris och saldo oberoende av i vilken ordning svaren kommer. Kontrollera med två namn, en omstart och en faktisk försäljning.

## Grafikmotor och drift för etapp 2 · 28 december 2026

Vi fortsätter i Godot 4.8 och Rust. I Unreal skulle vi kunna pröva Lumen för indirekt ljus och använda fler färdiga miljöverktyg. Däremot skulle vi behöva ersätta klientens koppling till Godot, bygga om inmatning, menyer, kamera och material samt återskapa exporterna och spelproven. Simuleringen och servern kan återanvändas.

Den Mac vi spelar på har A18 Pro och 8 GB minne. [Epic anger](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine) minst 16 GB och rekommenderar 32 GB för utveckling på Mac. Det avgör inte hur ett färdigbyggt spel skulle gå. En jämförelse skulle kräva att samma by, vind, skuggor och spelkamera kördes i båda motorerna på måldatorn. Vi har bara mätt Godot.

En separat server kan köra världens regler, lastprov och byggen. När spelaren kör en lokal klient måste den fortfarande rita gräs, trädkronor, moln och skuggor. Vi mäter därför både lokala bildintervall och serverns förmåga att hålla sin takt. Behåll möjligheten att spela på egen dator. Hyr först när ett avgränsat prov behöver det och kostnaden är godkänd.
