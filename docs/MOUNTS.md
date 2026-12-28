# Riding in Veyr

I ravinen växer ett träd mitt i vägen. När löven börjar röra sig utan vind förstår ett sällskap att trädet står på en rygg. De kan vänta på att vägen öppnas, ta höjd och hoppa ombord eller lägga ut salt för att styra nästa steg. Om de klättrar upp och fem personer samtidigt rusar ut på samma sida ska djuret reagera.

Det är prövningen för all ridning i Veyr. Den som ser en rörlig kropp ska kunna formulera en fysisk idé och få ett begripligt svar. Detta dokument beskriver etapp 1. Alla designer utöver redovisad kod kräver senare implementation och speltest.

## M-01

### De nio befintliga posterna

Tabellen förankrar nya namn i befintliga numeriska id från [data.rs](../karna/src/data.rs#L81-L104). Numren ska överleva även när text, rigg eller regler byts. Kapacitet är deklarerade platser inklusive förare. Belastning, enskilda sitsar och den nya tämjningen behöver valideras separat.

| Sort | Nytt namn | Kodens utgångsläge | Utformning i nästa version |
|---|---|---|---|
| 6 | Grudgeback | Vild, 1 plats, 11 s | Sömndrucken jätte. En ryttare i nackringen påverkar stegen. |
| 10 | Orrumbel | Vild, 5 platser, 7 s | Vandrande fästning. Stenar, grenar och klippavsatser ger fem avgränsade stödytor. |
| 11 | Siltwhale | Vild, 3 platser, 9 s | Två ryggfästen och en dragpunkt för lina. Dyker i sand. |
| 12 | Brindlehorn | Tämjbar, 1 person, 1 plats | Första ridlektionen på öppen mark. Ett vibrerande horn varnar för blixt. |
| 13 | Copperjaw | Tämjbar, 1 person, 1 plats, rammar | Skalbärande malmätare, hög dragkraft, svår att hejda vid stark hetta. |
| 14 | Gullump | Tämjbar, 1 person, 2 platser, simmar | Djupa sund och korta språng. Lastfästet ska sitta bakom strupsäcken. |
| 15 | Skerrick | Tämjbar, 2 personer, 1 plats, glider | Lätt flockjägare. Den ena bryter flockens jaktmönster medan den andra möter landningen. |
| 16 | Bellowram | Tämjbar, 5 personer, 2 platser, rammar | Gemensamt arbete enligt M-03. Lång startsträcka utan extra rusningsknapp. |
| 21 | The First Breath | Särskilt raidmål, deklarerat för 16 | Bestigs när kolossen ligger på knä. Bryt banden under öppningen. Ingen kan lägga kolossen i stallet eller styra den som transport. |

Nuläget i [sim.rs](../server/src/sim.rs#L440-L464) räknar personer inom nio meter. En [nedräkning](../server/src/sim.rs#L348-L357) avgör när tämjningen registreras. [Spelarens data](../karna/src/proto.rs#L78) lagrar en art. Ny design behöver en egen individ med spårbar historia. En omräkning av dagens nedräkning uppfyller inte M-03.

## M-02

### Vad kroppen tillåter

För varje rörlig kropp ska innehållsverktyget visa vad som bär vikt, vad som går att hålla i, vad som kan dra en lina, vad som kan lossna och var man kan landa. Alla ytor har en lokal position på riggen, normal, största last, fri höjd och riktning för avkastning. Spelaren kan gripa även en vinge som sedan viker sig. Ge respons genom en tydlig deformation och ett kort ljud före brott.

| Kontakt | Förutsättning | Vad spelaren får göra | Vad som kan gå fel |
|---|---|---|---|
| Sitta | Sadel, överenskommelse eller tillit | Styra riktning, bromsa, luta och ge en tränad signal | Panik, låg ork eller terräng gör att djuret avviker. |
| Stå | Bärande yta och stöd under fötterna | Gå, sikta, blockera, räcka ut en hand | Lutning flyttar tyngdpunkten utanför stödet. |
| Hänga | Handtag eller gripbar kant | Klättra, växla grepp, använda en hand | Ryck, slag och låg ork sliter loss handen. |
| Bogseras | Dragpunkt och obruten lina | Åka sköld eller släde, växla riktning genom sidotryck | För snäv kurva, klippa, hetta eller ett dyk sträcker linan. |
| Färdas med flock | Flera små lyftkrafter i samma lina | Lyfta en lykta, sedan följa en lättad korg uppåt | Skingrade djur sänker korgen. Ett ensamt djur räcker aldrig för en vuxen. |
| Bära en vän | Uttrycklig inbjudan och en rörelse som bär last | En hoprullad försvarare rullar medan en annan balanserar och skjuter | Båda kan avbryta. Vid fredsgräns stoppas oönskad knuff, skada och tvångstransport. |

**Fysikprov.** Beräkna världshastigheten för en ryttare från bärarens linjära hastighet, rotationen kring centrum och ryttarens egen lokala rörelse. Vid släpp följer tangentens fart med en gång. Om djuret byter cell ägs hela gruppen under steget av samma simulering. Tidigare plats och riktning får aldrig appliceras igen när spelaren hoppar av. Ett skott från ryggen ärver skyttens momentana fart.

**Viktprov.** Ett rep mellan två rörliga kroppar överför drag åt båda håll. Förankra ena änden i ett träd och ett lätt djur vänder. Förankra i en större kropp och grenen brister före djuret. Spänningen visas som rakare rep, knarr och vibration. Rep får inte fästa i andra spelare utan deras medgivande. Maximalt en levande bärare och en bogserad last per kedja förhindrar rekursiva torn av åkande figurer.

## M-03

### Hur en Bellowram blir er

**Miljö.** En klippkant, en mjuk sänka, en tuva med högt gräs, vatten och en öppen utväg. Djuret upprepar sin betesrunda tills någonting händer. Den första varningen är en kil i gräset och två dova andetag. Den som står rakt framför djuret har redan gjort ett misstag.

Följande fem bidrag måste utföras av fem olika deltagare under samma försök. Ledaren får ta vilken uppgift som helst. En anlitad följeslagare behöver genomföra motsvarande handling i världen. En spelare som enbart står i närheten bidrar inte.

| Arbete | En möjlig handling | En annan väg | Bevis i simuleringen |
|---|---|---|---|
| Frilägg vägen | Lyft bort hindret med ett rep | Bränn torrt ris och släck innan djuret når röken | Öppen passage bred nog för båda hornen och spår av vem som skapade den |
| Vänd rusningen | Ta emot ett horn med vinklad sköld | Låt djuret väja undan ett spänt tyg | Nästa steg avviker från klippan in mot sänkan |
| Få ned farten | Blöt marken och kyl det yttersta steget så djuret glider uppför motlutet | Öppna en dammlucka och låt vatten motverka steget | Farten sjunker under trav medan djuret har båda frambenen i sänkan |
| Avled rytet | Rikta en tryckvåg åt sidan | Res en skärm av tovade ljuddämpande fibrer | Ryttaren håller sig inom räckhåll under själva rytet |
| Behåll kontakten | Hoppa på från klippan, luta mot rycket, lätta handen vid utandning | Ta hornfästet från sidan och flytta greppet framåt mellan rycken | Ryttaren sitter kvar genom två olika rörelser och gör en kontrollerad avstigning när djuret sänker huvudet |

Spelaren ska se varför försöket lyckas genom damm, hovavtryck, huvudrörelser och hur djuret först går iväg, sedan kommer tillbaka när det hör samma signal. På vägen ut kan man lämna flocken eller binda den nya individen till en vald skötare. De övriga får träningskunskapen och sin medverkan antecknad. Bara en individ skapas.

**Fel och återhämtning.** Rök i sänkan ändrar vägen. En glömd lucka kan översvämma landningsplatsen. Ett missat grepp ger en räddning från sidan eller ett fall. Inträffar skada drar djuret sig undan till en annan del av sitt verkliga revir. Efter återhämtning kan gruppen använda markändringarna igen. Gamla händelser räknas aldrig som nya bidrag. Det måste gå att se vem som ännu behövs utan att öppna ett uppdrag.

## M-04

### Ritten efter landningen

**Gallopenny och Brindlehorn.** På en betesäng under den första ökedjan ska en ensam spelare kunna iaktta betesriktning, hålla sig i lä och låta djuret lukta på handen. Hopp direkt på ryggen ger en möjlig men svårare start. När djuret drar in luft lutar ryttaren framåt. När hovarna tar mark ger ryttaren efter och sparar ork. En stel hand kostar ork vid varje landning. Med slappt grepp kan djuret skaka av ryttaren. Bild, ljud och en enkel rörelseriktning ska räcka. Erbjud håll- eller växlingsläge för greppet.

**Rimehart.** Två vallare täcker varsin flyktlinje. En tredje person kan leda in en lugn flock, eller så förbereder de två själva en öppen fålla. Om alla försvinner innan djuret är tryggt hoppar det ut. En spelare som bara står vid grinden räknas aldrig som vallare.

**Ferryback, Snowmantle och Drellak.** En simmare som följer en sköldpadda genom ett strömskifte utan att hindra den kan bjudas upp på skalet. En björn som fått tillbaka sin blockerade vinterväg kan tränas att stanna efter en tackling. En klippklättrare behöver en verklig motvikt på andra sidan skrevan innan den bär en ryttare. Alla tre uttrycker tillit genom att frivilligt erbjuda en lägre påstigningsyta.

**Terrängen väljer också.** En Duneskip kan dra en släde med tre medresenärer över sand. På berg måste gruppen gå eller lägga ut medar. En Chime Ox kan göra samma arbete på snö. En Skerrick tappar bärkraft i motvind när den är fullastad. Copperjaw skyddar mot löst stenras men söker en närliggande smedja under okontrollerad flykt.

## M-05

### Vilda färder

| Situation | Hur gruppen gör | Motspel och utgång |
|---|---|---|
| Ett läger under en sovande Grudgeback | Hoppa från en avsats, ta tag i en ring, låt en vän blända ena ögat med spegelljus och flytta vikten åt andra hållet. | Den blundar och rusar på ljudet. En repad ring kan lossna. När greppet tar slut följer fall och landning. |
| Fem vänner på Orrumbel | Två håller varsin gren, en spänner en lina över skuldran, två kastar tryckladdningar från ryggen. Byt plats före nästa krängning. | Två steg med stigande grusregn förebådar en skakning. Sök lä bakom trädet. Djur och kroppar kan slå emot ravinväggen. |
| Siltwhale i lös sand | Håll jämn fart på en Duneskip, fäst linan i fenans bakre fåra, flytta till skölden och håll linan snett mot valens färdväg. | Fåran tystnar innan valen dyker. Släpp för ett långt språng. En kvarhängande lina går av eller drar ryttaren mot gapet. |
| Blacktide Courser vid en belägring | Sänk till högst 10 procent liv, kyl rustningens fog och säkra greppet medan plåten böjs. Flera personer kan hålla öppningen genom att avlasta sidorna. | Ritten upphör efter högst 180 sekunder, vid förlorat grepp eller om djuret går omkull. Återfrysning förlänger aldrig tiden. Giltiga belägringsregler krävs för skada på en bas. |
| Kälke med tre skyttar | En förare styr djuret och tre medresenärer fördelar vikten. Pilar och laddningar avfyras för hand med egen ammunition. | Tung last förlänger bromssträckan. En träff i draglinan lossar kälken. Inga motorer eller monterade vapen. |
| Sköld i ett snöpass | Lägg fryst proviant eller en frusen geléhinna under skölden för nästan friktionsfri färd. Hoppa in snett mot en sköldmur. | Hinnan smälter. Sand, en motlutande ramp eller en sidoställd sköld styr bort färden. I skyddade zoner påverkas bara den egna farten. |

Vilda fästen förbrukar ork kontinuerligt. Nypor, kraftiga ryck, vapen med tvåhandsfattning och tung last ökar förbrukningen. En kamrat kan avlasta trycket och köpa tid. Vid noll grepp släpper handen och vanlig fallfysik tar vid. Djuret kan inte visslas fram, registreras, avlas eller dupliceras genom en övergång. Räder tillåter klättring på en boss under de fysiska öppningar som anges i [DUNGEONS.md](DUNGEONS.md). En vild ritt får aldrig hoppa över en regions obligatoriska strid.

## M-06

### Stall, avel och välfärd

Varje tam individ har ett id, en skötare, en plats, inlärda signaler, rädslor och en försörjningskälla. Vissling leder djuret längs en farbar väg. Ett berg, en stängd port eller en aktiv strid kan hindra det. Visa spår mot rätt riktning och ge möjlighet att hämta individen från ett bemannat stall när resan avslutats. Vid frånkoppling lämnar djuret ingen kopia på fältet. Spelare ska kunna avstå från spelet i månader utan att djur dör eller försvinner.

En uppfödare kan förena två vana individer med dokumenterad härkomst. En unge kan ärva en längre spurt med längre återhämtning eller lugnare temperament med långsammare start. Samma totalbudget gäller vild som uppfödd. Träning ändrar kommandon och färdvanor. Ingen generation får permanent öka alla egenskaper. Följ samma sträcka med en vild häst och en tränad efterkommande med last, hinder och öppna fält. De ska vinna varsin delsträcka.

## M-07

### Vad som behöver sparas

- Vid migration skapas ett individuellt register för varje befintlig sparad art med samma ägare och en inledande tillit. Ladda äldre världar två gånger och verifiera samma id och antal. Nya spelare börjar utan en individ.
- Håll isär djurets tillstånd, kontakt per ryttare, draglast och den korta listan med handlingar under ett tämjningsförsök. Varje plats har bara en innehavare. En transport kan byta ägare först när alla klivit av och lasten kvitterats.
- Tidsgränser följer världens simulering. Vid cellbyte förs återstående ork, kontakt, last, ockuperade fästen och starttid för vilda ritter över tillsammans. När bäraren faller måste varje ryttare få ett eget släpp och rätt fart.
- Håll räckvidd, last, ansvar för ramskada och vänskapliga zoner i samma regelkod som vanliga strider. Ägaren och den som aktivt styr måste gå att identifiera vid skada. Ett djur ska aldrig kunna användas för att släpa en ovillig spelare över en PvP-gräns.

## M-08

### Protokoll för godkännande

| Prov | Förväntad observation | Underkänn direkt om |
|---|---|---|
| Fem passiva personer står inom nio meter i en minut | Bellowram betar vidare eller varnar och går undan. | En timer, menyrad eller närhet ger ägarskap. |
| Upprepa försöket utan ett av de fem bidragen, ett i taget | Varje uteblivet arbete ger en begriplig fysisk följd. | Fyra handlingar och en passiv person räcker. |
| Genomför M-03 med två olika uppsättningar verktyg och därefter med följeslagare | Fem olika aktörer lämnar spår av sina handlingar i respektive omgång. | En rollkod öppnar en dörr eller en följeslagare fullbordar ett moment utan kontakt. |
| Två personer når sista platsen på Orrumbel samtidigt | En tar plats. Den andra behåller sin verkliga rörelse. | Båda blir fastlåsta eller en sjätte plats skapas. |
| Byt cell under bogsering och vid sekund 179 på Blacktide Courser | Linan förblir spänd vid bytet. Ritten upphör senast sekund 180. | Ägare, last eller tid nollställs. |
| Avbryt en väns åktur mitt i en rullning, både i fred och krig | Vännen kan själv lämna utan att föraren behöver godkänna det. | Färden är en tvångsförflyttning eller orsakar förbjuden skada. |
| Spela M-04 med ombundna knappar och utan ljud | Kropp och mark signalerar lutning, förlorat grepp och säkert avhopp. | Endast ljud eller ett hårdkodat tangentnamn avslöjar tajmningen. |

## M-09

### Första byggordning

Börja med Brindlehorn, Bellowram, Orrumbel och skölden. Det tvingar fram ett vanligt band, ett verkligt fempersonersförsök, ett rörligt underlag med flera spelare och en ridbar yta utan djur. Filma samma klyfta från marken och från den femte ryttarens perspektiv. Lägg till draglinor, simning och glidning först när en ryttare kan röra sig från rygg till mark utan hopp i position eller dubblerad fart.
