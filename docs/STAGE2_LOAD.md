# Belastning och återkomst på Mac

28 december 2026 · Apple Silicon · sex processorkärnor rapporterade av provet · Rust i releaseprofil · [källkod vid provet](https://github.com/Jtensetti/breating-in-the-open/tree/ae514eeb96e63beb8f8197083439e0f5d12370c1). [Mätloggar](stage2/last-20261228.txt) · [Krav](GOAL.md) · [Kartans storlek och arbetsminne](STAGE2_DISTANCE.md)

Robotarna och serverprocesserna körde på samma Mac över den lokala nätverksstacken. De skickade inmatning via spelprotokollet. Inga Godot-fönster ritade deltagarna. En världsprocess räknar på sitt område. Därutöver finns en samordnande process och processer för robotarna. Proven kördes i följd efter spelresorna och Rust-proven. En kort redaktionell läsning i Claude Code överlappade det extra jämförelseprovet med 1 000 spelare på två processer.

## Rörelse, strid och handel

Under 35 sekunder med fyra världsprocesser var 1 100 av 1 100 robotar inne under hela mätfönstret efter uppvärmning. 560 fick en stridsuppgift. Provet räknar levande deltagare inom 60 meter från stridsplatsen under den senare delen av försöket. Medianen var 252 och det lägsta värdet 64. Måttet berättar inget om hur bra deltagarna kunde se varandra eller hur många som anföll samtidigt.

Den mest belastade processen använde i snitt 8,8 ms per steg. Ingen tappade steg. Loggen visar 346 meddelanden om genomfört direktbyte, 844 marknadssvar och 2 072 områdesbyten mellan processer. Ett direktbyte kan ge båda parter ett meddelande. Ett marknadssvar innebär inte nödvändigtvis ett köp. Sju ominloggningar förekom. Den längsta tystnaden var 560 ms. Samtliga 1 100 slutliga väskor stämde med bokföringen.

## Avbrott under spel

Ett andra prov lät 600 robotar spela i 45 sekunder medan fem avbrott tvingades fram bland tre världsprocesser. Varje gång ersattes den avbrutna processen med en ny. Antalet anslutna sjönk som lägst till 425. Det registrerades 966 ominloggningar och längsta tystnaden var 2 545 ms. Efteråt stämde alla 600 väskor med bokföringen. Det fanns 266 direktbytesmeddelanden och 3 270 områdesbyten mellan processer. Det här provet säger inget om ett avbrott i själva databasen eller ett strömavbrott på hela datorn.

## Jämför processerna

Varje rad motsvarar ett eget 22-sekundersprov med 300 stridsuppgifter. Millisekunderna är det högsta medelvärdet bland världsprocesserna efter uppvärmning. För att hinna ska minst 99 procent vara anslutna, medelvärdet ligga under 25 ms och högst två varv tappas. Spelreglerna har 30 steg per sekund. Provets automatiska omdöme gäller endast takt. Kolumnen för väskor anger hur många slutlägen som avstämdes, av samtliga startade robotar. Kontrollera även antalet avvikelser och antalet saknade svar.

| Processer | Startade | Inne som lägst | ms per steg | Tappade varv | Väskor som stämde | Avvek | Höll takten |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1000 | 1000 | 12,1 | 0 | 1000 | 0 | Ja |
| 1 | 1400 | 1400 | 16,6 | 0 | 1400 | 0 | Ja |
| 1 | 1800 | 1800 | 23,6 | 0 | 1800 | 0 | Ja |
| 1 | 2200 | 2200 | 35,7 | 5 | 2200 | 0 | Nej |
| 2 | 1000 | 1000 | 7,3 | 0 | 1000 | 0 | Ja |
| 2 | 1800 | 1800 | 16,5 | 0 | 1800 | 0 | Ja |
| 2 | 2400 | 2400 | 33,2 | 3 | 2400 | 0 | Nej |
| 4 | 1000 | 1000 | 6,2 | 0 | 1000 | 0 | Ja |
| 4 | 2500 | 2500 | 20,7 | 1 | 2500 | 0 | Ja |
| 4 | 3000 | 3000 | 41,4 | 20 | 3000 | 0 | Nej |

Med en världsprocess gick det sista godkända provet vid 1 800 och det första underkända vid 2 200. Med två processer blev motsvarande antal 1 800 och 2 400. Med fyra blev de 2 500 och 3 000. Stegen mellan försöken är olika stora. De ger ett intervall för nästa försök, ingen exakt spelargräns. Även vid 2 500 tog ett enstaka steg upp till 119 ms. Vid 3 000 låg samtliga fyra processer över 25 ms i snitt och totalt 20 varv tappades. Prova längre körningar mellan 2 500 och 3 000 med delad respektive tät befolkning och jämför tid för simulering, synlighet och leverans av lägesbilder.

Serverns befintliga mätare för processortid läser Linux-filer i `/proc`. Dess nollor i Mac-loggen betyder att uppgiften saknas. Belastning, enskilda tappade varv och anslutningsstatus går att läsa separat. Med robotar på samma dator går det inte att isolera vilken komponent som först använder all ledig CPU-tid. Upprepa på skild hårdvara, med längre mätfönster, riktiga avstånd på nätet och olika grafiska klienter innan driftskapacitet anges.

## Upprepa

Bygg servern med `cargo build --frozen --release -p server` och kör ett prov i taget. Använd en separat temporär mapp för provvärldarna. Det andra kommandot stänger fem av provets egna underprocesser.

```sh
target/release/server robot last --antal 1100 --strid 560 --noder 4 --tid 35 --port 21000
target/release/server robot last --antal 600 --strid 260 --noder 3 --tid 45 --doda 5 --port 22000
target/release/server robot last --antal 1000 --strid 300 --noder 1 --tid 22 --port 21200 --kapacitet
```

Byt antal och noder enligt tabellen. Följ stegen i [verifiera.py](../tools/verifiera.py) och avbryt varje serie när takten faller. Proven med två och fyra processer vid 1 000 robotar är extra jämförelser. [Robotkoden](../server/src/robot.rs) redovisar exakt vilka villkor som avgör respektive utfall.
