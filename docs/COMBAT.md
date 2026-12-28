# Combat · Strid i Veyr

**Designmål för nästa bygge.** Värden för kostnader, tider och räckvidd nedan är första speltestets inställningar där inget annat anges. Koden beskriver vad som fungerar i dag. En effekt räknas som färdig när en spelare kan se den komma, ingripa under förloppet och förklara följden efteråt.

> Ställ en stålklädd vän i regnet. Ge en annan spelare ett rep och en båge. Låt en tredje höra den första åskknallen. Om det självklara svaret alltid är att skjuta mer på fienden har vi gjort för lite av stormen.

## C-01 · Sikta, ta ett andetag, lämna ett spår

Spelaren riktar kroppen, vapnet och utandningen. Ett kort tryck utför grundhandlingen. Den som håller inne ser kastbanan, den första träffytan eller var ett föremål kan landa. Ett avbrott före släpp kostar tid men förbrukar inget föremål. Handkontrollens sikthjälp ska kunna stängas av. Den får bromsa över en synlig silhuett, aldrig välja ett osynligt mål eller följa genom terräng. Tab byter lunga. Varken karta, ryggsäck eller byte av redskap pausar den gemensamma tiden.

| Resurs | Vad spelaren förstår | Hur den förändrar beslutet |
|---|---|---|
| Hearts | Ett helt hjärta är 20 hälsa. Tunna konturer visar tillfälligt förlorad kapacitet i The Underfold. | Mat kräver skydd, ånga kräver position, vila kräver ljus. |
| Stamina | Börjar på 100. Förbrukas av förflyttning, skytte, parering och grepp. | En skytt måste reservera ork för landningen. En ryttare som släpper greppet kan hinna fälla ut vingen. |
| Breath | Gemensam reserv på 100 före utrustning. Första provvärdet är 10 per sekund efter 1 sekund utan utgift, hälften under aktiv strid. | Med 40 kvar ryms antingen en tung kontrollhandling eller två vanliga utandningar. |
| Lungs | En till tre separata behållare. En fylld lunga rymmer tre doser av ett element. En tom lunga ger luft. | Spelaren väljer vad den tar med från sjön upp till åsen. Det går alltid att blåsa ut luft om man tömmer en lunga. |

**Inandning.** Visa i hårkorset vilken källa som antas, även med symbol. En riktad källa med fri sikt inom räckvidden går före det spelaren står i. Därefter väljs en brinnande kropp inom räckhåll, sedan närmaste markkälla. Lika avstånd avgörs av stabilt objekt-id. Förhandsvisning och server använder samma funktion. Inandning ur ett litet fält konsumerar dess återstående mängd. Havet kan inte tömmas, men den enda lågan i en sal kan slockna. Ett avslag på servern fyller ingen lunga.

**Utandning.** En vanlig utandning kostar 20 Breath och en dos om det finns en. Varje lyckad handling lämnar ett fysiskt resultat som kan användas av nästa aktör. För vind anges riktning med tyg och partiklar. Eld knastrar, vatten mörkar stenen, frost ger en sågtandad kant och laddning reser päls. Spelaren ska känna igen förändringen även med avstängda ljudeffekter och i gråskala.

**Två platser för utrustning.** Kropp och hand ger egna effekter. Kombinationen av redskap och skolning ger en specialteknik enligt [PROGRESSION](PROGRESSION.md). Alla får plocka upp en båge, bära en sköld, kyla vatten och kasta en redan tillredd dos. Inga dörrar läser rollnamn. Folktillhörighet begränsar inga handgrepp.

## C-02 · Ward

En Ward väljer vilken väg anfallet får ta. Spelaren kan hålla undan en angripare medan andra arbetar, men metall samlar laddning och en förankrad sköld kan bli ett hinder när golvet försvinner.

- **Bellstroke.** Slå hammaren mot skölden för 18 Stamina. Fiender inom 9 meter som uppfattar ljudet får en ny hotkälla i slagpunkten i fyra sekunder. Den som redan inlett en tung rörelse fullföljer den. Döva fiender reagerar i stället på en stöt i underlaget. I PvP hör motståndaren signalen och kan gå runt. Kameran och målet förblir spelarens egna.
- **Set the Line.** Sätt skölden i jord eller en spricka. Spelaren kan vrida den inom en sektor på 70 grader och fånga en ramning med stöd bakifrån. Sand ger efter. Isen kan spricka. Håller spelaren emot tills remmen sträcks, blinkar en nit och ett slag i rätt ögonblick återger 12 Stamina. Efter ett lyckat block återhämtar en skolad Ward dessutom Stamina 25 % fortare i två sekunder. Nästa block förnyar tiden. Att passivt stå bakom skölden ger ingen sådan återbäring.
- **Turn the Blow.** En grundparering öppnar ett riktningsfönster på 0,25 sekunder. Tränad Ward får 0,35 sekunder med sin hammare. Vinkeln på skölden avgör var en stråle hamnar. Ett för tidigt block absorberar stöten till en kostnad i ork. Ett för sent slag släpper igenom den. En annan spelare kan fånga en missriktad reflex.
- **Vapenval.** Tvåhandsgrepp ökar slagets tyngd och bryter sprött material. Sköldarmen måste då lämna skyddet. Spjutet kan spjärna mot en kant. Att resa en fysisk barriär gör att även en allierad pil kan ta i sköldens baksida.

**Prov.** Spela samma anfall två gånger. Ena gången ska fiendens rusning sluta i en öppen ugn. Andra gången flyttas skölden sent och ugnens heta järn rinner i stället över reträttvägen. Ändra bara vinkel och tajmning.

## C-03 · Weaver

En Weaver arbetar med det som finns i rummet. Staven visar belastning genom hur ringen i toppen dras ut åt sidan. Den som leder tre andra över is har samtidigt gett förföljaren en bro.

- **Thread.** Fäst ena änden av en luftström i en öppen ventil och dra den andra till ett segel, en låga eller ett moln inom 12 meter. Det kostar 10 Breath att fånga draget och 6 per sekund att hålla det. En dörr som stängs tvärs över flödet bryter förbindelsen. En medspelare kan ta över genom att fånga samma drag innan det släpps.
- **Overdraw.** Håll staven tills ringen sluts, högst två sekunder. En extra dos och 15 Breath ger bredare verkan eller större lyftmassa. En överhettad stav tappar möjligheten att överladda tills den kyls. Skölj den i en bäck, gör ånga över en törstig grupp eller invänta avsvalning. Tränad Weaver klarar två överladdningar före avsvalning. Vid tredje försöket hörs metallens varning och vanlig utandning finns kvar.
- **Ändrad bana.** Ett kastat återvändande verktyg kan föra med sig ett element på utvägen och återvända genom en annan källa. Kollisioner kontrolleras även på hemvägen. En stängd port lämnar verktyget på andra sidan tills spelaren hämtar det eller lämnar mötet.

**Prov.** Vänd en fiendes projektil med lagrad impuls och flytta en ledare under ett pågående åskanfall. Två försök med olika massor ska ge olika banor utan att möteskoden känner till föremålens namn.

## C-04 · Windshot

Båge och spjut delar samma handplats. Bågen har synligt uppdrag, pilbana och vindavdrift. Spjutet kan användas på nära håll eller kastas genom ett spänne för att fästa en lina. Djup, vinkel och ansats avgör om fästet håller.

| Val | Fördel | Kostnad och motdrag |
|---|---|---|
| Long Draw | Ett stadigt skott når ett litet fäste långt bort. | Fullt uppdrag tar 1,2 s och kostar 8 Stamina. Flytta skyddet när strängen sjunger. |
| Split Nock | Tre kortare skott kan skära tre linor i samma svep. | Tre pilar, 12 Stamina och bred spridning. Samma kropp får bara en full träff, övriga träffar gör ingen ytterligare kroppsskada. |
| Still Arc | Under 2,4 s i fritt fall eller glidning blir uppdraget 40 % snabbare och pilar skjutna i fönstret får ingen tyngdavdrift de första 20 metrarna, 25 med stöd av styrfjäder i Skeld enligt S-01. Sidvind gäller. | 20 Breath vid start och dubbel skottkostnad i luften, även för Split Nock. Återställs på fast mark efter två sekunder. Knuff eller tappad sikt kan slösa hela fönstret. |
| Elemental Fletching | En dos överförs till pilens första träffyta. En blixtpil i vattnet kan nå ett skyddat mål. | 10 Breath utöver skottkostnaden. En blöt skytt i kedjan träffas själv. |
| Kiln Needle | En dyr pil spräcker en exponerad keramikfog hos en konstruktion. | En förbrukad spets per försök. Mot kött och spelare gäller vanlig pilskada. Ingen direkt avrättning. |

Svaga punkter är träffytor på en rörlig kropp. En tappad låssprint får en vinge att fällas, en träff i ett blottat öga tvingar huvudet åt sidan. Samma svaga punkt går att nå genom klättring och närstrid om gruppen lyckas hålla huvudet stilla. Ett skott genom kroppen får aldrig träffa ögat på andra sidan.

**Prov.** Två klienter delar tidslinje under Still Arc. Skytten får två skott för 32 Stamina med Long Draw. Åskådaren fortsätter sitt hopp i vanlig takt. En missad pil kan träffa repet bakom målet och förändra läget.

## C-05 · Steamer

En Steamer läser vinden och förbereder nästa förflyttning. Spelaren kastar innehåll ur en skopa, värmer det och styr molnet. Ett moln under en fiende läker även fienden.

| Beredning | Användning | Avvägning |
|---|---|---|
| Clear Broth | En dos bildar en pöl. Eld ger en läkande plym i fyra sekunder, 5 hälsa per sekund vid kontakt. | Den som springer rakt igenom får bara den tid kroppen faktiskt var i plymen. |
| Saltwake | Kasta i motvind så att laget hinner ikapp. Ger 6 Stamina per sekund i högst tre sekunder. | Återger inget grepp efter ett fall. En annan spelare kan blåsa bort molnet. |
| Hearthmilk | Varm dimma tinar och minskar fortsatt köld. | Kan samtidigt tina den plattform gruppen står på. |
| Cold Brew | Kyler överhettad utrustning och dämpar brand på kroppar. | Blöta metallbärare behöver en säker väg undan blixten. |
| Borrowed Heart | Ett förberett kok ger ett extra tillfälligt hjärta under 20 sekunder åt den som stannar i plymen två sekunder. | Förnyar samma hjärta. Flera skopor staplar inga extra hjärtan. |

Varje kast använder en förberedd portion och 15 Breath. Alla kan kasta en flaska. Med skopa och träning kan man dela en portion i två mindre kast med halva varaktigheten vardera. Naturlig ånga från eld och vatten finns även när packningen är tom. Samma slags moln ger högst den starkaste samtidiga effekten per kropp. Hjälp riktad till en särskild spelare följer [SOCIAL](SOCIAL.md). Fysisk ånga påverkar alla i molnet.

**Prov.** Rikta ett för kort kast mot vinden så att det räddar en retirerande Ward. Vänd vinden i nästa försök och låt samma kast rädda förföljaren. Redovisa var och hur länge kropparna stod i molnet.

## C-06 · Fyra sätt att ändra ett rum

Varje teknik börjar i andningen. Grundutförandet är tillgängligt oavsett skolning. Begränsningarna gäller även när ett föremål passerar en cellgräns eller byter förare.

| Teknik | I terräng och mot varelser | Mot en spelare och dennes svar |
|---|---|---|
| Held Breath | Bind en lös kropp i högst 4 s för 35 Breath. Upp till fem slag lagrar rörelse längs slagvektorerna. En vanlig mindre fiende kan fångas i tre sekunder och bryta sig fri vid första träff. Stora bossar kan endast bromsas i ett aviserat moment. En sten kan skickas upp, en fallande motvikt hejdas, en bossprojektil vändas. Sprickor visar accelerationen. | Spelare kan inte lagras som projektiler. Ett träffsäkert avbrott får ta högst 0,5 s. Bana och släpptid visas. Slå från sidan för att ändra riktningen eller sök skydd. |
| Iron Current | En blixtdos och 25 Breath drar i ledande material, sedan 8 per sekund. Flytta en tunna eller åskledare, vrid en metallgrind eller dra loss ett löst vapen ur ett svagt grepp hos en varelse. | Föremål någon bär stannar hos ägaren. Ett blottat metallvapen kan ge högst 15 % inbromsning i 1 s eller en kort sidoförskjutning på högst 0,7 m. Släpp blocket, hölstra eller bryt siktlinjen. |
| Rime Lift | En kölddos och 25 Breath formar en upp till 2,5 m hög pelare på vatten. Regn eller en utspilld skopa ger en lägre skiva. Lyft en flotte, fånga en stråle eller skapa avstamp. | Vattnet bubblar 0,8 s före höjningen. Eld, tungt slag, ramning och tryckvåg kan fälla pelaren. Den får inte stänga en kropp inne i en fast yta. |
| Burst Pod | Fyll ett löst kärl med 30 Breath och släpp trycket på avstånd. Kan bryta märkbara sprickor, fälla träd, slunga lösa delar eller flytta ånga. Weaver kan blanda i en dos och förbereder nästa kärl på tre fjärdedelar av normal tid. | Ett växande sken, tre klick och ett synligt darr ger minst 1,2 s varning efter aktivering. Låg direkt skada, tydlig knuff. Den kan rullas undan, skärmas av eller tömmas med en träff mot ventilen. |

Första provgränserna är en bunden kropp, två ispelare och ett tryckkärl per spelare. Ge den äldsta pelaren ett synligt töfönster innan ersättning. Spelaren får inte återkalla andras broar tyst. Slagimpulsen summeras i tre dimensioner, motsatta slag tar ut varandra och hastigheten minskar med massan. Jämför samma fem slag mot trä, sten och ett fast berg. Det sista ska bara ge återstöt.

## C-07 · Världen som medspelare

Spelmotorn har redan materialreaktioner i [kemi.rs](../karna/src/kemi.rs). Behåll dem som gemensam grund i terräng, instanser, samhällen och strid. En handling som alltid kräver en bestämd figur på en förmarkerad plats behöver en ny väg genom materialreglerna.

| Utgångsläge | Spelarens ingrepp | Observerbar konsekvens | Risk |
|---|---|---|---|
| Torrt gräs under en klippa | Eld, sedan vind från sidan | En vandrande uppvind bär en glidare förbi en vakt. | Samma brand når repbron. |
| Blöt vanlig fiende | Köld, därefter ett tungt slag | Frysning upp till 4,5 s, ett enda brott med 2,5 gånger grundskadan och stöt bort från träffen. | Ett för tidigt slag ödslar uppställningen. |
| Jätte i vatten | Kyl den bärande leden och fäst en lina. | Den saktar in och flyttar vikten. Gruppen får tid att klättra. | Kroppen fryser aldrig fast i ett helt angrepp. |
| Metallflotte i regn | Flytta en ledare, skjut blixt mot aktern. | Kedjan går mellan ledande eller våta mål inom 9 m per hopp. Ett mål träffas högst en gång per urladdning. | Den kan gå tillbaka till skytten. |
| Rykande slagg | Vatten eller köld, sedan slag eller ramm | Slaggen blir spröd. Ett hål öppnas. | Vatten över eld kan skapa ånga som skymmer nästa signal. |
| Översvämmad passage | Frys till bro eller pumpa undan vattnet med ett spänt segel och drag. | Båda vägarna för gruppen framåt. | Den torra vägen tar längre tid men lämnar en reträttväg. |

**Viktig skillnad mot dagens kod.** I `slag` ger den generella grenen för en frusen kropp redan 2,5 gånger skadan även utan kontroll av slagets tyngd. Kravet här är att en lätt träff får spräcka ytan utan att stjäla den tunga träffens möjlighet. Bevara ordinarie prov och redovisa varje konflikt innan regler justeras. Efter ett brott ska en enda frysning vara förbrukad, även vid två samtidiga slag.

## C-08 · Höjd, grepp och ork

Utan strid kostar en lodrät klättring 8 Stamina per sekund. Blankt regnvatten på oskyddad sten markerar sämre grepp. Spelaren kan vila på en hylla, välja en torrare väg, kyla droppet eller be någon hålla ett rep. I strid gäller 55 % av grundkostnaden och korta omtag ger inget slumpmässigt tapp. Ett riktat skott eller en tryckvåg som träffar bryter greppet. Efter fallet finns ett kort tillfälle att fånga en utskjutande kant eller öppna vingen.

En utmattad glidare sjunker brantare. En otränad simmare kan ta en kort sträcka med 4 Stamina per sekund. En våt klättrare som kommer upp vid en kopparspira bär samma våta tillstånd genom bytet av rörelsesätt. För sköldåkning, draglinor och ridning gäller [MOUNTS](MOUNTS.md). Ingen flygmotor eller autonom vapenplattform hör till grundreglerna. Passagerare får själva sikta, ladda och ta emot rekyl.

## C-09 · Motspel och acceptans

| Gräns | Prov som ska underkänna en förenkling |
|---|---|
| Mat tar 3 s. Första tuggan vid 1 s förbrukar maten. Avslutad måltid ger 30 s mättnad. | Avbryt vid 0,9 respektive 1,1 s. Ingen läkning. Endast det andra försöket kostar mat. Öppna menyn under ett pågående hugg och kontrollera att tiden fortsätter gå. |
| Frysning och direkt avbrott på spelare är högst 0,5 s följt av minst 2 s skydd mot ny låsning. Direkt avbrott på en koloss har samma gräns. I övrigt kan den bromsas i ett avbrytbart moment. | Tre angripare turas om med köld, blixt och bunden impuls. Offret ska hinna röra sig och svara. Förvarnad, mekanisk bossåterhämtning efter en bruten sköld mäts separat. |
| En vältajmad undanmanöver ger ett motslag. | Skicka två snabba slag efter rullning. Endast ett får förstärkning och motståndaren kan fortfarande parera det. |
| Skaderätt gäller hela orsakskedjan. | Rulla en laddad tunna från stridszon till fredat område. Testa också kedjeblixt, ramning, fall, sköldsurf och sönderslagen plattform. Ingen spelare ska kunna flytta en skyddad person till dödlig terräng. |
| Ingen klasskontroll får avgöra utfall. | Byt utrustning mellan två försök, behåll folktillhörighet och position. Skydd, räckvidd, ljud, grepp och resurspris får ändras. Möjliga grundinteraktioner består. |
| Avstånd och tid avgörs på servern. | Upprepa ett samordnat slag med 100 ms fördröjning och 2 % paketförlust, också över cellgräns. Ingen dubblerad dos, träff eller belöning. Visa förklarligt resultat för båda klienterna. |

Vid prov med människor föregår en tyst omgång genomgången av regler. Fråga varje deltagare vem som förändrade läget, vad som såg farligt ut och vilken annan lösning de skulle pröva. Om bara den som läst designen kan förklara varför gruppen överlevde behövs bättre återkoppling i världen.
