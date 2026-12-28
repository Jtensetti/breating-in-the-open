# The Quartermaster's Ledger

I Old Kettle har någon hängt en sten i en tråd ovanför bardisken. När stenen slår mot en kopp bär värden in veden och stänger luckorna. Den som tittar närmare ser en tand från en Thrummaw. Samma tand kan varna en gruvarbetare för ras, avslöja en rusande fiende eller sätta en klocka i rörelse under en belägring.

**Etapp 1.** I-01 och grundrecepten i I-04 redovisar vad som redan finns. Övriga egenskaper, priser, användningar och namngivna varianter är designmål. De behöver ekonomi- och speltest före leverans. Namnen ska vara desamma i båda språkversionerna.

## I-01

### De första 37 numren

[Grundtabellen](../karna/src/data.rs#L124-L174) rymmer tretton grundposter och åtta utrustningstyper med tre utföranden. Spara alltid id vid namnbyte. Order, sparade karaktärer, handel, recept och ikoner måste peka på samma föremål även när texten ändras.

| Id | Namn | Betydelse |
|---|---|---|
| 0 | Breeze | Valuta. Bokförs i hela enheter. |
| 1–2 | Timber, Stone | Basbyggen, med Timber även för tidigt smide. |
| 3–6 | Ore, Mere Reed, Frostglass, Thunderstone | Regionala varor från Kharoven, Merrowen, Skeld och Tavara i denna ordning. |
| 7–8 | Berries, Deepglow | Föda respektive en insats för Deepforged. |
| 9–11 | Soup, Warming Soup, Cooling Soup | Mat vid lägereld. |
| 12 | Sigh | Personlig upptäckt. Håll åtskild från en handelsvara. |
| 100–102 / 103–105 | Ward Armour / Ward Hammer | Grundvara Ore. Nästa material Mere Reed för dräkt, Frostglass för vapen. |
| 106–108 / 109–111 | Weaver Cloak / Weaver Staff | Grundvara Mere Reed. Nästa material Frostglass respektive Thunderstone. |
| 112–114 / 115–117 | Wind Garb / Wind Spear | Grundvara Frostglass. Nästa material Thunderstone respektive Ore. |
| 118–120 / 121–123 | Steamer Coat / Steamer Ladle | Grundvara Thunderstone. Nästa material Ore respektive Mere Reed. |

Varje tretal går från **Plain** till **Fine** och **Deepforged**. Skilj dem åt med synlig söm, infattning och gravyr även när färgen försvinner. Det första vapnet behöver en silhuett spelaren vill behålla.

Utökning med exempelvis **Wind Bow** behöver en egen beständig nyckel. Dagens beräkning utgår från en tät följd från 100 till 123. Att bara lägga till ett nytt nummer riskerar att ge fel utrustningsplats, tomt namn eller fel bild. Inför ett versionsmärkt register med explicit plats, modell, bildruta, material, rollanknytning, recept och handelsvillkor. Läs gamla nummer utan att flytta dem. Låt export och import över olika versioner avvisa okända varor med begripligt besked och lämna originalfilen intakt.

### Fem verktyg från första dagen

I [C-01](COMBAT.md) anges ordningen från tomma händer till handbälg, glödtång, vattenflaska, isskopa och kondensator. Ordningstalen gäller bara verktygsvalet. De har ingen koppling till varunumren i tabellen ovan. En vattenflaska fylld vid bäcken ger ingen handelsvara. En tom isskopa kan bäras samtidigt som en laddad kondensator. Mängden i varje verktyg bokförs separat. [P-01](PROGRESSION.md) styr hur mycket som ryms.

## I-02

### Ett fynd har flera liv

Ett föremål behöver massa, bärförmåga, dragstyrka, värmekapacitet, ledningsförmåga och en begriplig brottgräns där de spelar roll. Ett provexemplar kan vara blött, upphettat, böjt eller urladdat. En väska får bara slå ihop likvärdiga tillstånd. En laddad spets ska aldrig förvandla en hel bunt till laddade spetsar.

Följande är första **riktpriser i Breeze**. Första talet är vad en lokal handlare erbjuder för en enhet. Andra talet är vad spelaren får betala ur befintligt lager. Ett streck betyder att affären saknas. Priser på spelarnas marknad är fria. Efterfrågan, transport och begränsat lager ska provas i [SOCIAL.md](SOCIAL.md). Varor med klocka visar sin återstående brukstid före köp.

| Material | Spår och skörd | Första egenskap och alternativ användning | Sälj / köp |
|---|---|---|---|
| Pibble Stone | Lämna en motvikt vid en ordnad stenrad | Studsar över vatten. Bär en lätt tråd under en grind. | 2 / 6 |
| Whifflet Down | Kamma läsidan av ett vindskydd | Fångar luft när det vecklas ut. Minskar en lasts effektiva tyngd i uppvind eller bromsar ett fall. | 3 / 10 |
| Hushling Fur | Plocka ur bark efter nattvilan | Dämpar skrammel från en rustning eller ljudet av ett vinschhjul. Tappar effekten genomvått. | 17 / 46 |
| Copperjaw Enamel | Hämta avstötta tandplattor nära malm | Tål hetta. Klä en ugn eller isolera ett handtag. Spricker vid snabb avkylning. | 14 / 40 |
| Gullump Bladder | Samla en tom hinna efter hudbyte | Fyll med luft för att lyfta last i vatten. En andra hinna tjänar som reserv till ett tryckkärl. Punktering tömmer den. | 6 / 18 |
| Bellowram Horn | Leta efter ett fällt hölje vid hjordens viloplats | Förstärker riktat tryck. Signalera över en dal eller förstärk ett bälgslag. Avslöjar positionen. | 45 / 120 |
| Vaskyr Flight Feather | Följ en storm till en rastplats | Drar till sig laddning. Jorda en mast eller styr en urladdning till ett vått mål. Ledaren kan nå skytten. | 30 / 90 |
| Mournscale Oil | Skumma av vass där sången tystnat | För ljud längs en vattenyta. Hitta en dold sluss eller locka en flock bort från en brygga. | 28 / 86 |
| Drellak Sinew | Tvätta torkade fästtrådar från en övergiven lya | Lagrar drag i en båge, ett klätterrep eller en katapult. Förkolnar i eld. | 22 / 65 |
| Thrummaw Tooth | Följ gnagspåren efter ett tandbyte | Vibrerar vid tung markkontakt. Häng i en lina för larm eller placera på klippan för att avslöja ett tomrum. | 38 / 110 |
| Orrumbel Heartwood | Fäst en rem på en självdöd gren när djuret vilar | Knoppar ur kvarvarande levande ved vid fukt. Laga en båge eller kila upp en dörr. Har en enda tillväxtreserv. | 60 / — |
| Grumple Wax | Skrapa runt en stängd jordhög | Tätar en blåsa eller fäster ett verktyg på en pil. Hetta mjukar upp det. | 4 / 13 |
| Brindlehorn Crown | Följ flockens vinterstig efter fällning | Darrar i ett laddat fält. Kan varna en ryttare eller slå till en fjäderlätt kontakt. | 8 / 25 |
| Spindlefox Tread | Ta ett avtryck med mjukt vax | Fördelar vikt på snö i en sko eller på ett slädmedsbeslag. Sämre sidgrepp på sten. | 5 / 16 |
| Mosswick Thyme | Klipp växtens yttre blad | Behåller vätska i het luft. Lägg i buljong eller bind fukt runt ömtåliga frön. | 3 / 11 |
| Lacefin Film | Hämta torkade avlagringar vid tidvattenlinjen | Visar ström genom att fladdra i en pilnock eller längs ett vattenintag. | 4 / 15 |
| Hailspinner Silk | Ta ned en övergiven frosttråd | Samlar droppar i dimma. Fungerar som enkel regnutlösare. | 9 / 28 |
| Wickmoth Dust | Pensla ur en tömd blomställning | Glöder i luftdrag. Strö vid en spricka eller sätt på en mörk pilbana. | 5 / 14 |
| Ferryback Scale | Skölj lös sköldplatta ur strandgrus | Flyter med lätt last. Fungerar som skydd över en veke. | 12 / 36 |
| Sleepglass Trail | Skrapa av gryningens tunna film | Gör rimfrost klar en kort stund. Läs ett avtryck eller släpp ljus genom en frusen lucka. | 32 / 96 |
| Siltwhale Fin Rib | Gräv efter en naturligt avbruten ribba | Böjer sig längs sandens flöde. Förstärk en slädmede eller en vingspets. | 48 / — |
| Cresset Scale | Sålla avlagringar kring varma källor | Håller ett kärl varmt eller drar upp en liten luftström över ett segel. | 10 / 32 |
| Veil Cricket Husk | Samla tomma skal i torra gångar | Knäpper i tryckfall. Häng under en bro eller lägg i en öppen hand inför ett dyk. | 5 / 15 |
| Gallows Thread | Lossa en tom kokong | Drar ihop sig i hetta. Utlös en fälla eller återställ ett spänne från andra sidan lågorna. | 7 / 22 |

Använd [B-02](BESTIARY.md) för att lokalisera arterna. Ingen av de tänkta skördarna kräver att spelaren tömmer ett revir på djur. Handelsanbud för material med streck i köpordern kan fortfarande komma från andra spelare.

## I-03

### Förädling och tillstånd

**Weather Jelly** börjar som en genomskinlig gelé. Om den hettas upp får den en glödande kärna och släpper ut värme när höljet brister. Kyla ger ett blankt brott med en tunn frostplym. Blixt ger en förgrenad laddning som söker ledande vägar. Vatten för bort överskottet. Det ska gå att se hur en fientlig skytt preparerat sin pil och välja skydd. Samma gelé fungerar i en sköldsula, bakom en låssprint och i en skopa.

**Hur material kombineras.** En fysisk bärare, ett fäste och en verksam del. Vax kan fästa en pennspole på en pil, en tand på en dörr eller en geléhinna under en sköld. En krok används i stället för vax om dragkraft krävs. En tyngre spets ändrar pilbana och penetrationskraft. Ett större segel bromsar i motvind. En ledande del förblir ledande så länge den sitter kvar. Fästet går att skära, värma eller dra loss. En sliten del ska varna med ljud och rörelse före brott.

**Ett konkret förlopp.** En Windshot fäster Vaskyr Flight Feather med Grumple Wax på ett spjut och sätter det i en mast. En Weaver drar masten mot en bassäng. Efter urladdningen mjuknar vaxet av värmen från en närliggande brand. Fjädern faller i vattnet och nästa blixt söker en annan väg. En spelare som i stället använder ett metallbeslag behåller fjädern men leder också ström fram till den som håller masten.

Egenskaperna följer delen när den tappas, stjäls i ett tillåtet möte eller säljs. Vid spelets återstart ska ett urladdat föremål fortfarande vara urladdat. Samma regel för stöd, vikt och ledning tillämpas på ryttare och fordon som på handburna föremål.

## I-04

### Recept som lär genom användning

I nuvarande kod kostar Soup tre delar Berries. Warming Soup ersätter ett bär med Ore och Cooling Soup ersätter ett med Frostglass. En måltid tar tre sekunder och registreras vid första tuggan efter en sekund. Avbryts den efter första tuggan är maten förbrukad. En fullföljd måltid ger 30 sekunders mättnad. Öppnad väska stoppar aldrig tiden.

I grundsmidet kräver Plain fyra Timber och två av grundvaran i I-01. Fine använder den tidigare delen, åtta grundvaror och sex av den andra varan. Deepforged använder Fine, tolv av andra varan samt sex Deepglow. En Deepforged Ward Hammer från grunden kostar alltså fyra Timber, tio Ore, arton Frostglass och sex Deepglow. Ett smidesprov ska följa alla byten mellan spelarna och säkerställa att den gamla hammaren faktiskt lämnar väskan.

| Nytt recept | Insats för en sats | Prova först | Annan användning eller kostnad |
|---|---|---|---|
| Wind Bow | 3 Timber, 1 Drellak Sinew, 2 Mere Reed | Kapa ett rep från avstånd | Den som saknar senan kan låna en övningsbåge på skjutbanan. Bågen tar samma plats som spjutet. |
| Reedshaft | 1 Timber, 1 Mere Reed ger 6 pilar | Fäll en liten bjällra | En pil måste bära överförd laddning för att antända något. |
| Kiln Needle | 1 Deepglow, 2 Copperjaw Enamel, 1 Frostglass, 1 Reedshaft | Spräck en exponerad fog | Kostsam spets som går förlorad även vid miss. Vanlig pilskada mot levande mål. |
| Weather Jelly | 2 Mere Reed, 1 Grumple Wax, vatten | Frys en hinna på en sköld | Laddas även med hetta eller blixt. En enda lagrad dos går åt vid brott. |
| Burst Pod | 1 Gullump Bladder, 1 Grumple Wax, 1 Mere Reed | Förskjut en lös sten | Återanvänd kärl efter försiktig tömning. Om hinnan brister går den åt. |
| Ferry Sling | 2 Gullump Bladder, 1 Drellak Sinew | Flotta en malmlåda | Punktera ena sidan för att luta lasten under en låg bro. |
| Footfall Bell | 1 Thrummaw Tooth, 1 Mere Reed, 1 Ore | Hör en patrull före kröken | Kan också larma för de egna leden. |
| Coldwick | 1 Wickmoth Dust, 1 Ferryback Scale, 1 Mere Reed | Lys upp en sjunken grind | Kräver luft för att lysa. Lägg den i en luftficka. |
| Clear Broth | 1 Mosswick Thyme, 1 del Berries, vatten | Skapa en läkande plym över eld | En pöl före uppvärmning. |
| Saltwake | 1 Mere Reed, 1 Mosswick Thyme, saltvatten | Stöd en trött klättrare | Kräver att mottagaren håller sig i molnets bana. |
| Hearthmilk | 1 Cresset Scale, 1 del Berries, vatten | Tina en kamrat | Den egna isbron tinar också. |
| Cold Brew | 1 Frostglass, 1 Mosswick Thyme, vatten | Kyl en överhettad stav | Den blöta bäraren blir en ledande väg. |
| Quietus Ink | 1 Mournscale Oil, 1 Mosswick Thyme, 1 Grumple Wax | Stryk brygden på en sele eller ett beslag i 20 s. De första tre skrapljuden fångas i vaxet. | Vatten eller det fjärde ljudet släpper ut alla tre. Violett avtryck på trä och en karakteristisk doft vid inspektion. |
| Borrowed Heart | 1 Deepglow, 2 Mosswick Thyme, 1 del Berries, vatten | Förbered gruppen inför ett hårt slag | Kortvarigt skydd. Två kast kan aldrig fördubbla det. |

Vatten och saltvatten tas vid en källa eller ur en förberedd behållare. I-04 anger insatser. [COMBAT.md](COMBAT.md) styr tider, materialåtgång, kast och verkan. Ett kast förbrukar en beredd sats. Den som delar en sats kan inte äta resten för en andra full måltid.

## I-05

### Tre personer som delar en försörjningskedja

En fångstman samlar en tom säckhinna på väg mot Willowmere. En handlare köper den direkt för 11 Breeze, lastar sin vagn och säljer den till en Weaver i Leth för 16. Fångstmannen har fått fem mer än ett lokalt handlarbud. Handlarens bruttomarginal är fem före skatt, last och förluster. En Weaver sparar två jämfört med det föreslagna butikspriset och kan få varan även när butiken är tömd. Gruppen använder hinnan i ett tryckkärl, välter en blockerande mur och öppnar en kortare handelsväg. Nästa resa kräver mindre tid och ger konkurrenter tillgång till samma köpare.

Kontrollera handelsvärdet över flera världscykler. Följ varutillgång, genomförda affärer, antal tomma handelsbodar, förluster längs väg och lönsamhet för skörd jämfört med jakt. En försäljning till en handlare måste minska dennes budget och öka verkligt lager. En matsedel, återvinning eller rundresa mellan två butiker i samma stad får aldrig skapa oändligt med valuta.

## I-06

### Namngivna föremål med en historia

Varje föremål byter en egenskap eller ett handgrepp inom sin befintliga styrkebudget. Namnet får en historia, en modell och ett sätt att påverka världen. Ett smycke fästs i dräktens befintliga utrustningsplats. En belägringsdel hör till klanens bygge. Båda använder samma begränsningar som en vanlig del på motsvarande plats.

| Namn | Form och ursprung | Unik handling | Avvägning |
|---|---|---|---|
| The Last Argument | Tung hammare av den sista klockan från The Bellfoundry | Rikta stöten längs en spricka flera steg bort | Det långa eftersteget lämnar sidan öppen. |
| Mercy | Kortbladig yxa från en räddningsbåt i Merrowen | Klyv en lina utan att skada den bundne | Kort räckvidd mot rustning. |
| The Widow's Needle | Ett styvt färjspjut från Widow's Crossing | Nåla en lina genom ett genombrutet beslag på avstånd | Spjutet sitter kvar tills det hämtas. |
| Seven Silences | En dolk med sju lösa ringar, från en vakt i The Blind Menagerie | Håll inne ringarnas ljud för ett tyst grepp om ett lås | Släpper man taget hörs hela följden. |
| The Uninvited Guest | En portabel murbräcka som återfanns vid Varnhold | Fäst i timret och låt två personer svänga den mot gångjärnet | Tre lägen att försvara under monteringen. Endast under tillåten belägring. |
| A Gentle Reminder | Ordförandeklubba från The White Parliament | Väcker en kort tryckvåg i ett spänt rep | Måste träffa repet. Svagare mot en kropp. |
| Yesterday's Thunder | En båge ur spillrorna av en stormmast i Tavara | Håll en urladdning i ett ledande fäste tills pilen dras ur | Motståndaren kan jorda fästet eller undvika det. |
| The Weight of Promises | Sköld med avskavda handavtryck från Leth | Plantera som skydd som även en vän kan hålla | Bäraren lämnar skölden och kan inte parera med den. |
| Old Faithful | Lappad jaktbåge från Crow's Rest | Bibehåller stadig draglängd genom regn och snö | Saknar plats för tung specialspets. |
| The King's Apology | Böjt ceremonisvärd från The Court of Hollow Kings | Fånga ett lätt vapen mellan klinga och parerstång under en parering | Bådas händer binds under samma korta rörelse. Ingen spelare förlorar sitt vapen. |
| A Borrowed Tomorrow | En sprucken medaljong från The Drowned Bells | Flytta en del av orkens återhämtning till nästa omtag vid klättring | Efterföljande återhämtning minskar lika mycket. Ingen resurs skapas. |
| The World Was Younger Then | Vandringsstav av en levande gren, funnen i Orrumbels spår | Fäst i fuktig jord och låt en gren spänna upp en duk eller ett rep | Staven är bunden tills grenen åter släpper. |

Alla källor ska finnas kvar eller återkomma efter att världens cykel vänt. Ett recept eller en återfunnen del måste kunna nås på nytt. En inskription med den ursprungliga bärarens resa kan vara unik. Den fysiska funktionen måste gå att återvinna av senare spelare.

## I-07

### Hur en vara presenteras

**Gullump Bladder**

> *Often mistaken for a second moon by people walking home across the marsh. A dry one will lift a crate. A wet one will lift a smaller crate.*

Visa den tunna halsen, sömmen där hinnan släppt och två skilda silhuetter för tom respektive fylld säck. I väskan visas antal, last, skick och möjligt fäste. I världen syns hur vattnet pressar upp den. Ett marknadsbud visar om varan har hål. Tidigare ägares personliga anteckningar följer inte med.

**The Last Argument**

> *The bell cracked at the first strike. The bridge held for another nine minutes.*

Den lutande klockprofilen ska kännas igen på en spelares rygg i en folkmassa. Ljudet före ett slag är ett halvt klockljud. En spricka sträcker sig från fästet ner mot eggen och pekar åt det håll stöten kommer färdas.

## I-08

### Prova hela kedjan

1. Läs en äldre väska med alla 37 id. Lägg tillbaka en utrustad del, handla, tillverka och exportera. Jämför id, ägare, antal, ikon och utrustningsplats i båda språkversionerna.
2. Avbryt en måltid efter 0,9 respektive 1,1 sekunder. Den första maten ska ligga kvar, den andra vara förbrukad. Ingen av dem får läka. Slutför därefter en hel måltid och kontrollera mättnad.
3. Använd samma Grumple Wax som tätning, pilfäste och sköldfäste i tre olika försök. Värm alla tre. Smältningen måste följa samma regel. Ingen del ska finnas både i väskan och kvar på föremålet.
4. Tillverka en Kiln Needle, missa fogen och träffa en spelare. Bekräfta vanlig pilskada och en förbrukad spets. Upprepa med en exponerad keramikfog.
5. Fånga skörd, transport, delad affär, avbruten affär och omstart under leverans i samma bokföringsprov. Redovisa varje fysisk vara och varje Breeze före och efter. Verifiera att en full eller tom bod faktiskt förändrar vägen en spelare väljer.
6. Låt en erfaren och en ny spelare lösa samma passage med namngiven respektive vanlig utrustning. Registrera vilka föremål de kombinerar, vilket motdrag som fungerade och om den nya spelaren kunde göra en avgörande insats.
