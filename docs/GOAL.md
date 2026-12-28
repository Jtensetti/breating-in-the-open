Bygg klart MMORPG:et Andrum till en utgåva 1.0 som är redo att lämnas in till Steam. Följ docs/SPELET.md (design), docs/AGANDE.md (krav) och docs/TEKNIK.md. Använd router-skillen och de skills den pekar på.

Världen är delad, öppen och har ingen fast övre gräns för antalet spelare. 5 och 8–16 är gruppstorlekar i dungeons och raider, aldrig ett tak för världen.

Arbeta i denna ordning. Pusha och redovisa läget efter varje steg:
1. Kärnan: rörelse, klättring, glidning, andning och kemi i ett litet område. Lös importkraschen i TEKNIK.md. Fortsätt när systemet är roligt i sig.
2. Skalningen: celler, cellbyte, intressehantering, lagring och robotspelare. Görs före innehållet. Fungerar den inte: stanna och säg det.
3. En hel region i slutlig kvalitet: hemby, folk, dungeon, raid, riddjur, hemligheter.
4. Hela världen: fyra regioner, himlen, Underlandet, Urandan och världens cykel.
5. MMO-systemen: falangmätare, krig om andpelare, PvP-skydd, märkning, karavaner, handel, klaner, klanbaser, belägring, chatt, moderering.
6. Ljud, menyer, svenska och engelska, handkontroll, tillgänglighet, prestanda.
7. Export, driftanvisning, butiksmaterial och SteamPipe-skript.

Målet är nått när tools/verify.sh körs från en ren klon, avslutas med kod 0 och skriver PASS för varje punkt i konversationen:
A. Alla tester går igenom, inklusive varje kemiregel för spelare, folk, djur och fiender.
B. En automatisk genomspelning med riktiga inmatningar går från ny karaktär till att Urandan befrias, ensam och utan nät.
C. Ingen kod, inget protokoll och ingen data sätter ett tak för världens befolkning.
D. Skalning: minst 1 000 robotar som rör sig, slåss och handlar i en värld fördelad på flera processer, och minst 200 i samma strid. Servertakten hålls. Redovisa kapacitet för 1, 2 och 4 processer och vad som tar slut först. Siffrorna är lägsta nivå, inte mål.
E. Robotar går över cellgränser under strid och handel, och processer dödas mitt i. Inget föremål försvinner eller dubbleras och världen återställs.
F. En 5-mannadungeon och en raid med 16 spelare klaras med 100 ms fördröjning och 2 % paketförlust.
G. Falangmätare, balansregel, krig, belägring, karavaner, nybörjarskydd och märkning har tester, även för försök att utnyttja dem.
H. Löfte 1–7 i AGANDE.md har varsitt test, även när Steam och all vår infrastruktur saknas. Stängningen övas: karaktärer exporteras och världens slutläge startas av en utomstående server utan personuppgifter.
I. Manipulerade klienter kan inte teleportera, skapa föremål eller ge otillåten skada.
J. Windows- och Linuxklient samt Linuxserver byggs. Linuxbyggena startas och spelas här.
K. All text finns på två språk. Tangentbord, mus och handkontroll fungerar och kan ställas om.
L. app_build-skripten klarar steam-publish-skillens kontroll, med platshållare för App ID.

Visa skärmbilder från varje region, himlen, Underlandet, en raid, ett stort slag, en klanbas och menyn. Granska dem och rätta det som ser trasigt eller tomt ut.

Regler:
- Inget kopieras från Zelda, WoW eller andra spel. Källa och licens står i CREDITS.md. AI-skapat innehåll listas för Steams formulär.
- Ändra aldrig test eller krav för att få PASS. Går ett krav inte: säg det och varför.
- Skilj på robotar och människor, och på uppmätt och uppskattat. Påstå inte att något är testat på Windows, Steam Deck, riktigt grafikkort eller riktig hårdvara i drift om det inte är det.
- Kör oberoende tester samtidigt så att kontrollen går fort, utan att hoppa över något.
- Publicera inget, betala inget och skapa inga konton.
- Fråga bara vid beslut som är svåra att ändra. Skriv övriga i docs/BESLUT.md.

Skriv docs/LANSERING.md med det som jag måste göra: speltest med riktiga människor i växande skala, drift och kostnad utifrån uppmätt kapacitet, moderering, GDPR, namnkontroll, Steam-konto, avgift, skatt, butikssida, granskning och släpp. Ge steg och ledtider.
