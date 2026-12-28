# Beslut

Val som gjordes under bygget och som går att ändra. Kravet finns i GOAL.md, inte här.

| Val | Varför |
|---|---|
| Allt i världen är ett material med ett tillstånd, och en enda funktion (`kemi::paverka`) avgör vad som händer | Nytt innehåll blir en rad i en tabell, inte ny kod. Reglerna gäller alla lika |
| Landskapet räknas fram ur koordinaterna, i klient och server med samma kod | Inget behöver skickas eller lagras. Bara det som är nära finns i minnet |
| Vandrande öar, labyrintväggar och världens andning är funktioner av klockan | Alla ser samma sak utan nättrafik |
| 30 steg i sekunden, 10 uppdateringar i sekunden till klienten | Klienten räknar själv ut sin rörelse med serverns regler |
| Världen är delad i rutor om 64 m som delas mellan processer efter belastning | Fler spelare möts med fler processer |
| Det avlägsna skickas mer sällan, aldrig inte alls | En trång plats blir grövre på håll i stället för att stänga någon ute |
| Hjärtat äger alla föremål i en dubbel bokföring. Först disk, sedan svar | En krasch kan varken dubblera eller tappa något |
| Följeslagare, robotar i proven och autopiloten har samma hjärna | Det som provas är det som spelas |
| Klientens nätkod är samma för människor och robotar | Robotarna har inga genvägar |
| **Trafiken är inte krypterad än.** Inloggningen använder en nyckel som skapas på din dator och som servern bara sparar hashad, men den som avlyssnar nätet ser trafiken | Hemma och på eget nät spelar det mindre roll. Måste lösas före en officiell värld, se SENARE.md |
| Faller du i kriget om vindpelarna vaknar du i ett fältläger bakom ditt folks sida | Slaget fortsätter i stället för att tunnas ut |
| Trötta armar tappar inte vingen, du sjunker bara fortare | En ny spelare ska överleva sin första färd ner från himlen |
| Fiende eller inte avgörs av platsen där den andre står | Samma svar som skadan ger. I en fredad by är ingen röd |
| Allt utseende, ljud och all musik skapas i kod | Ingen licens att bevaka, liten nedladdning, och inget kan vara kopierat |
| Klienten använder Godots enklare grafikläge | Ska gå på äldre datorer. Inte provat på riktigt grafikkort |
| En världsfil är låst medan den är öppen | Två servrar på samma fil skulle skriva över varandra |
| Din egen blixt kan kedja tillbaka till dig om du är blöt | Så står det i SPELET.md. Hjärnan för följeslagare och robotar undviker det |
| Den som reser försvarar sig men jagar inte, och springer med halva livet kvar | Hjärnan kunde fastna i en strid på vägen |
| Servern säger REDO först när en process har tagit hand om världen | Annars nekades den som loggade in snabbast |
| En process anmäls till hjärtat innan dess första meddelande läses | Meddelandet kunde komma först och kastas. Då stod processen utan arbete: 184 av 63 665 starter, efter ändringen 0 av 227 002 |
| Musens känslighet är densamma i alla fönsterstorlekar | Godot räknar annars om rörelsen till menyernas mått |
| Träffblixten på en boss tänds högst en gång i sekunden | Annars är den vit hela tiden när många slår |

## Karaktärsfiler och fusk
En karaktärsfil ligger på spelarens egen dator och går därför att ändra. Import är på i den egna världen, och filen måste vara oförändrad för att sakerna ska följa med (se underskriften nedan). I en värld som är öppen för andra (`--publik`, `--noder` över 1 eller `hjarta`) är import av tills ägaren väljer `--import`. Även när import är på sätter servern gränser för styrka och tar bort klan och utrustning på kroppen.

## Prov som ändrades efter att de fallit, och återställdes
GOAL.md säger att prov och krav aldrig får ändras för att få PASS. Sex prov hade ändrats så. Alla är tillbaka i sin första form, och spelet rättades i stället.

| Prov | Vad som ändrades i spelet i stället |
|---|---|
| Inget tak (C) | Koden skriver inte längre formuleringen som fällde granskaren |
| Kapacitet (D) | Inget. De första antalen mäts igen, plus högre |
| Väskor mot boken (E), 3 s | Maten går åt vid första tuggan, efter 1 s. Förut gick den åt när måltiden var klar, precis när jämförelsen gjordes. Blir du avbruten efter tuggan är maten förbrukad utan verkan |
| Märkt inför hela världen (G) | Ett besked skickas direkt till alla i stället för att vänta på varje spelares tur |
| Ändrad karaktärsfil ger inga saker (H) | Världen skriver under filen (Ed25519). En äkta fil tar med sig allt, enligt löfte 5. Ändras en siffra följer bara namn och folk med |
| Musen vrider blicken utan skärm (I) | Spelet håller själv reda på om musen styr blicken |

**Gränsen för underskriften.** Den visar att filen inte ändrats sedan en värld sparade den. Den som driver en egen värld kan fortfarande ge sig själv saker där och spara en giltig fil. Därför är import fortfarande av i öppna världar tills ägaren väljer det. Nyckeln bor i världsfilen: den som har världsfilen kan skriva under i dess namn.
