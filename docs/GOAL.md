Bygg klart spelet Andrum till en utgåva 1.0 som är redo att lämnas in till Steam. Följ docs/SPELET.md (design) och docs/AGANDE.md (krav). Motor: Godot 4.8, GDScript. Använd router-skillen och de skills den pekar på.

Arbeta i denna ordning och pusha efter varje steg:
1. Kärnan: rörelse, klättring, glidning, andas in/ut och kemin i ett litet område. Spela, justera, gå vidare först när det är roligt att bara leka med systemet.
2. Nätverk: auktoritativ server, 1-8 spelare, fristående server, sparfiler. Görs före innehållet.
3. En hel region med prövning, folk, ledare, djur och hemligheter i slutlig kvalitet.
4. Övriga regioner, himlen, Underlandet, Urandan och slutet.
5. Ljud, musik, menyer, svenska och engelska, handkontroll, tillgänglighet, prestanda.
6. Export, butiksmaterial och SteamPipe-skript.

Målet är nått när tools/verify.sh körs från en ren klon, avslutas med kod 0 och skriver ut PASS för varje punkt nedan i konversationen:
A. Alla tester går igenom, inklusive varje kemiregel i SPELET.md för spelare, folk, djur och fiender.
B. En automatisk genomspelning med riktiga spelinmatningar går från ny värld till slutet utan nät, och en andra med annan pelarordning och andra val.
C. Fristående server med 4 klienter klarar en andpelare och Urandan med 100 ms fördröjning och 2 % paketförlust, utan att tillstånden skiljer sig.
D. Löfte 1-7 i AGANDE.md har varsitt test som går igenom, även när Steam och all vår infrastruktur saknas.
E. Sparfiler överlever avbruten skrivning och migreras från varje tidigare version.
F. Varje andpelare och knut kan lösas på minst två sätt, visat i test.
G. Windows- och Linuxbygge samt Linuxserver exporteras. Linuxbyggena startas och spelas här.
H. All text finns på svenska och engelska. Allt går att styra med tangentbord och mus samt handkontroll, och knapparna kan bytas.
I. Bildtiden mäts i den tyngsta scenen och jämförs mot en budget. Redovisa vilken hårdvara som mättes.
J. app_build-skripten klarar steam-publish-skillens kontroll, med platshållare för App ID.

Visa dessutom skärmbilder från varje region, Underlandet, Urandan, menyn och en flerspelarsession. Granska dem själv och rätta det som ser trasigt eller tomt ut.

Regler:
- Inget kopieras från Zelda, WoW eller andra spel. Källa och licens för allt innehåll står i CREDITS.md. AI-skapat innehåll listas för Steams innehållsformulär.
- Ändra aldrig ett test eller krav för att få PASS. Går ett krav inte att uppfylla: säg det och varför.
- Påstå aldrig att något är testat på Windows, Steam Deck, riktigt grafikkort eller av människor om det inte är det.
- Publicera inget, betala inget och skapa inga konton.
- Fråga bara vid beslut som inte går att ändra senare. Välj annars själv och skriv beslutet i docs/BESLUT.md.

Skriv docs/LANSERING.md med det som jag måste göra: speltest med riktiga personer, test på Windows och Steam Deck, namnkontroll, Steam-konto, avgift, skatt, butikssida, granskning och släpp. Ge steg och ledtider.

Stanna och redovisa läget efter varje av de sex stegen i några få rader, med vad som är svagast just nu, och fortsätt sedan. Avsluta i förtid om samma hinder stoppar arbetet tre gånger i rad.
