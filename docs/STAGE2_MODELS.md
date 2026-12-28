# Stage 2 · Characters, wings and mechanisms in the engine

## What the client draws

The older client assembled players, animals and equipment from simple shapes. Model studies lived in separate viewer projects. [klient/src/kit.rs](../klient/src/kit.rs) now uses the original studies in the main client. When a character type first appears, the client creates a shared surface for each outfit, tool or species at each detail level. Matching forms share a MultiMesh. Each instance needs position, rotation, colour, gait phase, speed, posture and hand motion.

The 18 files remain alongside their originals in the design directory. Rust embeds them at compile time. Rebuild the client library after replacing a GLB. The reader handles only the studies' export profile, locally translated nodes, triangles with 8- or 16-bit indices and floating-point positions and normals. Colour comes from the material and any vertex colours. World and save data can never supply filenames or GLB input. Tests must catch exports that break this profile.

| Source | In the game |
|---|---|
| [Traveler and four outfits](../design/veyr-kit/people/README.md) | The same head, hands, scarf and grip survive outfit changes. Upper arm and forearm have separate joints. Arm buckles and bands on the shaft show rank. The preview scarf colour applies to the local client. |
| Mara Finch, Nella Voss, Tallis Reed, Bram Oakes, Edda Quill | Distinct silhouettes and hand tools replace generic armour. The original build shared name keys across its two languages. Toma Rill still uses an outfit from the role system. |
| [Seven animals](../design/veyr-kit/fauna/README.md) | Orrumbel, Siltwhale, Brindlehorn, Copperjaw, Gullump, Skerrick and Bellowram have articulated parts. The server seat sets rider height. Bellowram gains a high saddle when carrying a rider. |
| [Pibble](../design/veyr-study/Pibble.glb) | 33 cm, a tail, blinking, paws and three layers of back fur. The study's loose stone is omitted. Only actual brook stones appear in Pibble's arms. |
| [Wing](../klient/src/modeller.rs) | Two handles within reach of the extended arms, leather straps, fittings, curved spars and a moving fabric trailing edge. Hands are free of weapons during climbing, swimming and gliding. |

The [shader](../spel/skuggor/figur.gdshader) rotates parts about their attachment points. GLB colour is linear. The reader converts it to the same sRGB palette generated meshes use in `CUSTOM1`. Both then use the same lighting function. The weave follows the rest pose. Metal catches a narrow highlight. The free end of the scarf responds to wind at the player's coordinates.

[H3](plates/H3.webp) shows a bow. The current equipment entry is Wind Spear, which increases melee reach, so the client displays the spear. A working bow, arrow in hand and projectile physics remain outstanding. Head, skin and body still cannot be selected independently. The articulated rig uses rigid parts. Fingers, foot placement on uneven ground and contact with every riding seat need close-up tests.

## Tools in hand

New players start empty-handed. An equipped weapon rests on the back when idle. Tab cycles through the order below. Q gathers material from a source within reach and selects the right tool. Right-click uses it. Players see their own container contents. Other players and companions show their selected tool and when they use or fill it over the network. Observers do not see exact quantities.

| Selection | Tool | Distinguishing features in motion |
|---|---|---|
| 0 | Empty hands | Hands stay free until the player grips, strikes or parries. |
| 1 | Hand bellows | Pleated leather compresses between two green plates. Air leaves the brass nozzle. |
| 2 | Ember tongs | Two iron arms and copper jaws with a visible coal when loaded. |
| 3 | Water bottle | Blue ceramic with a carrying strap and a bright water surface in the neck. |
| 4 | Ice scoop | Broad, open scoop with a reinforced cutting edge. Ice shows above the rim. |
| 5 | Capacitor | Copper winding and insulators with two contact pins. A charged core glows purple. |

[Tool meshes](../klient/src/verktyg.rs) have three detail levels. The extended right hand reaches 32.8 cm to the side, 1.14 m above foot level and 41 cm forwards. The tool extends another 27 cm. On use, [particles](../klient/src/effekter.rs) take their origin, velocity and maximum flight time from the server's `Hande::Puff`. They share the server's [gravity and trajectory calculation](../karna/src/verktyg.rs). Rejected attempts create no local effect.

For early impacts, `Hande::Stopp` gives the endpoint. The player's alias and the server tick when the throw began identify the trajectory together. The client places the last splash at impact and stops drawing new particles along the trajectory. Existing particles fade in place. A bounded three-second history of completed throws prevents delayed start packets from restarting motion. With a delayed stop message, the trail may briefly extend past impact. If no stop arrives, the trail ends when flight time expires.

In the [character shader](../spel/skuggor/figur.gdshader), hand pose 7 means filling, 8 using and 11 holding a tool ready. A confirmed grip on a stone or pull line takes precedence. Bone 37 carries the tool's fixed parts and 38 controls bellows compression. The `fyll` and `bruka` sounds come from a latch and spring. Filling splashes and sounds start only after server confirmation that the container filled.

## The foundry and the crucible

[klient/src/smedja.rs](../klient/src/smedja.rs) uses the same `Mote` as the [server](../karna/src/mote.rs). Beams, resonators, rails and the post form part of the room's fixed geometry. The client draws the moving cart at `Vagn::pos()`. Wheel angle follows distance travelled. Two courses of stone reach 1.595 m above the floor, within the 1.60 m collision shape. Axle ends and both short sides show heat before flames appear. The line vanishes when the server releases it.

Each half of the four air vents has its own hinge. A held brake or vent changes both shape and colour. A pull line runs from the mechanism to the holder's hands. Orrek kneels when players can restore the draught. The simulation determines when the cart jams, who holds a grip and when Orrek rises again.

## Measurements and retesting

`cargo test --release -p klient -- --nocapture` checks all 44 close-range meshes, heights, valid numerical values, hands, outer wheel faces and cart dimensions against room obstacles. A separate check combines 15 outfit keys and 15 tool keys per distance and includes a surfing shield or deployed wing. At every distance an outfit with a deployed wing gives the largest result. Mounts are separate bodies.

| Distance under A-07 | Maximum with tool | Maximum with wing | Initial budget including equipment |
|---|---:|---:|---:|
| 10 m | 6,152 | 7,432 | 18,000 |
| 40 m | 4,460 | 4,836 | 5,000 |
| 120 m | 580 | 796 | 900 |

At medium distance the client simplifies hair, face and wing. At long range it keeps the same joints, major role colours, back load and tool shape. Thresholds are 14 and 52 m on low graphics, 25 and 70 m on medium, and 34 and 90 m on high. These settings affect visible detail only. Participants and rules remain unchanged.

The table covers combat equipment and wings. `fem_spetsar_i_serverns_grepp_och_inom_a07` separately measures each empty and filled field tool with the heaviest outfit and surfing shield. `kast_borjar_i_hand_och_foljer_serverns_bana` compares the start and end of visual trails against simulation for all five tools. `tidigt_stopp_galler_bara_ratt_kast_och_ratt_person` tests two players throwing on the same tick, two simultaneous throws from one player, a repeated stop and a start arriving after its stop.

Run the following with a compiled client library and a graphical window. Use a separate output directory per build to preserve earlier images. These are the original test arguments.

```sh
mkdir -p bilder/figurer
godot --path spel -- bilder galleri lista=res://prov/figurer.txt t=2 ut="$PWD/bilder/figurer"
```

The [camera list](../spel/prov/figurer.txt) includes `rum=0` and `rum=4`. The rooms use the same code as live gameplay. Characters are posed and mechanisms set to selected states. Compare them with [C2](plates/C2.webp), [K1](plates/K1.webp) and [L4](plates/L4.webp). These images can expose grip and lighting errors. Actual group play is needed to show whether the task can be completed.

## Visual review on 28 December 2026

Godot 4.8 on macOS with Apple Silicon produced these observations at 1,280 × 720 before the five field tools were introduced. Filenames refer to outputs from those tests.

* **New character in a local world.** The player chose a sky-blue scarf in `resa_sjal`. The same scarf appears from behind in `resa_kite`. On the first attempt the player faced the camera. After changing spawn direction and adjusting foliage, the bridge and bell were visible immediately. In `resa_flyg` both hands reach the handles. The landscape below the wing fades and the terrain edge forms visible steps. Height and viewing depth still fall short of C2.
* **Posed characters.** The same face remains recognisable through outfit changes in `kit_close`. `kit_people` shows five distinct leaders. In `kit_pibble` grass reaches above the ears. The camera in `kit_back` landed partly inside a house and `kit_wing` overlaps a market stall. Move these two test cameras before the next comparison. Shade obscures details in eyes, hair and dark metal.
* **In the square and underground.** In `resa_old_kettle` one villager shares the player's face and hairstyle. A different scarf is insufficient to distinguish them. In `resa_kaj` three health bars appear against a wall with no bodies visible. Check sight lines.
* **Staged rooms.** `kit_k1` shows the cart, fittings, brake and rope. `kit_l4` shows Orrek kneeling. In `kit_valve` the pull line runs visibly from the player to the open vent. Open sky, bare walls and repeated crosses of light give too few clues to the room's location in the foundry. The next environment pass needs distinct silhouettes, light from the kilns and traces of the work seen in K1 and L4.

A separate headless test measured the preview character at 1.751 m. The sum of `visible_instance_count` across character groups was 96 in the gallery, 8 in room 0, 10 in room 4, 8 on returning to room 0 and 0 after clearing. This checks that changing rooms removes the previous arrangement.

Full evaluation under [A-07](ART_DIRECTION.md) and [Q](GOAL.md) remains open. It requires live play in rain, backlight and darkness, both resolutions, all graphics settings, a battle with 200 participants, timings on target machines and human attempts to interpret threats and tools. The triangle counts above check geometry.

## Retest after the tool change

The automated `lek` playtest ran against a local world in Godot 4.8 on Mac. All seven checks passed. The hand bellows worked without material. The brook was in reach and filled the bottle. The campfire was accessible. The server selected the ember tongs and the bottle retained its water. One throw used one ember. The grass ignited and the updraft there rose from 0 to 9.2 m/s in the test. This test measures state and audio events. On the next graphical run also check wrist and tool positions in `1_handbalg`, `1_flaska`, `2_glodtang` and `3_glod`.
