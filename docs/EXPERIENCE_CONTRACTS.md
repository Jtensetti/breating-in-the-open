# Från en bild till ett spelprov

**Arbetsbord för Claude Code, Codex och människor.** Välj en rad nedan. Läs källkraven, spela in nuläget och skriv ned vad som skulle få er att överge den tänkta lösningen. Arbeta med den minsta del av världen som kan ge ett ärligt svar. Bevara både det gamla och det nya försöket.

Utgångspunkten är [etapp 1](https://github.com/Jtensetti/breating-in-the-open/tree/77614b426f323aeb18256d300deabe881ed91672). Etapp 1.5 tillför exempel på vad spelare ska kunna uppleva. Samtliga EC-prov börjar som **ej prövade i spelet**. [GAP_ANALYSIS](GAP_ANALYSIS.md) skiljer äldre kod från önskade resultat. [GOAL](GOAL.md) behåller de tekniska kraven A–J och de mänskliga proven K–Q. Ingen återgivning av en bild kan ensam uppfylla ett av dem.

## Åtta ingångar

| Fråga under ett bygge | Slå upp | Ta med tillbaka till koden |
|---|---|---|
| Vad vet grannen, och varför går hon? | [NARRATIVE_BIBLE](NARRATIVE_BIBLE.md) · NB-01–10 | En önskan, ett vittne och gränsen för vad vittnet kan veta. |
| Vad kan hon säga om någon hinner före? | [SCREENPLAY](SCREENPLAY.md) · SC-01–18 | Villkor för varje replik, dess två språk, avbrott och tyst alternativ. |
| Vilken rörelse ska ögat hitta? | [STORYBOARD](STORYBOARD.md) · A1–R4 | Ett förhållande mellan kroppar, ett vägval och ett försök med motsatt utfall. |
| Vad gör man om en timme eller efter en hel cykel? | [PLAYER_JOURNEY](PLAYER_JOURNEY.md) · PJ-01–06 | En egen anledning att gå någonstans och ett skäl att vilja komma tillbaka. |
| Hur syns det som redan har hänt? | [ENVIRONMENTAL_STORYTELLING](ENVIRONMENTAL_STORYTELLING.md) · ES-01–16 | En fysisk följd, vem som får se den och hur den ändras eller försvinner. |
| Hur kan jag titta åt fel håll och ändå spela? | [CINEMATOGRAPHY](CINEMATOGRAPHY.md) · CAM-01–05 | Fri blick, kamerakollision, avståndsprov och ett läge med reducerad rörelse. |
| Vad hörs genom golvet? | [SOUND_DIRECTION](SOUND_DIRECTION.md) · SD-01–06 | En ljudkälla i världen, ett verkligt avbrott och ett likvärdigt tecken i bild. |
| Hur upptäcker vi att vi byggt fel? | [EXPERIENCE_CONTRACTS](EXPERIENCE_CONTRACTS.md) · EC-01–14 | Ett motprov, ett fall där ingen ingriper och ett mänskligt omdöme med belägg. |

**Vid konflikt.** Bevara [ägandelöftena](AGANDE.md), [visionen](VISION.md), krav i [SPELET](SPELET.md) och de uppmätta gränserna i [GOAL](GOAL.md). Följ [BESLUT](BESLUT.md) vid dokumenterade skillnader mot originalskisserna. Använd detaljreglerna för strid, värld, djur och relationer. När reglerna ger ett annat utfall än en replik eller målning, visa det verkliga utfallet och ändra repliken eller beskrivningen. När två krav krockar, dokumentera förlusten och pröva båda i samma situation. Inga dolda dispensregler för en viss scen.

## Ett första arbete som ryms i en kodgranskning

**Uppdrag** · G-02, V-01–03, SC-03, B4, ES-02, SD-02, EC-02. Ställ en klocka där någon kan gå förbi. Börja med en lös kläpp och ett fäste. Skapa varken uppdragssteg eller veteranundantag. Lägg fram ett rep, en skopa, ett hinder och ett föremål vars sort klockan aldrig sett förut.

1. Kör med samma vind och olika massa. Notera var kropparna tar i och om slaget faktiskt går fram. Kontrollera om spelaren kan lyssna på det svagare svaret under ön utan att först använda klockan.
2. Kör med samma massa och olika vind. Låt en annan spelare blockera kläppen. Varken ljud eller segertecken för ett genomfört slag får förekomma när de två ytorna aldrig möts.
3. Byt ut spelaren vid repet mot en annan, lämna området under svängningen och kom tillbaka. Låt en person logga in mitt i förloppet. Återställ inte området för att upprepa den första upptäckten.
4. Filma en lösning underifrån och en från stigen. Vänd kameran bort före kontakten i ett tredje försök. Granska en gång utan ljud och en gång utan gränssnitt. Fråga vad deltagarna tror att vinden tog tag i.
5. Behåll försöket där klockan aldrig slog. Om ingen då fann det värt att fortsätta, pröva att flytta en siktlinje, en källa eller ett spår. Att låsa stigen tills klockan ringer skulle ta bort själva provet.

### Vem bestämmer vad?

| Befintlig ingång att undersöka | Ansvar vid utbyggnad | Vanligt fel att fånga |
|---|---|---|
| [kropp.rs](../karna/src/kropp.rs), [kemi.rs](../karna/src/kemi.rs), [data.rs](../karna/src/data.rs) | Samma kroppar och material ska fungera i andra rum. Beskriv yta, stöd, impuls, fukt, värme och ledning med återanvändbara egenskaper. | Skopan fungerar bara om dess namn finns i ett manus. |
| [sim.rs](../server/src/sim.rs), [strid.rs](../karna/src/strid.rs), [samhalle.rs](../karna/src/samhalle.rs) | Godkänn en avsikt, pröva rätt till påverkan genom hela kedjan och avgör faktisk följd på ägande process. | Ett fredat slag blir tillåtet när det går via ett stenblock. |
| [varld.rs](../karna/src/varld.rs), [innehall.rs](../server/src/innehall.rs), [instans.rs](../karna/src/instans.rs) | Placering, ankare, versionerade terrängadresser, rum och villkor för bestående förändring. | Ett lager tar emot en hel brand från ett annat bara för att kartpunkten sammanfaller. |
| [hjarta.rs](../server/src/hjarta.rs) | Ägare, transaktion, kvarvarande tillstånd, separat världsföljd och personligt bevis. | Dubbla kvitton för samma last vid återanslutning. |
| [lib.rs](../klient/src/lib.rs), [modeller.rs](../klient/src/modeller.rs), [huvud.gd](../spel/skript/huvud.gd) | Spelarens avsikt, grepp, blick, förutsägelse och synlig kontakt. Kontrollera vad klienten redan återanvänder innan ni byter modeller. | En animation tilldelar en belöning när handen når sin sista bildruta. |
| [ljud.gd](../spel/skript/ljud.gd), [karta.gd](../spel/skript/karta.gd), [menyer.gd](../spel/skript/menyer.gd) | Visa tillåten information med samma versionsbesked i röst, text, karta och sikte. | En osedd last visas på kartan när någon annan upptäckte den. |

### Verktyg genom hela resan

Använd [C-01](COMBAT.md) och [P-01](PROGRESSION.md) i alla försök. Spela också med en följeslagare och en robot som styrs genom vanliga inmatningar. Byt ut den som släcker en brand mot en invånare. Visa källan, verktygets innehåll före och efter och platsen för träffen. En figur som får vatten utan att ha hämtat det skulle underkänna samma lösning för en människa.

1. Börja med tomma händer. Försök använda ett verktyg och hämta material i fri luft. Välj handbälgen. Jämför samma pumpslag nära klockan, långt därifrån och under ett hopp. Underkänn dold hjälp som ger ett extra hopp eller ett ljud utan slag.
2. Fyll flaskan i bäcken och tången vid elden. Byt utrustning, lämna området och återvänd. Kontrollera att tångens glöd lyser när den tas fram i mörker. Använd sista glöden. Pröva med full flaska vid en liten våt fläck, sedan med två tomma flaskor och samma fläck. Högst en portion går att ta.
3. Prova snö och åskväxt. Missa ett skott och försök sedan fylla flaskan med ånga. Underkänn om en miss återställer innehållet, om ånga blir vatten utan kondensering eller om ett verktygs innehåll hamnar i ett annat.
4. Filma händer och träffytor i båda klienterna. Stäng av ljud och råd, byt knappar, pröva svenska och engelska. Låt en åskådare förklara vad som gick att förutse utan en fast rad av knappar på skärmen.

**Förslag till spårning i ett lokalt prov.** Anteckna världsfrö, versionsnummer, tick, objektets stabila identitet, orsak, tidigare tillstånd, berörd yta, beslut om skydd, följd, synligt tecken och första tid då deltagaren kunde reagera. Använd provpersonernas roller i rapporten. Respektera frivilligheten i AGANDE. En repliks nummer är en hänvisning för den som läser rapporten. Servern ska kunna lösa allt detta även om manusfilen raderas.

## Motprov för hela resan

Kör den första sträckan i ordningen i [G-07](GAME_DESIGN.md). Resterande rader går att prova när motsvarande system är redo. Kör från en sparad värld före försöket, ändra en sak i taget och jämför med en separat värld där ingen spelare ingrep.

| Prov och belägg | Gör först | Försök sedan förstöra antagandet | Underkänn när |
|---|---|---|---|
| **EC-01** · A1–A4, SC-01, K | Ny person i en levande värld. Låt henne gå utan ledning. Filma första egna vägvalet. | Hoppa över vid första ljudet. Prova natt, reducerad rörelse och upptagen stig. | Tid, inventarium eller åtkomst skiljer sig efter överhopp. Någon annans kropp flyttas för inledningen. |
| **EC-02** · B1–B4, SC-02–03, K–L | Flytta en vit sten. Gå därifrån, låt djuret ordna vad det kan och prova kläppen med ett främmande föremål. | Tom bäck, blockerad kläpp, avkapad lina, vindstilla. Gå under ön utan att röra något. | Djuret duplicerar en sten. En borttagen kläpp slår. Nedre vägen kräver ett avslutat samtal. |
| **EC-03** · C, D, SC-04–05, A, L | Följ varm luft mot Old Kettle med last. Jämför landningen med en färja. Följ mjölet till luftdraget. | Regn på bränslet, sidvind, våt säck, redan lagad vagn. Släck med vattenflaskan och styr ångan mot en fiende med bälgen. Testa isskopan på väta och kondensatorn mot metall. | Resan får samma bana oavsett kropp och väder. Ångan väljer lag. Skyddad kropp tar fientlig kedjeskada. |
| **EC-04** · I, SC-12, M | Fem olika aktiva bidrag enligt M-03. Pröva avstigning, återkallelse, stöd och tangentfart vid avhopp. | Fyra passiva. Två lösningar per uppgift. Avbrott vid cellbyte. Ersätt fyra med följeslagare som kan släppa greppet. | Närhet räcker för tillit. Ett tappat grepp ignoreras eller två individer skapas vid delad seger. |
| **EC-05** · K1–4, SC-06, 08, 12, 10, F, M | Skydda två i gjuteriet, lyft en passagerare med huset, flytta ett burdjur och för en brinnande veke genom skogen. | Utan Ward, med brusten lina, med fullt larm, med släckt veke. Kör alla fyra med fem, sedan ensam med följe. | Spelet kräver en viss roll, trollar ut fångar eller lämnar ingen väg efter ett känt misslyckande. |
| **EC-06** · L, SC-07, F, M | Spela alla fyra faser med åtta och sexton. Jämför vattenväg och arbetarnas väg efter öppnat drag. | För tidig kylning, förlorad sköld, sprucken klocka. Öka skadan i en provkopia med blockerad luftkanal. | Skada ensam frigör pelaren. Den lokala återställningen ger nytt permanent byte. |
| **EC-07** · E–G, M1–3, SC-08–13, F, N | Identifiera en stol, ett par vantar och ett spår av en kalv. Följ de verkliga följderna från ett ändrat ankare, en speglad rörelse och ett öppet vad. | Kom sent till ny skugga. Lägg ifrån dig vapnet. Led flocken från marken. Byt ordning på pelarna. | En lösning kräver en bestämd regional ordning, ett enda vapen eller flygning. Ett vittne vet något det aldrig sett. |
| **EC-08** · J, SC-14, E, G, O | Följ en last med Road Oath från fredad kaj till oskyddad väg. Jämför hel leverans och avsiktligt sigillbrott med bekräftat ägarbyte. | Vådaskott, bruten hjulaxel och återspelad leverans. Byt folkpar, prova 30 s reträtt och intern gruppfrid. Gå från tre till fyra Windspires och tillbaka. | Trasigt vax ensamt utlöser krig. Kartan och träffens beslut skiljer sig. Grundrelationen 65 behandlas som Allied. |
| **EC-09** · M4, N, SC-15, E, P | Följ lodet från en ö genom en namngiven passage. Pröva skyddsbesked, avhopp och maxliv i tryckfickan. | Flytta origo under nedfärden. Bryt länken, byt process och tänd bara en lykta. Prova samma kartpunkt i ett stängt schakt. | Ljus fyller hälsa. En impuls sker två gånger. En händelse går genom ett tätt golv eller låser någon nere. |
| **EC-10** · O, SC-16, B, F, M | Belasta stödet, bestig, lossa fyra olika band och skapa fri luftväg. Pröva ett samordnat slag med handbälgarna och en förberedd tryckkammare. | Avbryt efter två band. Låt två grupper slutföra med kort mellanrum och en tredje person bevittna följden i ett annat lager. | Kolossen måste dö. Lösa band återställs i samma försök. En andra grupp förlänger cykeln eller mister sin egen prestation. |
| **EC-11** · P, SC-17–18, B, N | Följ världsvilan och The Hush med en ny och en erfaren person. Återvänd till en gammal samling, ett djur och en känd led. | Stäng den egna världen mitt i vilan. Starta utan nät. Låt en ny deltagare få festen som sitt första minne. | Lokal avstängning förbrukar vilan. Hem eller kunskap raderas. Det enda skälet att återkomma är ett kalenderbundet föremål. |
| **EC-12** · Q, ES-15, W-11–12, P | Tre oberoende grupper passerar en känd kust, båda koordinattecknen och en lagerförbindelse. Ändra en bro. | Anländ i motsatt ordning med tom cache. Byt process, starta om, migrera kopia och följ lasten tillbaka. | Ny karta flyttar hamnen. Ingen kan skilja två resor åt utan kartnamn. Redovisa längst nådda adress och första upprepning. |
| **EC-13** · H, R, I, Q i GOAL | Prova redskap, risk och säker yta från 10, 40 och 120 m i spelets kamera. Jämför båda språken och en verklig handkontroll. | Byt kropp, lån, väder och kvalitet. Upprepa mitt bland 200 stridande, med dämpat blinkande, utan ljud och med falska larm. | Namnskylt eller färg är enda ledtråden. Ett litet porträtt döljer räckvidd. Behåll kravet nio av tio inom två sekunder. |
| **EC-14** · J i GOAL, T-06, AGANDE 1–7 | Starta ren leverans på varje plattform. Spela privat, lagra, återställ, bjud in över lokalt nät och överför en karaktär mellan egna världar. | Koppla ned nätet. Starta utan Steam installerat. Testa uppdatering och återgång på kopia. Upprepa via Steam när testbygge finns. | Butik krävs för lokalt spel, servern saknas, sparning hamnar i installationskatalogen eller paketkontroll räknas som genomspelning. |

### Sätt punkt för ett arbetsmoment

Lämna en kort rapport med revision, berörda krav, exakt startläge, avsiktliga skillnader, faktisk följd, vad en spelare uppfattade och vad som återstår. Länka råspel, logg och jämförbara bilder för de försök som körts. Använd **ej prövat**, **underkänt** eller **godkänt** per del. En vacker bild och en korrekt simulation kan fortfarande ge ett dåligt spelprov. Bevara överraskningen som spelaren hittade själv.
