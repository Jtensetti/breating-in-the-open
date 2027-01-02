# Painted light and a living world · Stage 4

31 December 2026 · working branch `development/veyr-stage-4-light` · [Production order](ETAPPER.md) · [Art direction](ART_DIRECTION.md) · [Streaming and graphics](STREAMING.md)

![Kite's End in low sun](stage4/sunpath.jpg)

Light, sky, surfaces and drifting particles, followed by climate air, town windows, wildlife, townsfolk and mobs across the whole continent. It brings the running game closer to the [concept art](art) and keeps the renderer. The rules of play are unchanged. The outer reaches gain new server creatures.

## What to look for

| Where | What changed |
|---|---|
| Sky | Painted cloud banks with a lit side and a violet side. Cumulus over the lowlands, mountains and heaped banks around the High Drift. Peach and violet at dawn and dusk. Round stars and a moon with a halo after dark. |
| Shade | Sunlight falls in two tones with a short warm passage. Shade takes blue-violet from the sky above and warmth from the ground below. |
| Ground, stone, plaster, bark | Broken brushwork that varies tone within the pigment. It settles to flat colour with distance. |
| Meadow | A skirt of low blades joins the tufts. Blades glow when the sun is behind them. |
| Water | Thin painted strokes and sun glints replace much of the white foam. |
| Low sun | Shafts of light where the sun stands between leaves and roofs. |
| Air | Seed fluff that shows against the sun, a few slow insects over the grass at night. Ash tones near Old Kettle, frost tones in the north. |
| Night | Moonlit surfaces lose hue and keep shape. Windows glow and the four nearest doorways spill light onto the path. |

![The previous look on the left, this pass on the right](stage4/before-after.jpg)

Every light has a source in the world: sun, moon, sky, ground, a window or an insect. No particle marks an item, and the dust leaves no trail.

## Grown forms, 2 January 2027

The owner found the concept images softer, less blocky and more rolling than the game, and named the firs, the bare trees, the flowers and the stones in the walls. This pass changes shapes first and shading second.

![The game before this pass and after it, same cameras](production/evidence/organic-before-after.jpg)

| Where | What changed |
|---|---|
| Land | Long folds run through open country and die out 45 m before a surveyed town, see [swell.rs](../karna/src/varld/swell.rs). Layered hills close the horizon. |
| Firs | Whorls of separate boughs that sag and lift at the tip, no two alike, with a torn fringe of needles. Trees that stand in snow carry it along each bough. The stacked cones are gone. |
| Broadleaf trees | Sprays of leaves root inside the crown and fray to nothing at the tip, so the outline is leaves and not the edge of a face. |
| Bare trees | The thinned trees of the ash and salt lands keep leaves at the ends of forked limbs. Standing dead trunks carry two living limbs and a sleeve of ivy. |
| Flowers and herbs | A leaf has a belly, a bent tip and a dark stalk. Heather and willowherb are spikes of small bells. Meadow petals are cut round. Blades of grass are narrower near the eye. |
| Walls of the villages | Every stone has its own length, worn upper corners, rounded edges and a shaded bed. Damp darkens the foot of a wall and moss takes the lowest stones. |
| Boulders | Rounded by many random planes, see [stone.rs](../klient/src/modeller/stone.rs). |
| Water | Mirrors its bank. The surface no longer races when the wind changes, because the client sums the way travelled and no longer multiplies wind by the clock. |
| Air | Seven flocks of birds by day in dry weather. |

The renderer is still Compatibility, which has no ray tracing, no fog with volume and no true scattering inside a surface. The list below says what each technique is here.

| Technique | In the game |
|---|---|
| Procedural noise | Yes. Land, stones, boughs, leaves and paint |
| Normal and roughness | Relief and wear computed in the shader from the painted texture. There are no separate map files |
| Ambient occlusion | Yes, screen-space, on medium and high. It is a mild effect under eaves and in joints |
| HDRI sky | No photograph. The painted sky sets the colour of sky and ground light |
| Soft shadows | Yes, filtered shadow edges |
| Planar reflection | A screen-space mirror. What is outside the picture is not reflected |
| Subsurface scattering | Look-alike. Leaves, blades and crowns let the sun through from behind |
| Particles | Yes. Seeds, insects, flakes, ash, rain, smoke and steam |
| Volumetric light | Look-alike. Shafts are drawn over the picture from the sun's place |
| Motion blur | At high speed only, at the edges of the picture |
| Colour grade | Yes |

The close-ups in the picture, whose names begin with c, were taken halfway through this pass. The others show the game before it.

### Frame times, 2 January 2027

Same MacBook, 1280 × 720, medium, no frame limit, three seconds per view.

| View | Median | Slowest 5% |
|---|---:|---:|
| Old Kettle, street (before contact shade) | 22.9 ms | 24.3 ms |
| Brindlewick | 23.2 ms | 24.5 ms |
| Reedle, street | 22.8 ms | 27.5 ms |
| Kite's End | 25.8 ms | 27.7 ms |
| Jungle | 28.5 ms | 29.2 ms |

The jungle cost 24.1 ms earlier the same day. Drawing both sides of the leaves is most of the rise. Leaves are now single sheets, which were faster in both paired runs that finished on a busy computer, but the jungle has not been timed again on a calm one.

Sixteen minutes with automatic detail on ended at a median of 27.4 ms and a slowest twentieth of 37.7 ms in the jungle, and 20.0 and 29.6 ms at Kite's End. A backup, a cloud sync and Messages ran at the same time, and the window was covered for much of the run. **The jungle therefore does not yet meet the limit of 33 ms.** With automatic detail off it reached 48 ms. Contact shade is the first thing automatic detail gives up.

### Tests, 2 January 2027

Rust: 750 passed, 0 failed, 35 opt-in tests not run. The client library ran again after the last change. Client run: 1,236 of 1,236. Scenes: 26, where `acoustics` failed once beside two others and then passed three times, once beside two others. Six scenes and the client run were repeated on the final version. Shaders: 33 variants without errors.

## The world beyond home

![Bearfolk in snow, Hornfolk and Foxfolk in salt, Birdfolk on soot, a Foxfolk walker in damp woods](stage4/townsfolk.jpg)

| Part | What is there now |
|---|---|
| Climate | Frost, dry salt, soot and damp each set their own horizon, sky, sunlight, haze, cloud cover and drifting matter. The field that lays the ground also decides the air. Far ridges carry real ground colours. |
| Windows | Town houses have glass by day. Some are lit after dark. |
| Wildlife | All 39 species in the [bestiary](BESTIARY.md) have a body and a gait. Their herds follow climate, ground, water and layer. Every client works out the same herd from the shared clock, so crossing a border never duplicates one. |
| Townsfolk | The 213 wardrobe characters walk the lanes, stand in doorways and talk in pairs. They dress for the climate, and most go home at night. Two people in the same outfit differ in frame, face, hair, beard, marks, age, posture, weave and how worn their clothes are. |
| Mobs and mounts | Every outer surface cell can wake with mounts to win over, or with a hunting pack far from any door. The server owns them. |
| Great creatures | One boss in each climate, at least 130 m from a lane or house: Old Nine Winters in the frost, The Glasswright on the salt, The Slag Reeve in the soot and Mother Verdigris in the damp. They keep the Bellows Widow's rules, with a 40 m yard and a 30 minute absence after a defeat. |

![Old Nine Winters, The Glasswright, The Slag Reeve and Mother Verdigris](stage4/great-creatures.jpg)

These are screenshots from the running client. The review tool stood the great creatures at their real server positions. We have not yet photographed them in a live session.

**What the crowd cannot do.** Wildlife is drawn by the client and has no drops or saved state. Townsfolk in the 20 outer towns keep a home, a trade and a day. They talk, trade and remember a traveller. They still have no collision, and passers-by in the older towns are drawn without a home. The great creatures share one body in four materials and use the attacks of the existing raid bosses.

## Inside the nine halls

Each dungeon and raid hall has its own stone, light and fittings, built in `klient/src/halls.rs` with its sky in `spel/skript/huvud.gd`. The dressing never collides and a test keeps it out of every doorway and walkway. The four dungeons carry the most detail. The raid arenas stay plainer so their warnings can be read.

The five great creatures gather and strike in eleven different ways, each with its own voice. Four of them still share one body. A friend who steps in front of the lens disappears until the view is clear.

## Weather

![Dry and wet, indoors and out, still air and wind, snow](production/evidence/weather.jpg)

Rain falls where the shared rules say it does, in Godot and on the server alike. The sky turns slate, the sun loses its edge and the drops lean with the world's breath. [rain.gdshader](../spel/skuggor/rain.gdshader) keeps them in a box around the camera and out of every roof the traveller is under. Reduced motion and the low setting thin them out.

- Residents finish their errand indoors while it rains and go out again when it has passed. Passers-by in the older towns keep walking.
- Coats darken and shine when wet. Snow and ash settle on shoulders, hats and boots, on the traveller as well.
- Skirts, coat tails, cloaks and bags on the 213 residents swing with the wind and with their own walk. The push is turned along the body so cloth never passes through a leg. It happens in the figure's shader, with no simulation per person.
- Each of the four kinds of clothing has its own sound at every step: ore rings, reed rustles, frostglass chimes and the heavy coat creaks.

## Where it lives

- [atmosphere.gd](../spel/skript/atmosphere.gd) turns the hour, weather and region into fill light, cloud shade, glow, colour grade, dust, sun shafts and window light. [huvud.gd](../spel/skript/huvud.gd) still decides the hour and the weather.
- [ljus.gdshaderinc](../spel/skuggor/ljus.gdshaderinc) holds the shared treatment. `malat` lights a surface, `ute` adds cloud shade and night, `penslat` adds brushwork. Use these in new materials instead of a local lighting model.
- [make_textures.gd](../tools/paint/make_textures.gd) paints `paint.png` and `clouds.png` from fixed seeds. No outside image is involved. Repaint them with `godot --headless --path spel --script "$PWD/tools/paint/make_textures.gd"`.
- [critters.rs](../klient/src/critters.rs) places the herds and [fauna.rs](../klient/src/fauna.rs) builds the bodies. [ranges.rs](../klient/src/horizon/ranges.rs) colours the far ridges.
- [residents.rs](../klient/src/residents.rs) decides who is out and where. [residents.gd](../spel/skript/residents.gd) loads and draws them.
- [bake.gd](../tools/residents/bake.gd) turns the wardrobe GLB files into the 51 MB in `spel/residents/`. Bodies come from the 40 m mesh. That mesh has lost most eyes and mouths, so heads come from `rigged/`. Run it again when the design branch changes a character, then once with `index`. The index also holds each character's nose, skin and hair colour, which [resident.gdshader](../spel/skuggor/resident.gdshader) needs to place scars, beards and grey hair.
- [reach.rs](../server/src/innehall/reach.rs) places outer mobs, mounts and great creatures.
- `max_lights_per_object` rises from 8 to 12 to leave room for the window lights.

Caves, halls and flooded workings opt out of the outdoor fill, cloud shade, dust and shafts. Rooms own their light there.

## Settings

| Setting | Effect on this pass |
|---|---|
| Low | No glow, dust or sun shafts. Painted sky, shade, brushwork and window light remain. Up to 14 townsfolk. |
| Medium | Glow, sun shafts and 380 motes. Up to 28 townsfolk. |
| High | Glow, sun shafts and 700 motes. Up to 48 townsfolk. |
| Reduced motion | No dust or insects at any level. |

The interface has its own layer. Glow and shafts do not touch it.

## Technical results

MacBook with Apple A18 Pro and 8 GB memory, macOS, Compatibility renderer, 1280 × 720, no VSync or frame cap, current client, two seconds per view, one run. Other programs were running.

| View | Medium, median | Medium, slowest 5% | Low with reduced motion, median |
|---|---:|---:|---:|
| Kite's End, morning | 24.5 ms | 24.8 ms | 14.8 ms |
| Kite's End, warm light | 30.7 ms | 35.6 ms | 14.4 ms |
| Kite's End, into low sun | 33.5 ms | 38.0 ms | 9.9 ms |
| Calipers, salt town | 25.5 ms | 39.3 ms | 11.4 ms |
| Shipbreakers, damp town in woods | 30.9 ms | 31.4 ms | 16.4 ms |
| Frost shore | 23.3 ms | 27.7 ms | 11.4 ms |

**Medium runs at about 30 to 45 frames a second here and does not reach 60. Low stays near or above 60.** Repeated medium runs in the same place differed by up to 4 ms.

Shipbreakers first took 54.4 ms. Distant grass and herbs now thin out, herbs cast no shadow, and near woods are cut into quarters. That took the view from 7.1 to 3.4 million triangles. Hiding the townsfolk changed the two towns by 1.0 ms or less. The shadowed sun is the largest remaining cost. Switching it off roughly halved both views before this change.

### Tests, 31 December 2026

| Check | Result |
|---|---|
| Rust tests, whole workspace | 682 passed, 0 failed, 33 opt-in tests not run |
| Client run against a local server | 1,225 of 1,225 checks |
| Server scenarios | 7 of 8 passed side by side. The combat scenario missed one timed blow there and passed 14 of 14 in three runs on its own. |
| Godot test scenes | 23 of 25 passed |
| Shader files | 22 compiled without errors |
| Game text and player cap | 0 errors, 0 unclassified limits |

Two scenes fail: `estates` reports six duplicated lots or services, and `workshops` expects 72 shop signs where the map has 89. Both read the town map in `karna`, which this pass leaves alone.

`tools/verify.sh` needs Linux and has **not** been run. The packaged playthrough, the thousand-player load test, the dungeon and raid runs and the Windows build remain untested here.

### Earlier comparison with an older client

The first light pass was compared with the previous look on the prebuilt client of revision `a383312`, 28 December 2026. It cost **about 3 ms per frame** in the morning and at night, and 1 to 2 ms into low sun. The before-and-after picture above comes from that comparison.

## Still open

- Run `tools/verify.sh` on Linux from a clean clone.
- Bring the medium setting to 60 frames a second. Start with the cost of the shadowed sun.
- Fix the two failing scenes together with the town map.
- Give each great creature its own body.
- Wildlife in The Underfold and swimmers have not been reviewed in pictures. Sails, kites and court glass keep their own lighting.
- Check fights and warnings against the new light, particularly at night and into low sun.
- Measure memory, a long ride, Windows and Linux.
- Planar reflections and light in the steam of The Bellfoundry remain [untested proposals](SENARE.md).
- No player has tested this pass. The concept images were a visual reference and are not evidence of how the game looks.

## Ground that shows what happened to it

Water, frost and fire leave a mark on the ground. The marks used to be hard two-metre squares, and on paved squares they lay hidden under the stones. They now sit on top of laid stone, run together with neighbours of their own kind and break up along every other side. Frost on land has a ragged rim. Ice on water stays a square slab, because its edge is what a traveller stands on.

Paved ground is a rule in `streets::paved`, and the sides of a patch travel in one colour channel, see `surface::sides` and `skuggor/falt.gdshaderinc`.

The dark smoke around choking creatures was thick enough to hide a leader. It is thinner and lighter now.

Three pilots play this in the client by ordinary input. `nature` wets, freezes, thaws, burns and steams ten kinds of ground around the home villages. `mounts` wins and rides three animals. `river` finds a spring and follows its water to the sea.

A whistle used to add one more animal each time. An owner now has one mount in the world.

## Snow, ash and lamps

Snow lies on trees and roofs in the cold lands, and ash does the same in the volcanic ones. The climate at the camera sets how much, so a wide view across a border shares one amount. Town roofs carry their own surface, `ROOF` in [bygg.rs](../klient/src/bygg.rs), which keeps snow off every floor. Windows in the Underfold are always lit.

Two interleaved runs of six views showed no added frame time.

## Rooms

Every room in a town now shows what it is for. Tools hang in a smithy, herbs and shelves in a market, banners in a palace, and coats and pictures in a home. [dress.rs](../klient/src/modeller/towns/dress.rs) hangs them on real wall between windows and furniture. They are thin and need no collision. Their mesh is separate and disappears 44 m from the middle of its block, so a street keeps its old triangle budget.

The floors of the largest rooms are still bare.

## Films

Add `film=<folder>` to any pilot and [film.gd](../spel/prov/film.gd) saves what the player sees at its true pace. [film.swift](../tools/film.swift) turns the pictures into an MP4 on macOS. The `motion` pilot goes through every ordinary movement from the side. `resident see=EAT` or `see=CARRY` waits for somebody at a meal or on the way home from a shop. `film_at=boss` records only while a leader is in sight.

Residents have eight clips. At a meal they hold a bowl. After a shop they carry a basket home.
