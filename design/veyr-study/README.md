# Veyr • Godot 4.8

Öppna `project.godot` i den här mappen och kör scenen. Växla mellan Pibble och The Tuning Gate med Tab. Rotera kameran med piltangenterna. Mellanslag fryser rörelsen. Båda modellerna skapas av [models.gd](models.gd). [Bildriktning och provbild](../../docs/ART_DIRECTION.md).

Från denna mapp går följande att köra utan grafikfönster. Första kommandot granskar geometri, läser tillbaka båda GLB-filerna och jämför triangelantal och yttre mått med högst en millimeters avvikelse. Det andra startar scenen.

```sh
godot --headless --script check.gd
godot --headless --quit-after 5
```

För att avsiktligt återskapa de två statiska GLB-filerna med befintliga namn kör du `godot --headless --script check.gd -- --export-models`. Det skriver över filerna här och läser tillbaka dem. Den enkla andningen och klockans rörelse sker i presentationsscenen. Spelregler, animationsträd och kollisionsformer ingår inte. Importera filerna var för sig i ett provprojekt eller använd GDScript-fabriken. Behåll storlek 1,0 och använd den lokala markpunkten som origo. Inga externa paket eller spelfiler krävs.
