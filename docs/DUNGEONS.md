# Dungeons & Raids · Vägar genom Veyr

**Etapp 1, innehållsdesign.** D-02 till D-05 och D-07 till D-11 är förslag på fördjupningar av de nio första mallarna i [instans.rs](../karna/src/instans.rs). De nya namnen och förloppen ska inte läsas som en lista över färdigbyggda banor. D-06 och D-12 utökar repertoaren. Kodens gamla numeriska mallar 0–8 behålls för sparade världar. Lägg till nya id:n efter dem med versionsstyrd migrering.

**Mall och varelse är olika identiteter.** I ursprungskoden väljer tecknet `W` boss efter mallens ordningsnummer. Vid övergång till de nya mötena ska mall 4, 5, 6, 7 och 8 fortfarande vara knutna till Kharoven, Merrowen, Skeld, Tavara respektive slutet. Sluta härleda varelser ur ordningsnumret. Mall 5 behöver Admiral Venn som egen beständig post, mall 6 tre kroppar med ett delat förlopp och mall 7 en explicit koppling till åskvarelsen. Spara version på pågående försök så att en tidigare besegrad boss inte delar ut samma kista på nytt.

**21 möten överskrider dagens sparformat.** [JagMer](../karna/src/proto.rs#L78) använder 16 bitar för avklarade mallar. [Servern](../server/src/hjarta.rs#L355-L374) sätter en bit per mall och använder ordningen för att känna igen raid, region och belöning. [Klienten](../spel/skript/menyer.gd#L347) fyller fem platser före mall 4 och åtta därefter. Nästa mindre bana efter mall 8 skulle alltså få fel gruppstorlek och klassificering redan innan alla bitar tagit slut.

Inför stabilt mötes-ID, version, gruppstorlek, typ, belöningskälla och valfri koppling till pelare eller final. Bevara ett separat register över genomförda möten per spelare och över utdelade cykelbelöningar. Gör övergången på en kopia. Läs gamla bitar 0–8 exakt en gång. Översätt aldrig ett genomförande till en ny belöning. Prova gammal mall 8, ny femmannabana 9, övergången 15→16 och den sista raiden i alla menyer, efter återanslutning och i en värld utan nät. En repris får aldrig väcka fel pelare.

## D-01 · Spelare, plats och ansvar

En dungeon planeras för fem personer och 20–40 minuter. En raid för 8–16 personer och 45–90 minuter med omgruppering mellan avsnitt. Tiderna är hypoteser för speltest. En spelare som kommer ensam ska kunna ta med följeslagare. De använder samma redskap, går samma väg och förlorar greppet på samma sten som gruppen. Spelaren pekar ut en plats och ger en enkel order som *Hold*, *Follow*, *Catch* eller *Release*. Om en sten är för tung ska följeslagaren kunna visa varför utan att teletransporteras.

**Före ingången** finns alltid ett litet exempel på den kommande fysiken. En säck fångar vinden, en brygga tippar med vikten eller ett djur försvinner in i en vägg. Ett prov ute i världen måste ge överförbar kunskap. När gruppen misslyckas ska nästa försök kunna börja vid det senast säkrade lägret. Inga förbrukningsvaror som är absolut nödvändiga får ta slut permanent. Öppna genvägar och stabila broar består inom försöket. En frivillig omstart återställer lokala objekt och kan aldrig återställa utdelat byte.

**Två lösningar är ett minimiprov.** Läs rörelse, temperatur, belastning, ljud och synfält. Låt även en oväntad tredje metod fungera. Ett fält som frågar efter rätt roll, exakt spelarantalsnärvaro eller ett förskrivet recept som ersättning för de fysikaliska villkoren fäller mötet. När två samtidiga arbeten behövs ska två skilda handlingar kunna ses i händelseförloppet.

**Gruppstorlek förändrar arbetet.** Vid 8–10 spelare provas två arbetslag, vid 11–13 tre, vid 14–16 fyra. Öppna fler förbindelser, fördela last och skapa överlappande uppgifter. Bossens hälsa får justeras försiktigt efter mätning. Kravet på samarbete ska fortfarande synas när all skada mot bossen sätts till ett konstant värde. Ny deltagare tar över en uppgift vid nästa säkra punkt. Efter frånkoppling kan en följeslagare hålla kvar det aktuella greppet men inte lösa nästa val på egen hand.

## D-02 · The Bellfoundry

**Kharoven, nära Old Kettle · mall 0.** Byn får inga nya larmklockor. I kanjonen står en rad gjutformar öppna mot havet. En vindburen ton följs av en vass stråle som hoppar mellan polerade ytor. Framför ingången visar en halvt bortbränd fana var den första strålen går.

1. **The Pouring Walk.** Prova skydd bakom en stenvagn. Ljuset rör sig uppför spegelns kant i 1,5 s innan den avfyras. En spelare vinklar den första strålen mot en andra sköld som studsar den vidare till ett rep. En annan grupp kan rulla vagnen längs spåret med två personer som bromsar i utförslutet och en som kyler hjulaxeln.
2. **The Root Kiln.** Slingor har vuxit genom klockornas hål. Bränn rötterna i medvind medan en kamrat kyler bärlinan eller bryt loss den spröda lerformen och sänk ned hela klockan för hand. Eldens väg bestämmer om ett gömt förråd ovanför ugnen kan nås på uppvind.
3. **Marn, Keeper of the Pour.** Marn gjuter om sin rustning under ett hängande kar. Två rappa slag och ett utdraget tredje markerar när metallen hälls ut. Dra undan karet med en motvikt eller förmå Marn att själv slå hål på den kylda rännan. En spelare som hinner öppna sidoutloppet räddar en isolerad kamrat men fyller samtidigt flyktvägen med ånga.

**Efteråt.** En hel kläpp kan återlämnas till Old Kettle. En sprucken kläpp ger i stället ett gjutmönster. Valet påverkar byns ljud genom återstoden av cykeln. Vid misslyckad reflex landar repet inom klättringsavstånd och den andra vägen består. Prova förloppet även med en grupp utan Ward och en grupp som vill rädda både bärlina och förråd.

## D-03 · The House That Walks

**Merrowen · mall 1.** Vid stranden ligger fem dörrmattor vid en enda dörr. Nästa gång huset sätter ner foten står dörren på en annan matta. Byggnadens väggar växlar med andningen och kan påverkas lokalt genom att belasta gångjärnen.

- I **The Bent Hall** syns nästa väggläge i skrapmärken på golvet. En person på utsidan ser hela förloppet i sjöns spegling. De andra kan väga ner en platta med last eller frysa en rörlig lucka. Märk en dörr med sot och se den flyttas tillsammans med väggen.
- I **The Linen Press** tar händer av vått tyg tag i fötter, packning och rep. Släpp väskan, torka greppet med värme eller låt en vän dra loss hela tvättlinan. Att hugga varje hand skapar fler lösa tygstycken i avloppet och höjer vattennivån.
- Vid **The Fifth Landing** måste gruppen få två trappor att mötas medan huset går. Fördela last mellan två våningsplan eller gör golvet till en flotte och rid med upp. Utsiktsplatsen flyttar sig sist. En försenad spanare har en gardinlina att svinga sig över med.

**Felväg och utdelning.** En felvänd trappa leder till ett kryputrymme där den som hamnat ensam kan veva tillbaka sin grupp. En modell med husets sanna gångriktning hör hemma i Brindlewick. Prova att vrida samma trappa under två vindfaser och verifiera att föremål, figurer och skuggor följer väggen utan att klämmas inuti den.

## D-04 · The Blind Menagerie

**Tavara · mall 2.** En samling ovanliga djur ska föras bort före gryningen. Den främsta vakten bär ögonbindel. De tio reservvakterna kan se alldeles utmärkt. Porten till lastkajen öppnas när motvikten i burhissen frigörs.

1. Läs patrullernas riktning i fåglarnas huvuden. Kasta frukt i ett bleckfat, flytta en ljuddämpande varelse eller häng under en tom travers. En figur med tung packning får träbjälkarna att knarra. Djur som får mat kan därefter följa efter och röja gruppen.
2. En höjd hand och en inandning på 1,8 s föregår larmet. Släpp ett draperi, bryt sikt eller täck klockan. Vid fullt larm går tio vakter från sina förläggningar mot ljudet. Deras tomma posteringar lämnar en ny takväg. Tappa bort dem bakom två dörrar och öppna burarna innan de hittar tillbaka.
3. **Velket the Listener** pejlar det senaste ljudet och skjuter nät där. Led nätet över motvikten, eller låt en lagkamrat rida ut med burdjuret medan två andra håller hissens bromsar. Att slå ner Velket räddar inte på egen hand ett enda djur.

**Prov.** Spela tyst, spela med larm och försök sedan lösa allt med råstyrka. Det tredje försöket ska fortfarande kräva en fungerande transportväg. Ett skrämt djur väljer nästa lugna gömställe och kan lockas tillbaka. Djurens spår leder vidare till en rastplats i Tavara.

## D-05 · The Last Lantern

**Skeld · mall 3.** Trädens kronor skymmer himlen. En person ser kartan när lyktan hålls nära barken, men samma ljus drar insekter till gruppen. Bäraren måste ibland lämna ifrån sig lågan.

**Till häst.** Den breda infarten rymmer både Brindlehorn och en Bellowram med två ryttare. Hornens bredd avgör om den gamla stigen håller. Ena ryttaren håller lyktan medan den andra styr under grenarna. En mindre häst kan hoppa över en rot där den stora måste vända. Den som går till fots når en lina vid trädklykan och kan höja den nedhängande lasten. Välj mellan att leda djuren hela vägen ut eller binda dem vid en säker grind och hämta dem före avfärd. Prova att gruppen delar på sig precis när grindens ägare tappar kontakten.

- **The Wick Road.** Flytta ljuset framåt genom att skjuta frön mellan träden. Alternativt leder en person en kort sträcka i taget med lyktan medan nästa skär loss hängande kåda. Kådklumparna brinner flytande på vattnet.
- **The Black Ford.** En korsvind böjer lågorna före varje släckning. En person skärmar med sköld, en annan skapar lä med is. Gruppen kan också öppna en lucka och låta strömmen föra brinnande kåda före dem. En slocknad lykta lämnar en varm veke som går att återtända vid svamparnas gröna ljus.
- **Old Moth-Eater.** En tung kropp följer det starkaste ljuset. Led den bort från boet eller frys vadstället, bryt isen med ett tungt slag och dra undan den fångade bäraren. Kasta en läkande dos på den plats där räddaren ska landa. Ångan kan också läka förföljaren.

**Tillbaka ut.** En stig ur boet leder till en bevakad utkik där den aktuella diplomatin syns i fanor och vägval innan gruppen kliver ut. Prova scenen med en allians som faller under utflykten enligt [SOCIAL](SOCIAL.md). Ingen PvP-skada inne i instansen. Bär ut en veke som fortfarande glöder och pröva den vid den släckta vägfyren innan ni väljer väg. En andra väg genom skogen förblir tillgänglig. I provet utan ljud ska fallande nät och slocknande ljus fortfarande gå att förutse.

## D-06 · Tio ytterligare utflykter för fem

Dessa är spelbara frågeställningar för kommande banor. Var och en behöver en blockmodell, ett misslyckat försök och två bevittnade lösningar innan den får status som färdigt innehåll. Fynden lägger till vägar, berättelser eller hantverk.

| Plats och förvarning | Första vägen | Annan väg, återhämtning och fynd |
|---|---|---|
| The Drowned Abbey · Merrowen. Luftbubblor kommer ur orgeln innan tidvattnet stiger. | Dyk i skift och håll en luftficka vid liv genom bälgen. | Täta läckan med is och stig med vattnet upp i koret. Repet till klockan når ytan och en korbok avslöjar nästa säkra ebb. |
| The Crooked Mile · The Common. Vägvisarnas skuggor vrider sig. | Två spanare siktar mellan fasta torn medan tre andra leder last genom dimman. | Följ en gammal dräneringsränna baklänges. Vattnet spolar vilsegångna till kvarnen med en vält tullskylt. |
| The Orchard of Teeth · Kharoven. Stenfrukter skallrar före bettet. | Led ett grävande djur mellan rötterna medan någon samlar mogen frukt. | Värm saven och tyng ned grenarna med regn. Hopslagna käkar öppnas vid nästa vindpust. Hitta kärnan till en ny odling. |
| The Salt King's Larder · Merrowen. Saltvalven droppar vitt. | Lös upp ett lås och fånga den fallande hyllan. | Flytta tyngden med vinschen och gå torrskodda genom lastluckan. En sprucken saltlakebassäng lämnar en simväg till ett konserveringsrecept. |
| The Hanging Village · The High Drift. Husen lutar när linorna sträcks. | Fördela lasten på tre gångbroar och bär ut en familj. | Bind samman taken och glid med vinden. En brusten bro blir räddningsstege. Invånarna visar gruppen läsidan. |
| The Burrows of Morrowick · The Common. Damm stiger ur fel hål. | Spåra tunnelgrävaren genom markvibrationer och öppna en andra luftväg. | Lägg ut en doftstig och styr den runt lägret. Ett ras leder till en sidogång och djurets gamla bo. |
| The Thirteenth Well · The Underfold. Dropparna faller uppåt. | Sänk en tung korg mot luftströmmen med växelvis broms. | Stäng två sidoventiler och använd den omvända luftströmmen som hiss. Ett nät fångar den tappade korgen. Väggen bär en äldre vattenlinje. |
| The Gilded Asylum · Tavara. Kopparlisterna vibrerar före varje låsning. | Flytta en jordledare medan andra håller gallren isär. | Placera en ledande vagn i korridoren och led stöten förbi alla rum. Ett utlöst lås släpper ut en vaktmästare som känner servicegången. |
| A Mouthful of Earth · The Underfold. Golvet pulserar under fötterna. | Rid över en sovande jättes rygg och ta bort stenen som skaver i en led. | Vagga marken i motsatt takt med tunga fall. En väckt jätte skakar av gruppen i ett äldre brott där samma led kan nås underifrån. |
| The Cathedral Beneath the Lake · Merrowen. Rutorna mörknar före varje tryckvåg. | Rikta solljus genom tre rörliga fönster så att vaxet i porten smälter. | Vänd cirkulationen i värmerören. En brusten ruta öppnar en väg till ytan. Fönsterbilden återger ett borttaget namn ur The Still Accord. |

## D-07 · The Crucible of Kharoven

**Mall 4. Orrek, the Ever-Burning.** Gruppen möts vid bergets fot. I smältverket har man i generationer kylt metallen med samma vatten som rinner vidare till Old Kettle. Det som släpps ut under striden avgör vilken väg arbetarna kan använda resten av världscykeln.

**Förspel.** En öppen miniatyrränna visar vad en full vattenport gör med en sprucken form. Arbetare på läktaren kan räddas via en torr transportbana eller med hjälp av uppvind innan Orrek vaknar. Räddade arbetare kan senare ropa vilken ränna som nästa gång får övertryck. Den visuella signalen ska alltid finnas kvar.

| Fas | Tecken och gemensam uppgift | Följd vid misstag |
|---|---|---|
| 1 · The Draw | Orrek andas in. Kedjorna dras mot mitten i tre sekunder. Ett lag säkrar spelarnas linor medan ett annat öppnar de övre luckorna. Alternativt fyller gruppen en motvikt med kylvatten och backar med den. | Ett lag hamnar på den lägre arbetsbryggan. Därifrån går en ny väg upp längs baksidan av rännan. |
| 2 · The Pour | En ljus rand vandrar längs axeln. Styr het slagg till en form och kyl den när ytan slutar rinna. En förberedd ramning eller tung träff bryter den spröda ytan så att ett av Orreks ok faller. | För tidig kylning tätar rännan. Öppna med värme eller led en laddad motvikt genom hindret. |
| 3 · The Bell | Oket hänger i klockans väg. Fånga slaget i två vinklade sköldar, eller bygg en uppvind så en klättrare kan lossa låssprinten. En tredje person håller utblåset borta från räddningslinan. | Spricker klockan försvinner tonens hjälp. Lodens skuggor visar fortfarande när sprinten kan dras. |
| 4 · Open Air | När sista oket faller rör sig hela golvet. Håll en luftkanal öppen medan sista laget för ut arbetarna och återför draget genom pelaren. | En ofri luftkanal ger ett nytt inandningsförsök. Förlorade arbetsbryggor återkommer först vid lokal omstart. |

**Skalning och granskning.** Med 8 spelare använder två lag två av fyra rännor. Vid 16 bär alla fyra rännor var sin last och två lag kan växla vatten mellan sig. Det måste vara möjligt att vinna med båda ytterlägena och med en sköld färre än i den första strategin. Prova även att höja all vapenskada kraftigt. Utan luftflöde ska pelaren fortfarande vara kvävd. En obruten klocka ger en särskild klang i gruppens verkstad. En krossad ger en patinerad gjutform. Båda valen kan återbesökas.

## D-08 · The Sea That Swallowed Heaven

**Merrowen · mall 5.** Under ett skeppsvarv sitter ett stycke av en ö från The High Drift fast i en kedja. Dess lyftkraft tömmer sjön vid varje utandning. En skugga av en köl på taket avslöjar hur högt vattnet kommer att stå.

1. Dykare lossar ankare medan däcksgruppen håller en luftledning fri. Lägg gärna ballast i vraket så att dykarna når en djupare ingång före vattenvändningen.
2. När träet börjar knaka stiger ön. En grupp följer flagglinan upp, en annan rider med på en provisorisk isflotte. Flytta stenen från en lastbom eller bränn den torra trossen när alla är klara.
3. **Admiral Venn** drar sin sista kedja genom två master. Tvinga honom att kapa den med sin egen ramm eller led en elektrisk stöt genom spelet vid mastfoten. Ett blött lag på fel sida kan räddas genom att bryta kontakten med träflottar.

Ett missat dyk för upp spelaren i ett kantrat skrov med reservluft. Vid större lag tillkommer fler öppna skrov och lika många läckor som behöver fördelas. Den frigjorda ön kastar en ny skugga på färjeleden. Visa att både en torr och en våt strategi kan återställa pelaren.

## D-09 · The Court of Hollow Kings

**Skeld · mall 6.** Här finns ingen gemensam kropp att tömma på hälsa. Tre tomma rustningar återger den kraftigaste rörelsen de just såg. En tung hammare i ena salen kan bli en katastrof i nästa.

1. Snö faller ur taket i formen av nästa speglade rörelse. Låt ett lag visa ett långsamt, riktat slag som ett annat lag duckar under för att få en frusen dörr bruten.
2. Två salar behöver samordna klättring och last. En speglad sköld kan bli plattform eller en ispelare kan avleda stöten till ett lås. Varm andedräkt immar igen en spegel och stoppar nästa kopiering.
3. Få minst två rustningar att buga mot en gemensam mittpunkt. En dold luftkanal öppnas. Den tredje kan lockas ut på en frusen bro eller desarmeras när den speglar en tom hand.

En felaktigt riktad attack spräcker spegeln och lämnar ett enda återstående eko i skärvorna. Det går att flytta skärvorna. Med fler grupper ökar antalet siktlinjer mellan salarna. Prova att lägga ifrån sig vapnen före slutmomentet och att stänga av all ljudåterkoppling. En återställd sal visar den ursprungliga tronföljden i isen.

## D-10 · The Mother of Thunder

**Tavara · mall 7.** Följ flocken in i en storm vars centrum rör sig. Banans viktigaste tillgångar är torra öar, rörliga ledare och en markväg för de unga djuren.

1. Päls och fanor reser sig två sekunder före urladdning. Placera ledare i lä eller kör en vagn med metallast mellan två torra diken. Om ledaren försvinner får en Ward i metall ta över under skydd.
2. Öppna tre leder genom det växande regnet. Folk på marken kan flytta torra halmbalar medan glidare skär ner blöta linor, eller tvärtom skjuta linor över fältet och låta djuren dra balarna.
3. När den sista ungen har fri väg kan stormens centrum ledas till pelaren. Rikta en kedja över marken eller rid med en vingad varelse och förankra en fånglina i toppen. Skada på modern gör henne försiktigare och förlänger avståndet till flocken.

Ett felslag får flocken att vända mot ett annat vadställe. Nästa varning ska gå att uppfatta på samma avstånd. Fler lag behöver täcka fler delar av en längre flock. Se till att ovädret kan lösas helt från marken och att djurens väg faktiskt är framkomlig. Som minne får spelaren ett spänne vars trådar rör sig före oväder.

## D-11 · The Last Exhalation

**The Underfold · mall 8. The First Breath.** Fyra regionala pelare öppnar vägen vid Old Survey. En transportkorg med rep går före det första fallet. Spelare som ansluter efter öppnandet behöver inte ha deltagit i alla fyra segrarna.

- **Knäfallet.** Flytta kolossens tyngd över ett stödben. Led ett svep mot en stöttande klippa eller lasta en hängande bro med gruppens egen vikt. En utdragen suck och en axel som sjunker visar klätterfönstret. Att enbart nå noll hälsa räcker aldrig för att befria den.
- **Bestigningen.** Låt en grupp säkra en stig från hand till skuldra medan andra läser fyra band i berget. Ett vanligt speltest börjar med 18 sekunders knäfall enligt dagens server. Fånglinor, avsatser och medspelare kan rädda en sen klättrare.
- **Banden.** Is kan smältas eller slås sönder, eld kan kvävas med vatten eller avskärmas från sitt drag, slagg kyls före tung träff eller ramm, och den sista förseglingen leder en urladdning eller bryts av en tung motvikt. På kroppen finns inga oändliga källor. Spelare på marken måste hitta nya vägar att leverera det som saknas.
- **Frigörelsen.** När banden lossnar rör sig luft genom bröstet. Håll en passage öppen. Rikta handbälgarna mot öppningen och tryck ihop dem samtidigt, eller låt en förberedd tryckkammare svara på det första andetaget. Ljudet färdas över alla tre lager. Kolossen reser sig och går sin väg. Varje närvarande spelare får tillbaka en säker väg till ytan.

**Skillnad mot den spelbara versionen.** I [serverns nuvarande möte](../server/src/sim.rs) behöver klättraren använda redskap och slag mot bandens material. Mötet avgörs när det fjärde bandet lossnar. Den separata prövningen av luftvägen ovan är ett designmål för EC-10.

Ett räddat band förblir löst genom nästa knäfall i samma försök. Kräv stöd från båda höjderna även vid åtta spelare. Vid sexton kan repgrupper klättra på var sida. Om världen redan har befriats av en annan grupp får nästa grupp avsluta sitt möte med egna belöningar utan att förlänga cykeln.

## D-12 · Två andra räder och gemensam granskning

**The Choir Below.** En avlägsen dal i The Underfold svarar på de ljud som spelare skapar i The Reach. Inne i instansen delar gruppen sig mellan en kopia av dalens ovansida och resonansrummet nedanför. Den första gruppen flyttar klockvikter, den andra riktar ekot genom vatten. Vid fel ton visar ringar i dammet var nästa ras kommer. Tysta hela kören med våt duk för att klättra genom struparna, eller få de felstämda stämmorna att slå ut varandra. Vägen tillbaka öppnas genom en sprucken trumma. Ytterligare lag får var sin förskjuten stämma. Ett bevarat eko kan spelas i hemmet.

**The Palace of Unfinished Things.** Ett byggnadsverk i The High Drift tar form av vad besökarna lägger ifrån sig. Börja med att göra ett golv av dörrar. Nästa sal återanvänder varje sak som lämnats kvar, inklusive det skydd som fienden då får. Bär med allt och riskera att tyngden tippar valvet eller släpp ut vinden så att golvet viks till en bro. När skuggorna börjar förlängas vänder tyngden. Tappade föremål fångas i slöjor och kan hämtas från undersidan. Vid fler lag måste en bro bära nästa lags last innan deras eget valv går att säkra. Bygg en ofullbordad miniatyr i hemmet med den sista lösningens silhuett.

De två extra räderna ger egna berättelser och hantverk. De ändrar inte antalet regionala pelare.

| Obligatoriskt prov för varje ny mall | Vad som sparas i testprotokollet |
|---|---|
| Fem i varje dungeon, åtta och sexton i varje raid, 100 ms och 2 % paketförlust | Försök per gruppstorlek, misslyckade förlopp, återställning och faktiska vägar till seger. |
| En människa offline med följeslagare | Instruktion som gavs, svar när en väg var blockerad och om spelaren kunde ändra planen. |
| Två mänskliga grupper utan lösningsguide | Skilda beslut, en beskriven räddning och ett läge där en annan spelare behövdes. |
| Negativ kontroll | Samma antal passiva figurer ska inte kunna klara det samordnade momentet på närhet. Ett byte av roll får aldrig ensamt låsa vägen. |
| Frånkoppling, omstart, sen ankomst och redan befriad värld | Exakt vilka föremål, öppningar, belöningar och världsändringar som överlevde. Skilj instansens resultat från världens resultat. |

En genomspelande robot ger belägg för att en väg fungerar. Den kan aldrig intyga att spelare spontant samarbetar, upptäcker alternativa lösningar eller vill återvända.
