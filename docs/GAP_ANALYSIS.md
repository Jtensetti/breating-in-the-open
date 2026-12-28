# Från fem skisser till spelprov

**Baslinje [7984034](https://github.com/Jtensetti/breating-in-the-open/tree/7984034950e216e371e2e41ffa3c25b79e1d4538)** · Statisk granskning av standardgrenen vid förgreningen. Etapp 1 ändrar design och tillför separata modellstudier. Inga nya mekaniker i klient eller server har godkänts. Läs [GOAL](GOAL.md) innan ett arbete markeras klart.

**Historisk baslinje.** Kolumnen Nuläge avser koden i den länkade versionen. Reglerna för att lagra element i lungorna och förbruka en gemensam kraftreserv hör till det äldre försöket. För etapp 2 gäller [verktyg, källor och mängder i C-01](COMBAT.md), även för datorstyrda deltagare. Bevara de fem ursprungliga bilagorna för jämförelse.

**Så läses tabellen.** Första två siffrorna anger bilaga, nästa tal rader i den uppladdade texten, med rubriken som rad 1. **Del** betyder att delar kan beläggas i kod. **Grund** betyder att en angränsande byggsten finns. **Öppet** betyder att jag inte funnit belägg för det efterfrågade utfallet. **Val** anger en avsiktlig skillnad. Alla rader saknar ännu mänskligt godkännande. Läs rader med flera krav var för sig vid prov.

## Källor och företräde

| Bilaga | Spår | Sakfråga |
|---|---|---|
| 01 | C, P | Rollfrihet, fyra särpräglade spelstilar, verktyg och motspel |
| 02 | S, W, L | Egna kulturer, fyrpartskrig, handelsbehov, klanens fysiska arbete |
| 03 | V, G, P | Sex löften, tre höjder, kombinationer och spärrar mot övermakt |
| 04 | C, M, S, D | Klättring, tamhet, skiftande lojalitet och den gemensamma kvällen |
| 05 | M, B, I | Allt som rör sig, grepp, drag, tillit, rodeo och sköldfärd |

Bilagorna identifieras längst ned. Exemplen från andra spel har omsatts till egna varelser, platser och handlingar. Senare beslut ersätter tidigare där de krockar. Förklaringar finns under *Medvetna avvägningar*. Namn- och bildönskemålen tillkom efter bilagorna.

## 01 · Förmågor som ändrar en annan spelares val

| Källa | Nuläge | Krav och prov som kan fälla designen |
|---|---|---|
| 01.03–11 | Del · [utrustning](../server/src/hjarta.rs#L412) kan bytas utanför strid | P-02. Växla skolning i en by med tid och material. Behåll upptäckter och använd lånade redskap före examen. |
| 01.13–18 | Del · [skydd, uppmärksamhet, parering](../karna/src/data.rs#L179-L197) | C-02. Locka en fiende, vinna ork med tajmat försvar och styra om anfallet. Missriktad reflex träffar något annat. |
| 01.19–24 | Grund · reserv och styrka | C-03, C-06. Överladda och kyl staven. Flytta en ledare med stålfäste under ett utbrott. Vrid en annan metallkropp med samma metod. |
| 01.25–30 | Grund · räckvidd och [äldre försök i luften](https://github.com/Jtensetti/breating-in-the-open/blob/7984034950e216e371e2e41ffa3c25b79e1d4538/server/src/sim.rs#L326-L337) | C-04. Båge, flerskott, svaga punkter, elementspetsar och lokalt fokus. En annan klient fortsätter sitt fall i vanlig tid. |
| 01.31–36 | Del · [ångans varaktighet](../server/src/sim.rs#L177-L187) | C-05. Sikta kastet i motvind, återställ ork, motverka temperatur och ge högst ett tillfälligt hjärta. Ett felkast kan hjälpa fel sida. |
| 01.37–45 | Grund · kort frysning | C-06. Spring Catch lagrar flera riktade stötar på ett föremål genom en fjädrande fånglina. Inget sådant grepp om en människa. Bryt en förvarnad attack eller returnera en projektil. |
| 01.46 | Öppet · drag i lös metall | C-06. Iron Current flyttar en tunna. Jämför tappbart föremål, blottad sköld, hölstrat vapen och en frivilligt lämnad last. |
| 01.47 | Del · [bärande is](../karna/src/kropp.rs#L349-L358) | C-06. Rime Lift höjer en flotte, spärrar ett skott, bär en person och kan brytas från sidan. |
| 01.48 | Grund · knuff och luft | C-06. Burst Pod ger förvarning, flyttbar laddning och flera materialutfall. Testa även låg råskada i duell. |
| 01.50–54 | Del · [utrustningsvärden](../karna/src/data.rs#L179-L201) | C-01, C-07. Två handlingar konkurrerar om den sista laddningen i kondensatorn. Tyngsta skydd leder en urladdning genom bäraren. |
| 01.56–57 | Del · första regionala raiden | D-07. Åtta personer kyler smältverket, ändrar lastfördelning och evakuerar arbetarna. Högre vapenskada får aldrig ensam lösa förloppet. |

## 02 · Från fyra färger till olika anledningar att samarbeta

| Källa | Nuläge | Krav och prov |
|---|---|---|
| 02.03–12 | Del · [fyra regioner](../karna/src/varld.rs#L18-L34) | S-01, L-03. Känn igen hem på arbete, material och lokal strid även utan färg eller namn. |
| 02.13–18 | Grund · metall och basdelar | S-01, S-06. Bygg en hållbar front, skydda handelsvägen och pröva samma anläggning under ett åskväder. |
| 02.19–24 | Grund · snabb förflyttning | S-01, C-08, I-04. Bakhåll och sabotage med tyst sele, förbjudet brygdrecept, höjd och terräng. En last avslöjar angriparna. |
| 02.25–30 | Del · glidning | W-06, C-04. Himlens led ger faktisk uthållighet, spaning och skjutvinkel. En väg under tak ger skydd. |
| 02.31–36 | Grund · vatten, råvaror, tung kropp | S-01, M-02. Prova gemensam bro, reglerad översvämning, ramning och kast från rörlig bärare. |
| 02.37–39 | Del · [4 av 5 och 15 %](../karna/src/samhalle.rs#L71-L72) samt [skada](../server/src/sim.rs#L887) | S-04. Kontrollera bonuseffekt och markering vid 3 → 4 → 5 → 3. [Nuvarande karta](../spel/skript/karta.gd#L24-L28) visar ägare utan separat övermaktsljus. |
| 02.40–41 | Del · [handel och rån](../server/src/hjarta.rs#L380-L392) | S-03–05. Frivilligt 20-minutersavtal, dubbla intressen och stöld som ändrar vägvillkor. Visa varför handel lönar sig. |
| 02.43–47 | Grund · [bas mot resurser](../server/src/hjarta.rs#L445-L451) | S-06. Köp tomt, granska fri passage, res tält och gryta, bind ett djur. Avbryt före debitering. |
| 02.48–49 | Del · [byggkostnad](../server/src/hjarta.rs#L454-L466) och [belägring](../karna/src/samhalle.rs#L113-L145) | S-05–06. Följ stock från yxhugg till grind. Belägra med motvikt, eld och lös metall. En stock som aldrig levererats får inte räknas. |
| 02.51–55 | Grund · samverkande system | G-04, D-07, S-05. Följ samma metall genom en reaktion, ett redskapsbyte, en raid för åtta och ett handelsavtal. Jämför med blockerad väg. |

## 03 · Sex löften, tre lager, fem gränser och ett bortval

| Källa | Nuläge | Krav och prov |
|---|---|---|
| 03.07–13 | Del · [utplacerade upptäckter](../server/src/innehall.rs#L13-L32) | V-01–03, W-12. En avstickare leder till nya mål, en oväntad lösning fungerar och fysisk förflyttning förändras av last och väder. |
| 03.14–18 | Grund · utrustning och [första segern](../server/src/hjarta.rs#L362-L374) | V-04–06, P-03–05. Återberätta en räddning, känna igen ett förvärv och välja mellan två verkliga mål efter cykeln. |
| 03.19–22 | Del · realtid och sikte | G-02, C-09. Ingen påtvingad rotation, pliktslakt, matpaus eller nivåmur. Prova samma resa med nybörjare och veteran. |
| 03.23–33 | Del · [elva öar](../karna/src/varld.rs#L38-L43) och höjdregler | W-02, W-08. Trygg återkomst, pussel och synliga händelser nedanför ön. Försök föra skada över lagergränsen. |
| 03.34–40 | Del · [zoner och styrka](../karna/src/strid.rs#L10-L43), [utbetalning](../server/src/hjarta.rs#L340-L353) | S-02, S-07. Märkt övergrepp ger begripligt jaktmål i hela världen. En medspelare kan inte tjäna på avtalade dödsfall. |
| 03.41–45 | Del · [inverterad höjd](../karna/src/varld.rs#L166-L170), [mörker](../server/src/sim.rs#L286-L299), djupmaterial | W-02, P-01, S-02. Sänk tillgängligt maxliv, öppna nytt ljus och återställ vid tryckficka. Kodens mörkerskada på aktuellt liv bevisar inte detta. |
| 03.46–53 | Del · [frysning och kross](../karna/src/kemi.rs#L119-L155) | C-07. Förbered, krossa och rädda. Jämför lätt och tung träff. I baslinjens frysta gren saknas kontroll av tyngd för multiplikatorn. |
| 03.58–60 | Del · mat, kort frysning, äldre sätt att avfyra | C-04, C-09. 3 s mat, 30 s mättnad, dubbelt pris för luftskott, högst 0,5 s kontroll, även i kedja. |
| 03.61–62 | Del · [ett motslag](../server/src/sim.rs#L402) | C-09, I-08. En följdattack förstärks. Dyr spets kräver en exponerad fog och raderar inget levande mål. |
| 03.63 och 04.13 | Val · inga motorfordon | V-03, M-05. Djur, linor, medar och fysisk transport. Inga flygande automatvapen eller motorcyklar. |

## 04 · En kväll med fyra vänner

| Källa | Nuläge | Krav och prov |
|---|---|---|
| 04.07–12 | Del · [stridsfaktor 0,55](../karna/src/kropp.rs#L148) | C-08. Regn, hopp, träff, väggskott, förlorat grepp och räddning. |
| 04.13–17 | Del · djur har olika egenskaper | M-04, M-06. Första vildhästen, rädsla, avel, sandens dragdjur och två till tre vallare. Testa underlag som gör valet dåligt. |
| 04.18–20 | Grund · [fem i närheten](../server/src/sim.rs#L457-L464), [timer](../server/src/sim.rs#L782) | M-03, M-05. Fem olika handlingar. Blacktide Courser kräver låg hälsa och kyld fog. Ingen äger den efter högst 180 s. |
| 04.22–29 | Del · [sex par](../karna/src/samhalle.rs#L6-L72), [menyn](../spel/skript/menyer.gd#L495-L504) | S-02–04. Gränser 33/67 i regler och 30/60 i klient måste förenas. Vid 65 råder i dag olika besked. Ett rån från 90 ger 84 och ingen omedelbar brytning i baslinjen. |
| 04.31–34 | Del · [mall 0](../karna/src/instans.rs#L16-L46) | D-02. Skydd, samtidiga pareringar och brända rankor. Mät var en missriktad stråle hamnar. |
| 04.35 | Del · rörliga väggar | D-03. Mekanisk påverkan och vägbyte även när sällskapet är delat. |
| 04.36 | Del · [vakter och larm](../server/src/sim.rs#L615-L640) | D-04. Mat, ljud, bjälkar och tio rörliga reservvakter. Larmet förändrar planlösningens risk. |
| 04.37 | Del · mörker | D-05. Överlämna ljus, släck det, hitta en annan väg och få tillbaka det. |
| 04.39–43 | Öppet som helhet | S-03, G-04, D-05. Blandad grupp, samtidiga bidrag, värdefullt byte och avtalsbrott vid återkomsten. Mät beslutet efter utgången. |
| 04.01–05, 31–33 | Del · [fyra mindre och fem större mallar](../karna/src/instans.rs#L16-L132), [delad sköldlogik](../server/src/sim.rs#L796-L817) | D-01–12. Fjorton mindre utflykter och sju raider i målbilden. Skilda framgångsvillkor och gruppförsök vid båda storlekar. |

**Teknisk spärr för utökningen.** [Sparformatet](../karna/src/proto.rs#L78) har plats för 16 markerade möten. Planen kräver 21. Testa också att en ny dungeon efter de fem gamla raiderna får rätt gruppstorlek, klassificering och belöning. Se [DUNGEONS](DUNGEONS.md) för prov med äldre sparfiler.

## 05 · Att faktiskt kunna pröva en idé

| Källa | Nuläge | Krav och prov |
|---|---|---|
| 05.01–10 | Del · [explicita arter](../karna/src/data.rs#L81-L104) | M-02–04, B-02. Bärighet, vägran i motlut, flykt, tackling, simning och grepp ska fungera utifrån kroppen. |
| 05.12–15 | Grund · passagerare och glidning | M-02–05. En vän balanserar och skjuter medan en annan rullar. Släde med tre medresenärer, sand, snö och frivilligt avhopp. |
| 05.17–21 | Grund · [spelare följer en kropp](../server/src/sim.rs#L259-L269) | M-05. Sovande jätte med greppunkt, fem lokala positioner på en vandrande rygg och bogsering bakom ett dykande djur. |
| 05.23–26 | Del · sköldfärd | M-05, I-03. Smältande sköldsula ger mätbar skillnad. Prova snö, sand, träff mot sköldmur och en fredad åskådare. |
| 05.28–35 | Del · [tämjd art sparas](../server/src/hjarta.rs#L323) | M-06–08. Individ, vissling och begränsat grepp. Tappa kontakten, falla, återfå individen efter omstart. Vild ritt får aldrig bli permanent. |

## Medvetna avvägningar

- **Skada och flygskytte.** Bilaga 03 beskriver dubbelt vid kross. C-07 prövar 2,5 från spelets befintliga regel och kräver en tung träff. Bilaga 01 ger tyngdlösa pilar i ett tidsfönster. C-04 begränsar den raka banan till de första 20 metrarna för att ge avlägsna mål motspel. En utmärkt medvindsled ger ytterligare fem meter enligt S-01.
- **Fyra folk.** Ursprungens stridssätt fördelas över egna kulturer, lokal infrastruktur och fri skolning. Ingen enda etnicitet har monopol på exempelvis smygande eller läkekonst.
- **Svek.** Den gemensamma kvällen kräver en politisk vändning. Lokal konflikt efter sigillbrott ersätter automatiskt världskrig efter varje rån. Skydd kvarstår tills gruppen faktiskt delas. Se S-03.
- **Full risk i djupet.** I målbilden blir främmande allierade utanför grupp giltiga mål där enligt S-02. Den [befintliga regeln](../karna/src/strid.rs#L25-L34) ger allierade skydd. Detta är ett ändringsförslag som kräver tydlig förvarning och nytt prov.
- **Rörlighet.** Små eller ovilliga kroppar kan vika sig, fly eller flytta ett lätt föremål i stället för en fullvuxen ryttare. Kontakt ska få följder. Ett osynligt artförbud underkänns.
- **Ägande.** Självständig drift, äldre världar och åtkomst till alla upplevelser offline står kvar. Om en ny regel kräver andra människor måste en fungerande följeslagarlösning också visas.
- **Tillkomna krav.** W-08–12 och T-01–05 ersätter den ändliga geografin som mål. A-01–07 gäller förlagor och modeller. N-01–04 styr alla nya namn. B-01–06 samt I-01–08 gör fältstudier och material till ett eget yrkesspår.

## Källnycklar

SHA-256 för inskickade original. De fem texterna återges som granskningsbara krav ovan. Originalfilerna med externa figurer, namn och skisser följer inte med speldistributionen.

| Bilaga | SHA-256 |
|---|---|
| 01 | `8f1b05a235bc46a07df2b977d77b53527293de53e1921518ada87441dde011c6` |
| 02 | `551382fb284b4b600dc8201fda77c73865863f2065a421101bdf0f2ee015f606` |
| 03 | `2d025da284672e33b0dede13ec39b7c9fc6a23ee5f1ddc4aaaa86b5b5d8d1acb` |
| 04 | `334e33bee07c7473b6726559974fe09f8355e5c9fc1399943962927d0c83820b` |
| 05 | `62e66fd999c3d8d512323cc62d9e40159ea48268e5d2c33c0ac481da49221640` |

## Etapp 1.5 · vad som fortfarande behöver bevisas

[EC-01–14](EXPERIENCE_CONTRACTS.md) förbinder bilder och manus med de tidigare kraven. Samtliga luckor ovan behåller sin status tills ett versionsbundet spelprov säger annat. Planen för Windows, Linux, macOS och Steam tillkommer i [T-06](TEKNIK.md#t-06). Godots exportval, avsaknaden av en Mac-konfiguration och den separata lokala servern måste granskas tillsammans. Skilj i rapporten mellan filkontroll, startprov och verklig spelning.
