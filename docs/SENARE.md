# Mål 2 · Steam och hosting

Distribution och officiell drift följer efter mål 1. Plattformsarbetet för en egen, fristående värld börjar redan i [T-06](TEKNIK.md#t-06). Behåll [ägandelöftena](AGANDE.md) på alla system. Utgå från en fryst, spelad och versionsmärkt leverans. Det här dokumentet innebär inget butikssläpp.

## Från en privat värld till en testgren på Steam

1. Kontrollera arbetstitel, rättigheter och licenser. Hantera partnerkonto, skatt, avgift, butikssida, innehållsdeklaration och aktuell information om AI-stött material. Gå igenom [CREDITS](../CREDITS.md). Visa verkliga spelbilder som spelbilder. Kontrollera aktuella datum och villkor i partnerkontot innan ett släpp utlovas.
2. Förbered en separat leverans per system för Windows, Linux och macOS. Knyt startalternativen till rätt klient. Håll servern i samma version och leverans. En butikskoppling får erbjuda en inbjudan till en vän. Om kopplingen saknas fungerar fortfarande lokalt spel och direktanslutning.
3. Bygg på en ren kopia. Kontrollera att nycklar, personliga världar, loggar, mellanprodukter och designreferenser utanför spelet stannar utanför innehållet. Använd först förhandskontroll enligt [SteamPipe](https://partner.steamgames.com/doc/sdk/uploading) och sedan en avgränsad testgren med behöriga testare. Ingen automatisk publicering till den ordinarie grenen.
4. Kör hela T-06 på installation från Steam, direktstart ur en tillåten egen kopia, offline och med en ren maskin utan Steam. Upprepa med uppgradering, misslyckad hämtning och återgång på sparfilskopia. Testa också Steam Deck med dess verkliga handkontroll, skärm och viloläge. Redovisa native Linux och eventuell kompatibilitetsväg separat.
5. Granska alla sju löften, inklusive en övad nedstängning med en fungerande världsfil utan personuppgifter. Låt utomstående återstarta den levererade servern. Håll äldre versioner, migreringsanvisningar och en känd fungerande återgång tillgängliga.

## Officiell värld

- Mät kapacitet och kostnad för drift, säkerhetskopiering och återställning. Hantera transportskydd enligt [BESLUT](BESLUT.md), driftskydd, moderering och dataskydd innan en officiell värld öppnas.
- Besluta hur den officiella världen finansieras och när källkoden öppnas. Bevara alternativet att själv vara värd.
- Speltesta med riktiga människor i växande skala. Ta med alla tre systemen, Steam Deck och blandade grupper. Dokumentera avhopp, misslyckanden och fortsatt åtkomst när butiken eller värden är otillgänglig.

## Etapp 4 · korta filmsekvenser

Jonatans förslag den 28 december 2026. Håll sekvenserna få och möjliga att lämna. Utvärdera [ComfyUI](https://github.com/comfy-org/comfyui) för visuella arbetsflöden och [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5) för originalmusik. Pröva först vilka ögonblick som verkligen vinner på ett kamerabyte. Kontrollera rättigheter och resursbehov innan vi väljer modeller. En spelare som hoppar över ska få samma tillstånd och samma handlingsutrymme som den som tittar. Ingen av tjänsterna får krävas för att spela.

## Etapp 4 · reflektioner, ljus och läsbarhet

På förslag den 28 december 2026 väljer vi tre jämförelser i motorn.

* Prova plana reflektioner på Leths vattenspeglar och på det lugna vattnet vid Kite's End. Avgränsa den extra kamerans räckvidd. Mät även vad en spelare som tittar längs vattenytan ser.
* Prova bloom på glödande brons, ugnsöppningar och schaktens lampor. Läs av handtag och varningar i motljus. Undanta gränssnittet från effekten.
* Prova volymetriskt ljus där sol når ångan i The Bellfoundry och där schaktet släpper in ljus i The Flour Vault. Bevara sikten mot nästa säkra yta.

Jämför identiska spelvyer i rörelse med effekterna av och på. Mät median, 95:e percentil och minne på varje målplattform och granska kantfel. Kraven gäller även när ett grafikkort saknar stöd för en effekt. Försöken är öppna. Procedurplacering med MultiMesh, materialens egenljus, ljuskällor, väder och dygnsljus hör redan hemma i etapp 2.
