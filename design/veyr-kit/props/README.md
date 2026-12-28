# Föremål ur Veyr

Tolv fristående GLB-studier för [scenerna i manus](../../../docs/SCREENPLAY.md). Måtten är uppmätta efter export med alla delar kvar. Varje modell har en rot med filens namn, under den `Body` och därunder separata delar och fästpunkter. Y pekar upp, +Z framåt och +X åt föremålets vänster. En enhet är en meter. Den lägsta punkten ligger på Y = 0. Häng klockan i `Suspension` så att kläppen går fri.

| Fil | Scen | Bredd × djup × höjd i meter | Trianglar | Fästpunkter i Godot | Detalj att följa |
|---|---|---|---:|---|---|
| AppleStall.glb | 01–02 | 2,534 × 1,650 × 2,623 | 4 332 | Counter, HookL, HookR | Tre tråg med 36 individuella äpplen. Följ ett av dem när bänken skakas. |
| SkyBell.glb | 03 | 1,002 × 1,002 × 1,217 | 2 656 | Suspension, Strike, Pull | Separat Clapper med origo vid upphängningen inne i klockan. |
| WindSail.glb | 02–03 | 2,717 × 0,373 × 2,768 | 1 650 | Bearing, Clamp, Tether | Böjd duk, två tvärslår och ett lod som visar linans riktning. |
| RoadBasket.glb | 04 | 0,715 × 0,425 × 0,537 | 2 868 | Carry, CordL, CordR | Lining och Line kan döljas var för sig. Båda bröden följer duken. |
| FlourSack.glb | 05 | 0,457 × 0,369 × 0,674 | 904 | Tie, Spill | Häng i knuten. Den vita sömmen ska synas mot en röd krona. |
| BrokenCart.glb | 05, 14 | 2,278 × 2,717 × 1,182 | 2 536 | Axle, Hub, Bed, ShaftL, ShaftR | LooseWheel ligger intill den uppallade kärran. En eker saknas. |
| FerryChair.glb | 08 | 0,733 × 0,538 × 1,030 | 1 360 | Seat, Pin, CarryL, CarryR | Den breda stolen med årbeslaget hör till den tjugonionde platsen. |
| RedLantern.glb | 10, 15 | 0,252 × 0,252 × 0,516 | 1 410 | Grip, Wick | Greppet följer bygeln. Dölj Flame när veken slocknar. |
| SealedCrate.glb | 14 | 0,908 × 0,586 × 0,541 | 1 554 | GripL, GripR, Cargo, BreakPoint | Separat lock och sigill. Låt serverns besked avgöra när sigillet bryts. |
| SurveyPipes.glb | 12, 15 | 2,460 × 2,460 × 1,768 | 4 444 | Dial, Mouth1–Mouth4 | Antalet ringar anger vilket rör man ser. Använd mynningen för damm och ljud. |
| CopperBasin.glb | 12, 17 | 0,764 × 0,634 × 0,261 | 1 968 | GripL, GripR, Fill | Bär i handtagen. Dölj Water i tomt kärl. |
| LongTable.glb | 17 | 2,918 × 0,911 × 1,149 | 1 704 | CarryL, CarryR, Serve | Bär ut bordet tomt. Dölj Runner inklusive kanna och bröd samt Bowl1–Bowl6. |

## Prova i Godot 4.8

Importera valfri GLB och lägg instansen i scenträdet. Följande kod flyttar lyktan till handen med hänsyn till bygelns aktuella läge. Båda parametrarna är noder i trädet.

```gdscript
func place_lantern(lantern: Node3D, hand: Node3D) -> void:
    var grip := lantern.find_child("Grip", true, false) as Node3D
    assert(grip != null)
    var local_grip := lantern.global_transform.affine_inverse() * grip.global_transform
    lantern.global_transform = hand.global_transform * local_grip.affine_inverse()
```

Fästena är tomma Node3D. Alla tolv modeller har provimporterats i Godot 4.8 och samtliga 40 fästen har kontrollerats efter instansiering. Färgerna ligger i `COLOR_0` med ett matt material per fil. Lågan behöver ljuskälla i scenen. Vattnet är en färgad volym. Duk, lina och lod visar en stillbild. Kollisioner, massa, rörelse, värme, ljud, LOD och ägande återstår i klienten och simuleringen. Vid många stånd kan orörda äpplen ritas i grupp så länge identiteten följer det äpple som tas.

## Bygg om

Kör från repots rot med Blender 4.3.2. [build.py](build.py) använder geometri- och exportfunktionerna i [fauna/build.py](../fauna/build.py). Inga externa paket behövs. Utelämna allt från och med `--` efter skriptnamnet för att skriva om samtliga tolv filer.

```sh
blender -b --factory-startup --python-exit-code 1 --python design/veyr-kit/props/build.py -- SkyBell WindSail
```

