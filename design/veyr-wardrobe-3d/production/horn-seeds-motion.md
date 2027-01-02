# Guardians with living crowns

[Base cuts and drawing decisions](horn-seeds.md) · [Rig source](../src/finish_horn_seeds.py) · [Export review](../src/review_horn_seeds.py)

Each GLB contains the adult Hornfolk skeleton with a two-link leg solve, arm twist joints and an individual pivot for each folded antler leaf. The standing files remain separate. Hair, garment, hardware and leaf motion are baked into the five clips at 30 frames per second. Playback needs no live cloth solver.

Read each sheet from left to right. The first four cells show idle, walk, run and turn. The last three show frame 32 of the plate action from three directions. The exports contain no studio lights, floor or cameras.

| Poses and report | Action and result |
| --- | --- |
| [V122](poses/V122.png) · [measurements](poses/V122.json) | `action_V122_step` raises the left sole 295 mm. The independent amber vials tip up to 19.7° and 11.9°. The smallest sampled vial-to-coat distance is 153 mm. |
| [V222](poses/V222.png) · [measurements](poses/V222.json) | `action_V222_watch` bends both knees to 74.7°. A ray from each knee meets its own blue skirt at the held pose. The sampled rear opening below the plaits stays about 28 mm across. The fur around both roots retains contact throughout the head turns. |
| [V322](poses/V322.png) · [measurements](poses/V322.json) | `action_V322_spring` lowers the hips by 217 mm. The 24 rib pivots spread the joined lower binding from 630 to 834 mm across. It recoils below 630 mm and returns to 630 mm by frame 64. The rim stays connected after welding UV seams for measurement. |
| [V422](poses/V422.png) · [measurements](poses/V422.json) | `action_V422_dusk` turns the hips 118° under dim lighting. The measured clearance between the free copper curls and the antler stems, forks and leaf sprays is at least 86 mm. The four settings on the cream scallops remain distinct. |

## Reproduce

From the 3D wardrobe directory with the four base studies present, run

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/finish_horn_seeds.py -- V122 V222 V322 V422
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_seeds.py -- V122 V222 V322 V422 --every-frame
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/review_horn_seeds.py -- V322 V422 --panels
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/check_ground.py -- V122 V222 V322 V422
```

The V422 sheet reduces the studio ambient strength to 0.073, the two broad lamps to 23% and the edge lamp to 36% with a smaller cool reflector. Only the four dew settings use the metallic slot. The glints are reflective, with visibility dependent on the viewing angle. No light pulses are keyed.

All four GLBs passed `validate_rig.py` and an isolated Godot 4.8 headless `rig_smoke.gd` run over all 20 clips. Each retained its base triangle count, two materials, UVs in the unit square and no exactly collapsed UV triangles. The Blender checks counted 18,160 named pair tests over 908 integer frames with no crossings. The woven rim and green train passed separate self-intersection checks on all 227 frames per character. The lowest imported ground coordinate was −0.002 mm at a shoe. I inspected the 28 rendered poses and saw no obvious tearing, clipping or joint failure.

Coat and curl clearances use sampled vertices against triangles on the target. The dew measurement reports the farthest sampled vertex instead. Named crossing counts test triangle intersections at integer frames. They do not cover every pair of layers, subframes, transitions between clips or gameplay collisions. The spring response and hair lag are authored motion. The GLBs contain no wind field, reaction rules or sound events.
