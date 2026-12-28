# Progression · Vad tar jag med mig hem?

**Föreslagen utvecklingskurva.** Det ska gå att se skillnad på två mantlar på torget i Leth. Den ena har tre sotiga lagningar och en klockkläpp i spännet. Den andra är sydd över sömmarna med blekt segelgarn. Båda kan ha samma försvar. Deras bärare har varit med om olika saker och kan visa en ny resenär olika vägar genom världen.

## P-01 · En växande kropp och en växande samling kunskap

I [data.rs](../karna/src/data.rs) ger dagens progression en förbättring per tre insamlade enheter. Liv och ork växer länge. Verktygens kapacitet når en gräns vid fem portioner. I [serverns utdelning](../server/src/hjarta.rs) ger dessutom den första segern i varje instans och cykel framsteg. När världens yta växer måste spelet skilja på det spelaren hittat, den kroppsliga fördelen och värdet av en ny upptäckt. Annars belönar varje ny ö redan starka spelare med ännu större avstånd till gruppens nykomling.

**Första förslaget för Sigh.** Behåll öppningen i dagens ordning. Ett fynd får ett unikt ursprung och ett tillfälle. Hittas samma föremål igen efter ny serverstart eller i ett överlappande landskapsavsnitt händer ingenting med kroppen. Att föra någon annan till fyndet är fortfarande värdefullt. Gästen gör en egen observation och kan i sin tur öppna vägen åt andra.

| Samlade framsteg | Hearts | Portioner per verktyg | Stamina | Vad spelaren kan pröva |
|---|---:|---:|---:|---|
| 0–2 | 5 | 3 | 100 | Ta glöd med tången, flyga på uppvind och välja en landningsplats. |
| 3–5 | 6 | 3 | 100 | En längre resa till fots utan att en mindre miss avgör allt. |
| 6–8 | 6 | 4 | 100 | Bära en fjärde portion vatten till ett långt lyft vid gjuteriet. |
| 9–11 | 6 | 4 | 120 | Ta den högre vägen, hämta en stång eller häng kvar vid en sidofena. |
| 12–14 | 7 | 4 | 120 | Våga ta en farligare arbetsposition åt en vän. |
| 15–17 | 7 | 5 | 120 | Spara en femte portion till återvägen genom passet. |
| 18 och fler | 7 | 5 | 140 | Kroppens grundvärden har nått provgränsen. Nya fynd ger andra vägar, kunskap och hantverk. |

Alla fem verktyg går att använda från början. Vid sex och femton frön ökar kapaciteten hos tången, flaskan, skopan och kondensatorn med en portion vardera. Den nya platsen ska fyllas vid en källa. Handbälgen tar alltid fri luft. Varken bälgens funktion eller möjligheten att bära flera verktyg kräver ett fynd.

Tabellen anger en föreslagen gräns för kroppens stridsstyrka i standardvärlden. Världens innehåll, upptäckter och befolkning har ingen motsvarande gräns. Skydd, tillfälliga hjärtan, lånad utrustning och resurskostnader mäts separat. En ny spelare med grundverktygen måste kunna utföra ett avgörande handgrepp i samtliga kärnmöten.

**Vad händer vid fynd 19?** Spelaren ser i en spegling hur vattenlinjen gick före The Still Accord. På samma höjd en dagsmarsch bort finns en dold landningshylla. På hemvägen kan spelaren rita in den, sälja en avskrift eller sätta upp ett märke åt andra. Vid fynd 20 kan belöningen i stället vara en sång som ett djur besvarar eller en gjutteknik. Nya områden behöver lokala samband som motiverar resan också efter kroppens sista förbättring.

**Trycket i The Underfold.** Pröva tre tydliga djupband. För varje band inåt kan ett ordinarie hjärta förseglas efter ett hörbart tryckskifte och en synlig varning. Behåll minst två hela hjärtans kapacitet. En spelare med fem Hearts och 87 i hälsa som går in i andra bandet har alltså högst 60 i hälsa. Den som bara har 9 kvar behåller sina 9. En tryckficka öppnar alla platser igen utan att automatiskt fylla dem. Borrowed Heart ger en separat tillfällig plats och tar aldrig bort förseglingen. Håll isär ljus och säkerhet. En Coldwick på en pil eller ett lysande frö gör en väg synlig för båda sidor. Bara en utmärkt tryckficka ger skydd enligt S-02. Testa också att slocknad lykta, inloggning och ett byte av lager inte förseglar samma plats två gånger.

**Migrering kräver beslut före kodändring.** Behåll tidigare totalt antal och vunna upptäckter. Beräkna härledda grundvärden vid inläsning av en kopia, dokumentera alla sänkta värden och låt ägaren återställa sin ursprungliga värld. Om äldre data bara innehåller ett totalvärde får inga specifika observationer eller titlar hittas på. Spelare ska kunna granska hur tidigare framsteg räknats. Se [AGANDE](AGANDE.md).

## P-02 · Utrustning, skolning och synlig skicklighet

**Två platser.** Kropp och hand kan blandas mellan alla fyra skolor. En tung kropp och en båge fungerar. När gruppen tar skydd kan personen lägga ned bågen och hämta en hammare. Redskap som hittas i miljön får bäras och användas direkt. Byte av utrustad rustning eller vapen kräver att spelaren kommit ur strid. Att ta fram ett annat verktyg med Tab fungerar även under strid. Allt som lagrats i världen, från en bunden sten till en brinnande bro, lever vidare vid bytet.

**Fördjupning.** I hembyarnas verkstäder kan spelaren pröva samtliga skolor på lånade redskap. Första valet är fritt. Ett senare byte av aktiv skolning tar i första provet 60 sekunder vid en bemannad arbetsbänk och två enheter av en lokal råvara. Avbryt före sista momentet utan kostnad. Bekräfta ny skolning och materialåtgång i samma varaktiga händelse. Lärda grepp finns kvar i journalen. Att återvända kräver ingen ny utbildningsserie.

| Skola | Första prov | Fördjupning i spel | Synligt tecken på erfarenhet |
|---|---|---|---|
| Ward | Vänd ett anfall bort från ett lastdjur. | Fånga två skilda riktningar genom att byta stödpunkt och lämna en öppning åt laget. | Ett repat sköldbeslag med nitar från verket där slaget togs. |
| Weaver | För ett moln över ett slocknat fält. | Överlämna en luftström mellan två spelare när en fysisk port stängs. | En stavring med två rörliga infattningar. |
| Windshot | Skär ett vajande band från marken. | Följ en kastvind, träffa en rörlig låssprint och landa med ork nog att hämta en annan spelare. | En delad fjäder och ett synligt knutband på koger eller spjut. |
| Steamer | Vänd en utspilld skopa till värme vid vadet. | Fördela en portion mellan två skydd, och undvik att förföljaren får del av molnet. | En skopa med delad pip och två olika emaljer. |

Fördjupningen får ge nya möjligheter med en användbar grundversion på lägre nivå. Kostnad och motdrag finns i [COMBAT](COMBAT.md). Ett moment som kräver två deltagare ska kunna delegeras vid ensamspel. En ny spelare får prova en roll i ett sällskap utan att ha genomfört skolans prov.

### Tre hantverksgrader

| Grad | Vägen dit | Handlingsvärde och pris |
|---|---|---|
| Plain | Lokalt trä och hemmets råvara. Låna en uppsättning på plats. | Pålitlig grundteknik, lätt att laga på vägen. |
| Fine | Behåll föremålets historia vid ombyggnad. Tillför en annan regions råvara. | Välj en inriktning, exempelvis längre rep med högre vikt eller kortare rep med snabbare omtag. |
| Deepforged | The Underfold levererar djupmaterial. Deltagande i en expedition, byteshandel eller köp kan ge tillgång. | Ett ytterligare sätt att använda verktyget med ett synligt villkor, exempelvis en böjlig sköldkant som fångar två snäva vinklar men tål mindre ramm. |

Recept, material och namngivna föremål hör hemma i [ITEMS](ITEMS.md). De tolv namngivna vapnen och föremålen har en jämförbar styrkebudget med övrigt kvalificerat hantverk. Varje särskild egenskap måste gå att bedöma i minst två situationer där olika val vinner. En namngiven hammare som alltid är det bästa svaret tränger ut både smeden och spelarens omdöme.

**Igenkänning på avstånd.** På torget ska en spelare kunna känna igen skolan i kroppens och redskapets silhuett, berättelsen i förvärvsmärket och den aktuella risken i våt metall eller spänd båge. I ett slag försvinner små dekorationer före en signal om ett laddat vapen. Se [ART_DIRECTION](ART_DIRECTION.md).

## P-03 · Vad en veteran får göra mot en ny spelare

I [strid.rs](../karna/src/strid.rs) jämförs redan beräknad styrka med en tolerans på fyra och den högre sidan får sin skada nedskalad. Efter en förändrad kurva får totalsumman av upptäckter aldrig användas som mått på stridsfarlighet. Mät aktuell kropp, utrustning och aktiva förstärkningar. Behåll högsta nyligen använda värde genom pågående strid för att förhindra att ett snabbt byte före träff ändrar bedömningen.

Följ [SOCIAL](SOCIAL.md) för skaderätt, skydd och märkning. Beräkna först möjligheten att angripa, sedan kombination och relativ styrka, sedan eventuell territoriell ändring. Kontrollera sist det verkliga utfallet. Ett helt friskt oskyldigt nybörjarmål på The Reach får inte dö av en enda direkt händelse från en veteran, även när kross, försvarsglapp och dominansbonus sammanfaller. Prova indirekt stöt, ramm och fall separat. Ett absolut skydd mot all terräng skulle ge fel incitament att hoppa från stup.

| Jämförelse | Önskat utslag | Om resultatet uteblir |
|---|---|---|
| Plain mot Deepforged, samma spelare och samma övningsmål i 60 s | Högst 20 % skillnad i ren skada med jämförbar mekanik och lika många träffar. | Sänk passiv skada och flytta värdet till villkorade handgrepp. |
| Ny deltagare jämte erfaren grupp i The Bellfoundry | En vagnsbroms, kylning eller reflex från nybörjaren ändrar mätbart förloppet. | Gör uppgiften åtkomlig med grundverktygen och flytta fysisk placering innan ny utrustning läggs till. |
| Veteran i regn mot en sämre utrustad skytt | Ledande metall har en påtaglig kostnad som kan förebyggas genom positionering. | Visa ledningsvägen bättre och pröva terrängen utan väder. |
| Två identiska kroppar med 18 respektive 180 fynd | Samma maximal hälsa, ork och skaderätt vid identisk utrustning och situation. | Sök efter indirekt styrka från samlarpoäng och gamla bonusar. |

Det angivna procenttalet är en första balanshypotes för jämförbara redskap inom en skola. Mät även överlevnad, kontroll, träffsäkerhet, tid till räddning och transport av last. En skopa och en hammare ska inte tvingas lösa samma uppgift lika fort.

## P-04 · Kvällen efter den första segern

En världsutandning öppnar en tidsrymd för återuppbyggnad och utforskning. I nästa cykel ligger hem, djur, skolning, kartkunskap, personliga saker och berättelser kvar. När faran återkommer ändras omständigheter, efterfrågan, väder och vägar. Alla nya vägar ska ha minst en synlig orsak på plats. Fysiskt förändrade byar ska kunna repareras. På en server som varit tom får en spelare inte återvända till en förstörd samling på grund av frånvaro.

| Spelaren vill … | Ett möjligt långsiktigt mål | Bevis i världen |
|---|---|---|
| utforska | Följ en gammal strandlinje från The High Drift till The Underfold. | Tre avtryck på samma lodlinje bildar en instruktion för att öppna ett slussverk. |
| förvalta ett djur | Uppfostra ett friskt dragdjur som klarar en tidigare omöjlig kurva med last. | Selen bär tillverkarens märke och den nya vägen kan läras ut. |
| leda ett sällskap | För fyra nya spelare genom The Last Lantern och få ut dem med obrunnen färdväg. | Lyktans glas bevarar ett mönster av träden som stod kvar. |
| pröva en raid på nytt | Frigör Orrek medan samtliga arbetsbryggor överlever. Nästa gång, låt de två nedersta gå för att rädda hela gjutformen. | Två olika verkstadsminnen och en förändrad väg till Old Kettle. |
| leva av handel | Få en karavan i hamn genom två folk som nyligen brutit ett avtal. | Lossningsplatsen visar den varutyp som åter blivit tillgänglig. |
| spela på egen hand | Rita en passage och följ en sällsynt varelses spår med egna redskap. | En fältanteckning om ett faktiskt observerat beteende låter spelaren förutsäga nästa spår. |

**Titlar kräver en berättelse.** *Keeper of the Wick* följer en obruten låga genom The Last Lantern. *Third Hand* ges för en räddad last där spelaren överlämnat ett lastbärande rep under drag. *The Unarmed Witness* hör till en avslutning i The Court of Hollow Kings där speglingarna gav upp vapnen. Kontrollera den underliggande händelsen. Närvaro, antal verktyg eller sista träff räcker aldrig. En titel ger varken ökad skada eller förtur i kö.

**Belöning med eget ansvar.** När flera räddar samma last får varje bidragande person ett eget berättelsebevis. En fysisk lastdel kan bara ha en ägare åt gången. Upprepade försök ska kunna ge nya vägar och vanliga material utan att ny valuta kan skapas genom att två vänner lämnar samma sak fram och tillbaka. Hantverksmärken följer föremålet vid handel. Titel och egen förstahandsobservation följer den som faktiskt deltog.

## P-05 · Godkännande med människor och sparade världar

1. Börja med en tom värld. Testa en helt ny spelare ensam och därefter en annan ny spelare i ett erfaret sällskap. Anteckna vilken konkret hjälp deltagaren gav, vem som lade märke till den och om spelaren själv förstod varför den fungerade.
2. Vid första besöket i Leth får deltagaren välja en förbipasserande och gissa varifrån ett synligt föremål kommer. Låt bäraren visa den faktiska händelsen. Om svaret alltid blir högre nivå saknas visuell berättelse.
3. Prova en cykel med frånkoppling precis vid belöning, två samtidiga kistor, en världsvila medan en raid pågår och en äldre kopia med många fynd. Ingen fysisk sak får dubbleras eller tyst försvinna. Ingen tidigare upptäckt ska återkrävas för att delta.
4. Fråga efter sista mötet vad spelaren själv vill göra nästa gång. Skriv ned två möjliga resor, varav en ska kunna påbörjas utan att invänta andra eller köpa något. Be spelaren återvända en annan dag och se vad hen faktiskt väljer.
5. Redovisa avbrott, återvändsgränder och sådant gruppen valde bort. Ett stort antal spelade timmar säger för lite om en enda dyr ingrediens tvingade alla att göra om samma lätta strid.
