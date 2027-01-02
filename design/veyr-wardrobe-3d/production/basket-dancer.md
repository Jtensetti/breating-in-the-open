# V303 · The Basket Dancer in motion

[Plate](../../veyr-wardrobe/plates/V303.md) · [Rig](../rigged/V303.glb) · [Poses](poses/V303.png) · [Contacts](poses/V303.json) · [Build](../src/finish_v303.py) · [Review](../src/review_v303.py)

## Cut and movement

The animation copy uses the study in memory for the face, slippers and gathering pattern. I retained the rear view’s two wings per side with the longer pair reaching below the short pair. I made four separate sockets behind the shoulder blades. Each membrane has root, middle and tip bones. The shorter pair trails the longer pair by two frames. Each of four antennae has two bones. The idle has one brief wing flick.

The joined shoulder and four sleeve tiers form a continuous shell. I grouped the curls around a high bun and kept the small flowers, apron leaves and lacing as simplified geometry. The woven skirt uses 20 uprights and six horizontal bands. The bands, lining and apron share eight chains around the waist, each with a lower hinge. I pulled the straps and apron in, rounded the hem and adjusted the wing roots after the first pose and contact checks.

The GLB contains 16,926 triangles, 17,857 vertices and 63 joints. One material carries opaque vertex colours. A second uses a 256 × 1024 embedded PNG for amber veins and transparency. All primitives have vertex colours and UVs with no collapsed UV triangles. The joined upper body and stocking shells were each connected, with two triangles per edge after grouping duplicate seam positions.

## Test results

- I checked 227 integer frames at 30 Hz, including each clip’s endpoints, after reimporting the GLB in Blender 5.3.1. All 31 named pairs returned zero intersecting frames, including all six pairs of wings, wings against sleeves and bands against one another. All 36 wing, antenna and skirt joints changed rotation in all five clips.
- `action_V303_basket_turn` covers 360° in four steps of 90° with alternating foot lifts. The lowest vertex remained at floor level to 0.1 mm throughout the action. The run lifted both shoes by up to 7 mm. No part went below the floor beyond that 0.1 mm tolerance in any clip.
- Bind-pose rays marked 120 crossing centres. Tracking the same triangle coordinates gave signed radial separations from 23.50 to 42.06 mm during the turn and 22.86 to 43.41 mm over all clips. The over-under order held. Sampled wing-tip vertices stayed at least 133.82 mm from the bands and lining. These are selected measurements, with intended socket contacts excluded.
- I reviewed idle, walk, run, turn and three views of the dance at frame 32. I saw no obvious clipping, tearing or anatomical faults at this scale. In [four dark Blender views](poses/V303-dark.png) the weave remained visible through the overlapping cards. I used Cycles with a dark blue floor and background, studio lights and 12 transparent bounces. The extra views show the idle from behind at frame 18 and the dance at frames 10, 26 and 47.
- The 25 validator tests, isolated Python validation and Godot 4.8 headless motion check passed. A separate headless Godot check showed four two-sided cards with alpha depth pre-pass and sampled texture alpha from 0.196 to 0.961. The macOS display process exited 134 before rendering. **Dark-background transparency sorting in Godot remains unverified.** Cloth and wing motion is baked. Live wind, chemistry and sound are outside this asset.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v303.py -- V303
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_v303.py -- V303 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
cp rigged/V303.glb "$folder"
python3 src/validate_rig.py "$folder/V303.glb"
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
