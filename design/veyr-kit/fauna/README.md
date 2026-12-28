# Veyr • 16 arter i tre dimensioner

Formstudier för Godot 4.8 med samma namn som i [BESTIARY](../../../docs/BESTIARY.md). Ställ en lastad ryttare bredvid Brindlehorn och led den sedan genom en grind där Bellowram måste vrida på huvudet. Testa först hur mycket plats kroppen tar i vila. Nästa prov kräver verklig kontakt mellan horn och grind.

## Mått och fästen

Bredd × längd × höjd i meter efter återimport i Blender. Mätningen omfattar utstickande horn, vingar, svans och växter. Orrumbels bärande rygg ligger 6,5 m över marken. För Siltwhale är den tänkta sandlinjen 1,65 m ovanför modellens lägsta punkt. Då återstår 2,6 m upp till fenspetsen.

| Fil | Mått (m) | Trianglar | Fästen och prov |
|---|---|---:|---|
| [Bellowram.glb](Bellowram.glb) | 3,98 × 4,62 × 3,80 | 4 270 | Seat1, Seat2, GripL, GripR. Följ hornens bågar vid huvudvridning. Bellows styr den röda strupen. |
| [Brindlehorn.glb](Brindlehorn.glb) | 1,02 × 3,05 × 3,08 | 2 404 | Seat1. Kontrollera avstånd mellan ryttarens händer och hornen när Neck böjs. |
| [Copperjaw.glb](Copperjaw.glb) | 3,01 × 3,84 × 1,39 | 2 164 | Seat1, Tow. Låt sex ben ta spjärn innan MandibleL och MandibleR öppnas. |
| [Orrumbel.glb](Orrumbel.glb) | 7,54 × 10,68 × 10,47 | 2 892 | Perch1–5, Grip1–2. Jämför belastning nära centrum med fem resenärer som springer mot samma kant. |
| [Skerrick.glb](Skerrick.glb) | 3,36 × 4,67 × 2,92 | 1 856 | Seat1. Granska båda vingspetsarnas frigång vid landning. |
| [Gullump.glb](Gullump.glb) | 3,08 × 3,52 × 1,75 | 2 618 | Seat1, Seat2, Load. Behåll luft framför Pouch under hela språnget. |
| [Siltwhale.glb](Siltwhale.glb) | 7,28 × 9,56 × 4,25 | 1 262 | GripL, GripR, Tow. Linans ursprung följer Dorsal vid dyk. |
| [Whifflet.glb](Whifflet.glb) | 1,02 × 0,43 × 0,66 | 1 332 | Öronen kan lutas oberoende för att visa var draget vänder. |
| [Vaskyr.glb](Vaskyr.glb) | 7,36 × 4,68 × 1,88 | 1 778 | Separata handleder. Res Quills före en urladdning. |
| [CradleRay.glb](CradleRay.glb) | 8,42 × 9,37 × 1,80 | 1 452 | Perch1. Visa svängen i de dubbla släpen innan bäraren vänder sig. |
| [Wickmoth.glb](Wickmoth.glb) | 0,56 × 0,52 × 0,27 | 952 | Pollen. Prova vad som syns av ett enda korn under de ljusa antennerna. |
| [Mosswick.glb](Mosswick.glb) | 0,81 × 0,96 × 0,79 | 2 348 | Herbs rör sig ovanför ryggen. Bevara skugga för nya skott. |
| [Ferryback.glb](Ferryback.glb) | 3,74 × 5,38 × 1,76 | 2 474 | Seat1, Tow. Sköldens mitt ger plats åt last mellan snäckorna. |
| [Drellak.glb](Drellak.glb) | 4,17 × 3,70 × 1,65 | 1 862 | Seat1. Sex klättrande ben med egna knän och gripytor. |
| [Snowmantle.glb](Snowmantle.glb) | 2,13 × 4,23 × 2,36 | 2 294 | Seat1. Skuldrorna ligger högre än ryttarens säte. |
| [Duneskip.glb](Duneskip.glb) | 1,96 × 3,78 × 1,35 | 1 244 | Tow. Sandkammar under bröstet, dragfäste på bakkroppen. |

## I Godot

Importera i skala 1. Roten har identitetstransform. Framåt är +Z, uppåt +Y och djurets vänstra sida +X. Lägsta punkten i viloläge ligger på Y = 0. Placera vattenlevande och flygande arter på rätt djup eller höjd. Placera världsrörelsen på en egen föräldranod. Färgerna ligger i `COLOR_0` med ett matt material per art. Bevara vertexfärgen vid materialbyte.

De separata näten har styva leder med lokala vridpunkter. `Seat` är föreslaget säte, `Perch` en ståplats, `Grip` ett handgrepp och `Tow` ett linfäste. `Load` och `Pollen` markerar last. L och R avser djurets sidor. Fästena är tomma noder. Anpassa bäcken, fotstöd, räckvidd och sadel efter karaktärens längd. Se [M-02](../../../docs/MOUNTS.md#m-02) för bärighet, fall och kontroll vid serverbyte.

```gdscript
# Exempel på en fristående Node3D i galleriprojektet.
extends Node3D
const FaunaPose := preload("res://fauna/pose.gd")
var animal := preload("res://fauna/Bellowram.glb").instantiate() as Node3D
var clock := 0.0

func _ready() -> void:
    add_child(animal)
    var seat := animal.find_child("Seat1", true, false) as Node3D
    assert(seat != null)

func _process(delta: float) -> void:
    clock += delta
    FaunaPose.pose(animal, clock)
```

[pose.gd](pose.gd) visar små rörelser från absolut tid i sekunder. Anropa med 0 för viloläge. Funktionen hittar leder vid körning och är avsedd för enstaka visningsfigurer. Hämta referenserna en gång per djur i en större scen. Galleriet får aldrig utlösa ett rop, en attack eller ett språng i simuleringen.

Modellerna saknar skelett med vikter, gångcykler, kollision, ljud, LOD-varianter och beteendekod. Mät överlappande leder i rörelse, särskilt vid extrem vridning. Ge angrepp och vägrande djur egna förvarningar enligt [ART_DIRECTION](../../../docs/ART_DIRECTION.md) och [MOUNTS](../../../docs/MOUNTS.md).

## Återskapa och kontrollera

Kör [build.py](build.py) i denna katalog med Blender 4.3.2. Skriptet tömmer den aktuella Blender-scenen och skriver över respektive GLB. Starta en ny bakgrundsprocess. Utelämna `-- Bellowram` för alla 16.

```sh
blender -b --factory-startup --python-exit-code 1 --python build.py -- Bellowram
```

I Blender anges punkterna i ordningen framåt, vänster, uppåt. Skriptet omvandlar dem till Blenders koordinater vid modellbygget. En ändrad längd kan kräva att även fästena justeras. Efter ändring, läs tillbaka GLB och jämför mått, färger, triangelantal och fästen. Prova samma tid två gånger och avsluta i viloläge i Godot. Bekräfta att fästena följer rätt kroppsdel.

