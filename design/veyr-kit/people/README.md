# People of Veyr

Fyra provbärare av utrustning, en resenär och sex personer ur [LORE](../../../docs/LORE.md). Silhuetterna utgår från [ART_DIRECTION](../../../docs/ART_DIRECTION.md). En roll kan ha vilken bärare som helst. Välj mellan figurerna för att testa skala, kameravinklar och igenkänning i en första spelbar scen.

| Fil | Höjd med utrustning | Trianglar | Rörelse att pröva |
|---|---:|---:|---|
| [Traveler.glb](Traveler.glb) | 1,749 m | 3 734 | Låt den gyllene halsduken visa sidvinden med en liten vridning av `ScarfTail`. |
| [Ward.glb](Ward.glb) | 1,835 m | 4 816 | Förskjut vikten före slaget. Sköldens vinkel ska gå att läsa från sidan. |
| [Weaver.glb](Weaver.glb) | 1,980 m | 4 164 | Vrid staven. Låt `Plumb` söka lodlinjen med en kort eftersväng. |
| [Windshot.glb](Windshot.glb) | 1,776 m | 4 398 | Vrid `SailL` och `SailR` utåt före ett hopp. Se till att bågen går fri. |
| [Steamer.glb](Steamer.glb) | 1,876 m | 4 260 | Låt skopan leda rörelsen medan `Flask0` till `Flask2` svänger efteråt. |
| [MaraFinch.glb](MaraFinch.glb) | 1,690 m | 4 268 | Lyft skruvnyckeln mot ett kärvande segel. Flytta fruktkorgen till en bänk. |
| [NellaVoss.glb](NellaVoss.glb) | 1,718 m | 3 718 | Följ draget vid ugnen med brödspaden. Tänd den röda lyktan först vid skymning. |
| [BramOakes.glb](BramOakes.glb) | 1,795 m | 3 640 | Granska ett lass med liggaren i höger hand och stadsnycklarna i vänster. |
| [EddaQuill.glb](EddaQuill.glb) | 1,686 m | 4 310 | Jämför märken på kajen med kritstrecken. Visa dörrkläppen för en dykare. |
| [TallisReed.glb](TallisReed.glb) | 1,806 m | 4 698 | Låt `Crow` reagera när en ny skugga passerar över isen. |
| [EdwinRook.glb](EdwinRook.glb) | 1,734 m | 3 996 | Följ ett nytt fotspår med blicken. Anteckna först när djuret gått vidare. |

Resenärens gyllene halsduk och gröna tunika ska synas mot en ljus himmel. Mara bär blått arbetsförkläde och vitt pannband så att du kan skilja dem åt även när händerna är tomma.

## Infoga i Godot

Importera vald GLB som scen. En enhet är en meter. Origo ligger mellan fötterna på marken. Modellen vetter mot +Z, med +Y uppåt. Vrid utseendet ett halvt varv kring Y om spelaren går längs lokalt −Z. Behåll färgattributet `COLOR_0` vid materialbyte. Varje modell har ett material med vertexfärg och 17–21 separata nät. Vid många spelare behövs färre nät, förenkling på håll och mätning enligt A-07.

`Hips` bär `Chest`, `ThighL` och `ThighR`. Bröstet bär `Head` och armarna. Kedjan från axeln heter `ArmR`, `ForearmR`, `HandR`, `GripR`. Samma namn med L gäller figurens vänstra sida. `GripL` och `GripR` är fästpunkter för händerna. Redskapen sitter som barn där. Använd själva scennoden som rot. Importören kan lägga till ett siffertecken i rotnamnet.

[pose.gd](pose.gd) visar små rörelser i galleriet. Anropa `preload("res://people/pose.gd").pose(figure, seconds)` en gång per bildruta med den importerade figurens rot och förfluten tid i sekunder. Värdet noll återställer viloposen. Funktionen skriver över ledernas vinklar, så stäng av den när en annan animation tar över.

Exemplet tar loss korgen från Maras hand och behåller den synliga positionen. Anropa först när scenen och bordet finns i trädet. Flytta sedan korgen till bordets faktiska stödyta.

```gdscript
func put_down(mara: Node3D, table: Node3D) -> void:
    var basket := mara.find_child("FruitBasket", true, false) as Node3D
    if basket and basket.get_parent().name == "GripR":
        basket.reparent(table, true)
```

Det här är ledade, stela formstudier. De har inga färdiga rörelseklipp, mjuka vävnader, tygsimuleringar, ljuseffekter, skelettvikter eller kollisionsformer. Små vridningar kan visas direkt. Vid stora rörelser kan tyg, hår och redskap skära igenom varandra. Välj nya fästpunkter och kontrollera stödet före klättring, ridning och strid. Servern avgör vad som verkligen bärs, stöds och överlämnas. Håll spelregler utanför utseendenoderna.

## Bygg om

Kör följande i denna katalog med Blender 4.3.2. Skriptet [people.py](people.py) bygger geometrin, målar ytorna och skriver över de elva GLB-filerna. Båda handpositionerna anges i centimeter per figur i `POSES`. Skala och klädfärger finns i `PEOPLE`. Inga externa modeller eller texturer behövs.

```sh
blender -b --factory-startup --python-exit-code 1 -P people.py
```

Tabellvärdena är uppmätta efter GLB-inläsning i Godot 4.8 utan grafikfönster. De beskriver yttersta höjden i viloposen. Använd egna mått för kroppens räckvidd och kollision.
