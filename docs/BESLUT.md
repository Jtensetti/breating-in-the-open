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
| Träffblixten på en boss tänds högst en gång i sekunden | Annars är den vit hela tiden när många slår |

## Karaktärsfiler och fusk
En karaktärsfil ligger på spelarens egen dator och går därför att ändra. Import är på i den egna världen, där filen ändå bara påverkar ägaren. I en värld som är öppen för andra (`--publik`, `--noder` över 1 eller `hjarta`) är import av tills ägaren väljer `--import`. Även när import är på sätter servern gränser för styrka och tar bort klan och utrustning på kroppen.
