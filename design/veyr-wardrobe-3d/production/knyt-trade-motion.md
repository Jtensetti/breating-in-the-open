# Knytling trades in motion

[Rig source](../src/finish_knyt_trade.py) · [Evaluation](../src/review_knyt_trade.py) · [Drawing choices](knyt-trade.md)

Each export has a moving idle, walk and run, a 90° turn and a separate action. Each spiral uses 21 tail joints, exceeding the 8–10 joint target in FINISHING.md. The extra controls let the tip unwind independently during the pipe release. Use tail_20 as the end target on these four rigs. Retargeting to a ten-link chain would require a new fit and clearance run. The upper arms and forearms have two twist controls each. The hose, shoulder ornaments, coat skirts, apron, ear drops and loose sash use baked motion. Metal fixtures retain their shape.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V123](../rigged/V123.glb) | 15,824 | 59 | 3 | `action_V123_seal` | 17 | [Sheet](poses/V123.png) · [Checks](poses/V123.json) |
| [V223](../rigged/V223.glb) | 15,850 | 65 | 2 | `action_V223_procession` | 12 | [Sheet](poses/V223.png) · [Checks](poses/V223.json) |
| [V323](../rigged/V323.glb) | 15,570 | 62 | 2 | `action_V323_ice_turn` | 13 | [Sheet](poses/V323.png) · [Checks](poses/V323.json) |
| [V423](../rigged/V423.glb) | 17,730 | 61 | 3 | `action_V423_platform_pivot` | 17 | [Sheet](poses/V423.png) · [Checks](poses/V423.json) |

## V123 · The Pipe Sealer

The [side view](poses/V123-pipe.png) includes the horizontal test cylinder. The first attempt swept the coil through its centre during release. Delaying the tip lets the tail unwind underneath, then come up around the far side. The two gloves approach within 1.7 mm of each other and the air tank holds still while the hips turn 12° either way. I widened the head strap behind the buckle to cover the rear scales.

For the test, the pipe has a 17.42 mm radius. Its axis runs parallel to Blender X through Y 392.0 mm and Z 434.3 mm. A circumscribed 96-sided mesh checked the full 65-frame action. It reported no triangle crossings with the tail. The sampled gap during the hold at frames 29–35 was 1.90–1.98 mm. This is an authored pose. The pipe is a review prop and the animation applies no physical grip force.

## V223 · The Bride of the Little House

The [procession](poses/V223-procession.png) shows the fans at walking height between taller Stormkin V224 and V225, loaded at their original sizes for the render only. Both gold edges and the two fish retain clearance as the distal coil swings 116 mm across the back. Two linked controls on each side let the lower beads lag the head. The sampled gap to the gold piping stayed above 18 mm and the gap to the fish above 49 mm. I seated the upper clasps against the bodice.

## V323 · The First Dance on Ice

The skater opens her arms and progressively straightens the coil while turning through 360°. I moved the fleece at the sleeve opening with her upper arm after spotting a hanging ring in the back view. The distance from the root to the last tail joint grows from 229 to 448 mm. The sampled gap to the round trim stays above 5.7 mm. The skirt remains more than 206 mm from the skate blades.

## V423 · The Jeweller at the Races

The jeweller pivots 104° about the centre of the left platform. The left sole marker stayed fixed to the nearest micrometre. The rigid hoop follows the hips and the measured tilt stayed below 0.001°. The tail opens above the rim with over 45 mm of sampled clearance to the wire. The lower sash moves independently of the hoop. I tapered the undersleeves into the cuffs.

## Verification

The four exported GLBs passed the Python rig validator and Godot 4.8 headless smoke test. All four have nonzero triangle area in object and UV space and UVs within the unit square. V123 and V423 retain their blended layers. Their appearance can vary with renderer transparency sorting.

Each pose report records the selected contacts over 227 integer frames per character. I found no triangle crossings in the 59 selected pairs or between nonadjacent tail triangles. Gap figures sample mesh vertices against the opposing surface. They do not establish continuous clearance at subframes, during arbitrary animation blends or under game physics.

I inspected idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three directions on each imported model. I also reviewed the two extra scenes. I saw no obvious tearing, clothing penetration or anatomy faults in the corrected poses.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_knyt_trade.py -- V123 V223 V323 V423
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_knyt_trade.py -- --every-frame V123 V223 V323 V423
python3 src/validate_rig.py rigged/V123.glb rigged/V223.glb rigged/V323.glb rigged/V423.glb
test_dir=$(mktemp -d)
cp rigged/V123.glb rigged/V223.glb rigged/V323.glb rigged/V423.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
