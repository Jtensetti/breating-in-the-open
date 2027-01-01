# Veyr · Modellarkiv 1.5.1

[Animated field studies · 21 rigs and 48 clips](fauna/animated/README.md) · [Resident variations](../veyr-wardrobe-3d/crowd/README.md) · [Asset tools](asset-tools.md)

[![Sexton djur i Veyr, renderade från GLB](renders/fauna.webp)](fauna/README.md)

**39 nya modeller** i ett fristående Godot 4.8-projekt. Klicka på en bild för att gå till mått, delar, rörelser och källkod. Renderingar från Blender visar geometri och färg i studioljus. Kameran i det riktiga spelet, terrängen, atmosfären och skuggorna behöver egna prov.

| Samling | GLB | Fästen | Prova först |
|---|---:|---:|---|
| [Människor](people/README.md) | 11 | 22 | Jämför de fyra utrustningarna mot [H](../../docs/STORYBOARD.md#h) och flytta en lykta mellan händer. |
| [Djur](fauna/README.md) | 16 | 28 | Ställ resenärens mått mot Orrumbels rygg. Kontrollera de två hornens frigång på Bellowram. [I](../../docs/STORYBOARD.md#i) |
| [Föremål](props/README.md) | 12 | 40 | Flytta kläppen vid upphängningen. Följ mjölet från säckens söm till gallret. [B–D](../../docs/STORYBOARD.md#b) |

De två tidigare modellerna [Pibble och The Tuning Gate](../veyr-study/) är kvar i sin egen studie. De räknas inte in i de 39. SkyBell är en separat mindre klocka för att undersöka fästen och kontakt. Behåll portens egna mått.

## Se modellerna

Kör från repots rot med Godot 4.8 på sökvägen eller öppna [project.godot](project.godot) i redigeraren och tryck F5. Det behövs ingen server, ingen Rust-kompilering och inga tillägg. Galleriet läser GLB direkt från disken.

```sh
godot --path design/veyr-kit
godot --path design/veyr-kit -- --model Orrumbel --sockets --still
godot --path design/veyr-kit -- --model Weaver --clean
```

| Handling | Kontroll |
|---|---|
| Byt samling och modell | 1, 2, 3 eller Tab. Klicka på ett namn, eller byt med Q/E och upp/ned. Rulla över namnlistan för att visa fler. |
| Undersök kontur och höjd | Dra med vänster musknapp eller använd vänster/höger. W/S lutar. Dra med höger- eller mittknapp för att flytta. Hjul eller +/− zoomar. R återställer. |
| Läs fästen och storlek | F visar fästena. Måtten är bredd, höjd och djup i meter i grundposen. Arkivet ramar in varje kropp för sig. Använd skalstocken när två kroppar jämförs. |
| Vila, ren bild, avsluta | Mellanslag växlar mellan grundpose och vilorörelse för djur och människor. H visar eller döljer gränssnittet. Esc lämnar ren visning eller avslutar. |

[![Ward, Weaver, Windshot, Steamer och Mara Finch](renders/people0.webp)](people/README.md)
[![Nella Voss, Bram Oakes, Edda Quill, Tallis Reed och Edwin Rook](renders/people1.webp)](people/README.md)

## Från bild till scen

| Spelprov | Sätt fram | Kontrollera också |
|---|---|---|
| EC-01–02 · SC-01–03 | Traveler, MaraFinch, AppleStall, WindSail, SkyBell. Hämta Pibble separat. | Släpp ett äpple i förtid. En kropp kan skymma utsikten eller hindra ett slag. |
| EC-03 · SC-04–05 | Brindlehorn, RoadBasket, NellaVoss, FlourSack, BrokenCart | Kontrollera bärläge, vagnens lösa hjul, säckens Spill och öppen väg genom vinddraget. |
| EC-04–05 · SC-08, 10, 12 | EddaQuill, FerryChair, TallisReed, RedLantern, Bellowram | Både handsignalen och överlämningen måste gå att se även om en person redan har ett verktyg. |
| EC-08 · SC-14 | BramOakes, BrokenCart, SealedCrate | Visa ett brott vid BreakPoint först efter rätt besked. En lös hjulaxel räcker aldrig för att bevisa svek. |
| EC-09–11 · SC-15, 17–18 | SurveyPipes, CopperBasin, LongTable, EdwinRook | Färre än fyra arbetande rör, tom skål, ledig plats. Låt det gå att vända innan måltiden. |

[![Tolv föremål med fästen för händer, last och miljö](renders/props.webp)](props/README.md)

## Koppla ett utseende till klienten

[Modellkatalogen](catalog.json) binder sökväg till originalfilens SHA-256, trianglar, namngivna fästpunkter, relevant spelregel och en bild att jämföra stämning eller funktion med. Bilden i `context_plate` kan visa miljön där en art prövas. `name` är modellens tekniska namn, inte en översättningstabell. Exempelvis skriver spelet **Cradle Ray**. Ett tomt `mount_kind` ger ingen ny post i serverns register.

- [modeller.rs](../../klient/src/modeller.rs) bygger i dag nät i Rust. Behåll det befintliga alternativet i en jämförelse. För en närbild kan du importera en vald GLB under Godots spelrot och instansiera en PackedScene under en separat utseendenod. Återanvänd samma inlästa resurs och ge varje kropp en egen instans. Kopiera aldrig arkivets project.godot över spelets.
- De fyra provbärarna motsvarar klädval 1 Ward, 2 Weaver, 3 Windshot och 4 Steamer. Traveler kan prövas som vardagsklädsel 0. De sju tidigare sorterna 10–16 kopplas enligt [M-01](../../docs/MOUNTS.md#m-01). Behåll de numeriska värdena när filnamnen byts. Spelarens identitet, kropp och skolning beslutas på annat håll.
- En enhet är en meter. +Y uppåt, +Z framåt, lägsta punkt vid noll. Vrid utseendenoden ett halvt varv runt Y för en bärare som går mot −Z. Låt serverns transform och kollisionsvolym vara kvar på föräldern. Bevara `COLOR_0`. Undvik dubbla transformuppdateringar i både rörelsekod och animationskod.
- Kropparna har stela leder. 27 har korta provrörelser med absolut tid. De 12 föremålen är statiska med namngivna delar. Riggar med vikter, gång och strid, kontakt mot mark, tyg, LOD, kollision och beteenden återstår. Mät särskilt antalet anrop för alla små nät hos 200 deltagare. [A-07](../../docs/ART_DIRECTION.md) avgör om formen duger i spel.

### Lykta från en hand till en annan

[attachment.gd](attachment.gd) riktar in ett lokalt handtag i ett tomt fäste. [try_grip.gd](try_grip.gd) använder riktiga PackedScene-instanser av Traveler och RedLantern. Provet försöker lämna över till en upptagen hand, försöker sedan med en ledig och kontrollerar att lyktan stannar i samma världsläge när den släpps. Den visuella demonstrationen körs utan ägarbyte i något spel.

```gdscript
# Inuti en Node3D i arkivet. Alla instanser ligger redan i trädet.
const Grip := preload("res://attachment.gd")

func show_pickup(traveler: Node3D, lantern: Node3D) -> bool:
    var palm := traveler.find_child("GripR", true, false) as Node3D
    var handle := lantern.find_child("Grip", true, false) as Node3D
    return Grip.connect_visual(lantern, handle, palm)
```

Slå upp fästena en gång per modell. Prova andra orienteringar och kontrollera fingrar mot bygel. I spel måste avstånd, tillåtelse och last vara avgjorda före överlämning. Låt simuleringen ge hastighet och ägare vid släpp. Ett fäste i galleriet ger ingen sådan behörighet.

## Kör om kontrollerna

```sh
godot --headless --path design/veyr-kit --script check.gd
godot --headless --path design/veyr-kit --import
godot --headless --path design/veyr-kit --script try_grip.gd
godot --headless --path design/veyr-kit --quit-after 8 -- --model Bellowram --sockets
```

[check.gd](check.gd) läser alla filer, jämför med katalogen, kontrollerar färger, markplan, fästpunkter och antal trianglar. Den provar både upprepad tid och återgång till grundpose. Utgångsläget är **106 590 trianglar** för en av varje modell. Det är en inventering, ingen uppmätt bildtid. Körproven utan grafikfönster bedömer varken skuggor eller spelkänsla.

Blenderkällor och ombyggnad beskrivs i respektive samling. Använd en separat Blenderprocess för varje skript. Bygg om kontaktbilder, kontrollera mått och uppdatera ändrade poster i katalogen vid avsiktlig ny geometri. Spara inte lokala Godot-cachefiler i grenen.

[![Traveler, Mara Finch, Nella Voss, Edda Quill och Tallis Reed](renders/people2.webp)](people/README.md)
