# Mål 1 · Bygg spelet

Bygg MMORPG:et Breathing in the Open så att det går att spela från början till slut, ensam och tillsammans. Följ docs/SPELET.md och docs/TEKNIK.md. Använd router-skillen och de skills den pekar på.

Världen är delad, öppen och har ingen fast övre gräns för antalet spelare. 5 och 8–16 är gruppstorlekar i dungeons och raider, aldrig ett tak för världen.

**Plattformar.** Windows, Linux och macOS ska kunna köra samma spel, lokalt och via Steam. Mål 1 omfattar fristående bygge och offlineprov på varje system. Mål 2 omfattar Steamleverans, butikssida, drift av en officiell värld och betalning enligt [SENARE](SENARE.md). Bygg inget som hindrar löftena i docs/AGANDE.md: spelet ska gå att köra utan nät, Steam och konto, med servern på spelarens egen dator.

Se [delmål och prov för etapp 2, 3 och 4](ETAPPER.md).

## Vad etapp 1 levererar

[Visionen](VISION.md), [speldesignen](SPELET.md), [fältproven](GAP_ANALYSIS.md) och [modellstudien](../design/veyr-study/) är underlag för bygget. Etapp 1 täcker hela målbilden. Den ger inga nya godkända spelprov. Mål 1 omfattar även den färdiga spelbara världen. Mål 2 gäller distribution och drift.

**Etapp 1.5** binder situationer, bilder, ljud och rörelser till [14 motprov](EXPERIENCE_CONTRACTS.md). Första försöket ska gå att lämna mitt i. Antal dokument, illustrationer och modeller räknas aldrig som spelprov.

**Etapp 2 börjar med en sammanhängande resa.** Följ G-07 från Kite's End via Old Kettle och The Bellfoundry till Mount Orrek. Bygg avstickaren till Leth och ett provschakt med motsvarigheter ovanför och nedanför färdvägen. Pröva terrängens räckvidd långt bort parallellt. Bevara resultat från nuvarande version som jämförelse. Börja med den första ännu oprövade förutsättningen i ordningen nedan. En redan fungerande del ska kunna klara sitt gamla prov även efter utbyggnad.

## Ordning

Pusha, visa skärmbilder och redovisa läget efter varje steg.

1. **Kärnan.** Rörelse, klättring, glidning, världens andning, verktyg, kemi och strid i ett litet område. Bevara lösningen på importkraschen i TEKNIK.md. Gå vidare när det är roligt att bara leka med systemet. Bygg en version som jag kan prova.
2. **Skalningen.** Celler, cellbyte, lagring och robotspelare. Fungerar det inte: stanna och säg det.
3. **En hel region** i slutlig kvalitet: hemby, folk, dungeon, raid, riddjur och hemligheter.
4. **Hela världen.** Fyra hemländer, The Common, tolv yttre landskap, fyra hav och fortsatt färd enligt W-11. The High Drift, The Reach, The Underfold, The First Breath och världens cykel.
5. **MMO-systemen.** Falangmätare, krig om Windspires, PvP-skydd, märkning, karavaner, handel, klaner, klanbaser, belägring och chatt.
6. **Finish.** Ljud, musik, menyer, svenska och engelska, handkontroll, tillgänglighet och prestanda.

## Tekniska krav A–J

Samtliga gamla gränsvärden gäller. Vid ändrade namn eller nya områden utökas täckningen. Kontrollera vad skriptet faktiskt kör på den prövade versionen.

`tools/verify.sh` körs från en ren klon, avslutas med kod 0 och skriver PASS i konversationen för varje punkt:

- **A.** Alla tester går igenom, inklusive varje kemiregel för spelare, folk, djur och fiender.
- **B.** En automatisk genomspelning med riktiga inmatningar går från ny karaktär till att The First Breath befrias, ensam och utan nät.
- **C.** Ingen kod, inget protokoll och ingen data sätter ett tak för världens befolkning.
- **D.** Minst 1 000 robotar rör sig, slåss och handlar i en värld fördelad på flera processer, och minst 200 i samma strid, utan att servern halkar efter. Redovisa kapacitet för 1, 2 och 4 processer och vad som tar slut först. Siffrorna är lägsta nivå, inte tak.
- **E.** Robotar korsar cellgränser under strid och handel medan processer dödas. Inget föremål försvinner eller dubbleras.
- **F.** Varje dungeon klaras av 5 och varje raid av 8 och 16, med 100 ms fördröjning och 2 % paketförlust.
- **G.** Varje MMO-system i steg 5 har tester, även för försök att utnyttja det.
- **H.** Manipulerade klienter kan inte teleportera, skapa föremål eller ge otillåten skada.
- **I.** All text finns på två språk. Tangentbord, mus och handkontroll fungerar och kan ställas om.
- **J.** Klient och server byggs för Windows och Linux. Linuxbyggena startas och spelas här. Utöka med klient och medföljande server för macOS. Rapportera separat start, lokal spelning utan nät och återläsning på varje faktiskt provad plattform enligt [T-06](TEKNIK.md#t-06). Behåll ursprungligt J-resultat och redovisa utökningen öppet tills verifieringen täcker den.

Visa dessutom skärmbilder från varje region, The High Drift, The Underfold, varje raid, ett stort slag, en klanbas och menyn. Granska dem och rätta det som ser trasigt eller tomt ut.

## Spelprov K–Q

För slutgodkännande krävs både A–J och nedanstående observationer. Skriptet ovan kan inte ge K–Q godkänt. Pröva först i ett område och upprepa där en ny region, ett nytt material eller en ny typ av möte ändrar förutsättningarna. Antalen nedan är minsta första urval för att upptäcka fel. Redovisa varje försök.

| Prov | Situation och minsta underlag | Det som måste gå att se |
|---|---|---|
| K · V-01 | Fem förstagångsspelare, tio minuter var, utan muntlig ledning eller målmarkörer. Fortsätt med en fri kväll på upp till tre timmar. | Minst fyra väljer en egen avstickare och kan därifrån visa två nya mål. Fråga efter vad de såg, vad de valde bort och hur de skulle hitta hem. Anteckna även när de slutar frivilligt. |
| L · V-02, V-03 | Två grupper med olika verktyg vid samma hinder. En tredje tar med ett främmande föremål. Växla vind, regn och last. | Skilda lösningar uppstår genom samma fysik. Det främmande föremålet fungerar där materialet tillåter det. Spelarna förutser en följd, förlorar grepp och kan avbryta eller rädda färden. Kontrollera även C-06–09. |
| M · V-04 | Fem människor i The Bellfoundry och runt en Bellowram. Upprepa med fyra passiva deltagare, sedan ensam med följeslagare. Motsvarande försök med åtta och sexton i The Crucible of Kharoven. | Två deltagare kan oberoende beskriva en annans avgörande handling. Fem närvarande kroppar räcker aldrig för tämjningen. Två olika arbetsfördelningar fungerar. Följeslagare tar synliga order, kan misslyckas och behöver samma resurser. |
| N · V-05, V-06 | Följ en ny och en erfaren spelare genom P-05, över en cykelvändning och vid återkomst. Prova gammal sparfil och avstängd nätanslutning. | En utomstående läser en sak från dess utseende. Nykomlingen påverkar resan. Båda kan välja två verkliga mål efteråt, minst ett omedelbart på egen hand. Bekräfta med deras nästa val. |
| O · S-02–08 | Pröva alla sex folkpar vid 32, 33, 65, 66 och 67 samt precis intill gränserna. Följ en last, ett brutet avtal, ett skifte från tre till fyra Windspires och en belägring. | Karta, sikte, följeslagare, träff och utbetalning ger samma besked. Färdas med gårdagens fiende genom ett svek. En fredad deltagare kan gå därifrån. En koalition kan förlora sin bonus mitt i slaget. |
| P · W-12, T-01–05 | Hela resmatrisen, inklusive tre oberoende grupper utanför känd kust, båda tecken på koordinaterna och byte av process, version och lager. | Terräng, last, upptäckter och ändrade broar håller ihop. Människor skiljer orter på arbete, vägval och spår. Rapportera längst prövad färd och första tekniska eller upplevelsemässiga gräns. |
| Q · A-07 | I spelets kamera, med riktiga bilder på varje kvalitetsnivå. Prova 10, 40 och 120 m, enskilt och bland 200 stridande. | I minst nio av tio försök känns redskap, hotriktning och säker yta igen inom två sekunder. Blanda in falska larm. Redovisa bildtid, maskin, styrsätt och vad som försvann med lägre detaljgrad. |

### Protokoll för nästa bygge

| Version, maskin och världsfrö | Krav-ID och plats | Människor, robotar, följeslagare | Vad ändrades mellan försöken? | Vad hände och vad sa spelaren? | Bild, logg, avvikelse och nästa försök |
|---|---|---|---|---|---|
| Fyll i för varje körning | K–Q och motsvarande detaljkrav | Antal per sort och tidigare erfarenhet | En ändring i taget | Spara även avbrott och oväntade lösningar | Skilj på godkänt, underkänt och ej prövat |

En ändring som tar bort ett löfte måste synas i [BESLUT](BESLUT.md), med tidigare formulering, motivering, förlust och nytt jämförande prov. Bevara det ursprungliga utfallet. Prioritera att rätta spelet. Om en ny mekanik motsäger ett tidigare krav ska konflikten redovisas öppet för beslut. Uppdatera [GAP_ANALYSIS](GAP_ANALYSIS.md) med versionsbundet belägg. Ett lyckat prov får bara stänga det krav som faktiskt prövades.

## Regler

- Inget kopieras från Zelda, WoW eller andra spel. Källa och licens för allt innehåll står i CREDITS.md.
- Ändra aldrig test eller krav för att få PASS. Går ett krav inte: säg det och varför.
- Skilj på robotar och människor, och på uppmätt och uppskattat. Påstå inte att något är testat på Windows, handkontroll eller riktigt grafikkort om det inte är det.
- Kör oberoende tester samtidigt så att kontrollen går fort, utan att hoppa över något.
- Fråga bara vid beslut som är svåra att ändra. Skriv övriga i docs/BESLUT.md.
