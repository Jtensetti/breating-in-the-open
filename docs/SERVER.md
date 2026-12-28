# Driv din egen värld

Du behöver ingen från oss för det här. Programmet `server` följer med spelet, och hela källkoden finns i förrådet.

## Hemma
Välj **Spela ensam** i menyn, så startar spelet servern åt dig. Den lyssnar bara på din dator och behöver inget internet.
Världen ligger i en enda fil, `min.varld`, i spelets datamapp. Kopiera filen så har du en säkerhetskopia.

## För vänner eller för alla
```
./server varld --publik din.adress.se --fil var.varld --port 7777
```
Öppna UDP 7777 och 7778 i brandväggen. Port 7777 TCP är för serverns egna processer och ska **inte** öppnas. Spelarna skriver `din.adress.se:7777` i menyn.

| Val | Betyder |
|---|---|
| `--publik adress` | Adressen som spelarna når |
| `--noder 4` | Fyra världsprocesser på samma dator. Börja med en per processorkärna |
| `--import` | Ta emot karaktärsfiler. Av i öppna världar, eftersom en fil går att ändra |
| `--tak 200` | Frivilligt tak för antalet spelare. Utan valet finns inget tak |

## Flera datorer
En dator kör *hjärtat*, som äger karaktärer, saker och kartan över världen. De andra kör världsprocesser. Världen delas mellan dem efter var spelarna är, och delas om när belastningen ändras.

Alla datorer måste nå varandra på ett **eget, skyddat nät** (till exempel WireGuard eller en molnleverantörs privata nät). Trafiken mellan processerna är inte krypterad.

På hjärtat, med adressen 10.0.0.1 på det egna nätet:
```
./server hjarta --port 7777 --intern 10.0.0.1 --fil var.varld
```
På varje annan dator, här 10.0.0.2:
```
./server nod --hjarta 10.0.0.1:7777 --port 7778 --intern 10.0.0.2 --publik varld2.din.adress.se
```
Kör gärna flera `nod` på samma dator, med varsin port. Du kan starta och stänga dem medan folk spelar: nya får genast en del av världen, och försvinner en tar de andra över. Spelarna där loggas in igen av sig själva, och inget de äger går förlorat.

Öppna UDP-portarna för alla `nod` och för hjärtat. Håll TCP-portarna inne på det egna nätet.

## Säkerhetskopia och kontroll
```
sqlite3 var.varld ".backup kopia.varld"
./server revision --fil kopia.varld
```
Revisionen räknar igenom bokföringen: allt som finns ska ha kommit någonstans ifrån.

## Bygg själv
`tools/bygg.sh` bygger allt för Linux och Windows. `tools/verify.sh` provar allt.
