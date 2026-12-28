# Mål 1: bygg spelet

Bygg MMORPG:et Breathing in the open så att det går att spela från början till slut, ensam och tillsammans. Följ docs/SPELET.md och docs/TEKNIK.md. Använd router-skillen och de skills den pekar på.

Världen är delad, öppen och har ingen fast övre gräns för antalet spelare. 5 och 8–16 är gruppstorlekar i dungeons och raider, aldrig ett tak för världen.

**Ingår inte nu:** Steam, butikssida, drift av en officiell värld, betalning. Det är mål 2, se docs/SENARE.md. Bygg inget som hindrar löftena i docs/AGANDE.md: spelet ska gå att köra utan nät, Steam och konto, med servern på spelarens egen dator.

## Ordning

Pusha, visa skärmbilder och redovisa läget efter varje steg.

1. **Kärnan.** Rörelse, klättring, glidning, andning, kemi och strid i ett litet område. Lös importkraschen i TEKNIK.md. Gå vidare när det är roligt att bara leka med systemet. Bygg en version som jag kan prova.
2. **Skalningen.** Celler, cellbyte, lagring och robotspelare. Fungerar det inte: stanna och säg det.
3. **En hel region** i slutlig kvalitet: hemby, folk, dungeon, raid, riddjur och hemligheter.
4. **Hela världen.** Fyra regioner, himlen, Underlandet, Urandan och världens cykel.
5. **MMO-systemen.** Falangmätare, krig om andpelare, PvP-skydd, märkning, karavaner, handel, klaner, klanbaser, belägring och chatt.
6. **Finish.** Ljud, musik, menyer, svenska och engelska, handkontroll, tillgänglighet och prestanda.

## Klart när

`tools/verify.sh` körs från en ren klon, avslutas med kod 0 och skriver PASS i konversationen för varje punkt:

- **A.** Alla tester går igenom, inklusive varje kemiregel för spelare, folk, djur och fiender.
- **B.** En automatisk genomspelning med riktiga inmatningar går från ny karaktär till att Urandan befrias, ensam och utan nät.
- **C.** Ingen kod, inget protokoll och ingen data sätter ett tak för världens befolkning.
- **D.** Minst 1 000 robotar rör sig, slåss och handlar i en värld fördelad på flera processer, och minst 200 i samma strid, utan att servern halkar efter. Redovisa kapacitet för 1, 2 och 4 processer och vad som tar slut först. Siffrorna är lägsta nivå, inte tak.
- **E.** Robotar korsar cellgränser under strid och handel medan processer dödas. Inget föremål försvinner eller dubbleras.
- **F.** Varje dungeon klaras av 5 och varje raid av 8 och 16, med 100 ms fördröjning och 2 % paketförlust.
- **G.** Varje MMO-system i steg 5 har tester, även för försök att utnyttja det.
- **H.** Manipulerade klienter kan inte teleportera, skapa föremål eller ge otillåten skada.
- **I.** All text finns på två språk. Tangentbord, mus och handkontroll fungerar och kan ställas om.
- **J.** Klient och server byggs för Windows och Linux. Linuxbyggena startas och spelas här.

Visa dessutom skärmbilder från varje region, himlen, Underlandet, varje raid, ett stort slag, en klanbas och menyn. Granska dem och rätta det som ser trasigt eller tomt ut.

## Regler

- Inget kopieras från Zelda, WoW eller andra spel. Källa och licens för allt innehåll står i CREDITS.md.
- Ändra aldrig test eller krav för att få PASS. Går ett krav inte: säg det och varför.
- Skilj på robotar och människor, och på uppmätt och uppskattat. Påstå inte att något är testat på Windows, handkontroll eller riktigt grafikkort om det inte är det.
- Kör oberoende tester samtidigt så att kontrollen går fort, utan att hoppa över något.
- Fråga bara vid beslut som är svåra att ändra. Skriv övriga i docs/BESLUT.md.
