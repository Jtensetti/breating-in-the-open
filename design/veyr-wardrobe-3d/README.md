# Veyr · Character studies in Blender

**[All available figures and production status](production/index.md)** · [How to add a model](production/README.md) · [Finishing and motion](production/HANDOFF.md)

## Original eight at one scale

[Wardrobe atlas](../veyr-wardrobe/README.md) · [Blender scene](Veyr.blend) · [Model files](blend/) · [Godot exports](glb/) · [Build and verification](BUILD.md)

[![Eight figures at a common scale. Skeld Watch and Stormkin above Hearthbound and Merefolk.](renders/collection.jpg)](renders/collection.jpg)

Open **[Veyr.blend](Veyr.blend)** with the [blend](blend/) folder beside it to see the original eight. To edit one character, open its individual Blender file below. Each one works on its own and includes a portrait camera and lights. Press **F12** to render it.

These are static costume studies. The scene uses one common scale. The four-view sheets frame each figure separately, from front to left-facing profile, back and right-facing profile. All four views come from one mesh assembly.

| Faction | People | Reference | 3D files | Four views | Height | Parts | Triangles |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| Skeld Watch | Bearfolk | [V108](../veyr-wardrobe/plates/V108.md) | [Blend](blend/V108.blend) · [GLB](glb/V108.glb) | [The Cold Store by the Harbour](renders/V108.png) | 2.12 m | 27 | 116,998 |
| Skeld Watch | Knytlings | [V110](../veyr-wardrobe/plates/V110.md) | [Blend](blend/V110.blend) · [GLB](glb/V110.glb) | [The Lift Mechanic](renders/V110.png) | 1.16 m | 22 | 107,260 |
| Stormkin | Foxfolk | [V207](../veyr-wardrobe/plates/V207.md) | [Blend](blend/V207.blend) · [GLB](glb/V207.glb) | [The Dust Rider](renders/V207.png) | 1.75 m | 17 | 87,284 |
| Stormkin | Birdfolk | [V214](../veyr-wardrobe/plates/V214.md) | [Blend](blend/V214.blend) · [GLB](glb/V214.glb) | [The Wind Reader](renders/V214.png) | 2.13 m | 19 | 128,396 |
| Hearthbound | Wingfolk | [V303](../veyr-wardrobe/plates/V303.md) | [Blend](blend/V303.blend) · [GLB](glb/V303.glb) | [The Basket Dancer](renders/V303.png) | 1.71 m | 28 | 146,998 |
| Hearthbound | Shadowfolk | [V304](../veyr-wardrobe/plates/V304.md) | [Blend](blend/V304.blend) · [GLB](glb/V304.glb) | [The Candle Maker](renders/V304.png) | 1.59 m | 23 | 148,622 |
| Merefolk | Elves | [142](../veyr-wardrobe/plates/142.md) | [Blend](blend/142.blend) · [GLB](glb/142.glb) | [Bells of Remembrance](renders/142.png) | 1.89 m | 12 | 72,526 |
| Merefolk | Hornfolk | [V405](../veyr-wardrobe/plates/V405.md) | [Blend](blend/V405.blend) · [GLB](glb/V405.glb) | [The Copper Heiress](renders/V405.png) | 1.82 m | 17 | 156,972 |

Heights include boots, hats, horns and pennants. They describe the particular models here. The [catalogue](catalog.json) gives the full section lists and measurements. All eight peoples appear in the clothes of every faction in the [illustrated atlas](../veyr-wardrobe/index.md).

## From drawing to volume

The selection pairs two different bodies from each faction. A shared cut or construction detail should still identify the pair when a player turns away from the camera. The four comparisons below use no illuminated marker.

### Skeld Watch · Skeld

**V108 · The Cold Store by the Harbour** &nbsp; [Original drawing](../veyr-wardrobe/plates/V108.md) · [Blender](blend/V108.blend) · [GLB](glb/V108.glb) · [Source](src/v108.py)

[![Brown bear in a pale insulated suit with a navy cap and orange tool cases, shown in four views.](renders/V108.png)](renders/V108.png)

On the cold-store worker, the largest unbroken volume runs from collar to belt. Each arm narrows abruptly into black bellows between two padded shells. From behind, orange tool cases sit clear of the short tail. Inspect the gap at the inner elbow first when fitting a bent-arm pose.

**V110 · The Lift Mechanic** &nbsp; [Original drawing](../veyr-wardrobe/plates/V110.md) · [Blender](blend/V110.blend) · [GLB](glb/V110.glb) · [Source](src/v110.py)

[![Green mechanic with goggles, a metal arm and a curled tail, shown in four views.](renders/V110.png)](renders/V110.png)

The mechanic keeps the same abrupt change from soft cloth to rigid hardware at a much smaller scale. A diagonal strap takes the satchel to the front, freeing the lower back for the curled tail. The metal hand and forearm form a separate section from the shoulder and elbow. The coils on the legs are static geometry.

### Stormkin · Tavara

**V207 · The Dust Rider** &nbsp; [Original drawing](../veyr-wardrobe/plates/V207.md) · [Blender](blend/V207.blend) · [GLB](glb/V207.glb) · [Source](src/v207.py)

[![Fox rider with a raised brim, embroidered riding jacket and red brush, shown in four views.](renders/V207.png)](renders/V207.png)

The line from ear to upturned brim has to work in profile. The hat, the two ears and the chin cord are separate forms. A split jacket follows the curve of the breeches around the root of the brush. Behind the rider, the paired cornflowers sit just high enough to stay visible above the tail.

**V214 · The Wind Reader** &nbsp; [Original drawing](../veyr-wardrobe/plates/V214.md) · [Blender](blend/V214.blend) · [GLB](glb/V214.glb) · [Source](src/v214.py)

[![Long-billed traveller in a double-brimmed hat with wind pennants, shown in four views.](renders/V214.png)](renders/V214.png)

The rider’s swept brim becomes two open levels of straw. Six pennants share one wind direction. At ground level the feet spread into bare talons, so the greaves end above the toes. Measure the player’s sightline at the eyes. Counting the pennants adds a substantial amount to the apparent height.

### Hearthbound · Kharoven

**V303 · The Basket Dancer** &nbsp; [Original drawing](../veyr-wardrobe/plates/V303.md) · [Blender](blend/V303.blend) · [GLB](glb/V303.glb) · [Source](src/v303.py)

[![Winged dancer with an open woven skirt and tiered sleeves, shown in four views.](renders/V303.png)](renders/V303.png)

Four translucent wings spring from their own sockets above the crossed skirt bands. The open grid under the apron is built from raised strips so its depth survives a turn. In the rear view the lattice shows through the wings. Check sorting against a dark background before deciding how to shade the membranes in motion.

**V304 · The Candle Maker** &nbsp; [Original drawing](../veyr-wardrobe/plates/V304.md) · [Blender](blend/V304.blend) · [GLB](glb/V304.glb) · [Source](src/v304.py)

[![Masked candle maker in a double ruff and gathered trousers, shown in four views.](renders/V304.png)](renders/V304.png)

The original views disagree about the back of the hood. This model keeps it raised around the ivory mask and the double ruff. The ankle braids, apron stripe and scalloped border are individual pieces, following the idea that a candle maker can replace just the fabric spoiled by wax.

### Merefolk · Merrowen

**142 · Bells of Remembrance** &nbsp; [Original drawing](../veyr-wardrobe/plates/142.md) · [Blender](blend/142.blend) · [GLB](glb/142.glb) · [Source](src/m142.py)

[![White-haired elf in a dark blue coat with a single embroidered mantle, shown in four views.](renders/142.png)](renders/142.png)

One shoulder carries most of the ceremonial cloth. The enlarged spray of leaves repeats the small stems on the coat at a scale that reads across the procession. The white plait travels down beside the mantle. The five horizontal fasteners give a clear measure of the torso’s angle in a bow.

**V405 · The Copper Heiress** &nbsp; [Original drawing](../veyr-wardrobe/plates/V405.md) · [Blender](blend/V405.blend) · [GLB](glb/V405.glb) · [Source](src/v405.py)

[![Horned heiress in a copper coat with a layered train, shown in four views.](renders/V405.png)](renders/V405.png)

The wire edging follows six stepped flounces on each side. The two banks and both linings can be isolated independently, with a central opening for the boots. A smaller version of the repeated edge appears on the horns. Test a stair step before committing to a cloth rig, since the low back hem has very little clearance.

## Before animation

The active game does not load these studies. Each figure is assembled from named mesh sections with material colours and modelled trim. Some fabric, hair and ornamental surfaces overlap or have a single skin. Inspect those junctions when changing poses. Production work still includes deformation topology, UVs and texture baking, a skeleton, weights, animation, collision and distance variants. [Build notes and checks](BUILD.md) describe what has been tested.
