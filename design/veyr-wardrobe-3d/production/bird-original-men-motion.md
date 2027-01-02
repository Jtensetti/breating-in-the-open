# Birdfolk men · First collection in motion

[Geometry](../src/bird_original_men.py) · [Rig and actions](../src/finish_bird_original_men.py) · [Reimport and measurements](../src/review_bird_original_men.py)

These moving copies use the [adult male wing sockets](../src/bird_men.py). The original static models and their source remain separate. The chest continues into both wings and the trousers continue into the scaled ankles. Each wrist controls five groups of flight feathers. The tail has three groups and each raised heel ends in three front toes and one rear toe.

| Plate | Static triangles | Rig triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [612 · The Shaft Guard](../rigged/612.glb) | 190,644 | 14,014 | 15,978 | 54 | 61 | [Poses](poses/612.png) · [Contacts](poses/612.json) |
| [622 · The Winter Migration](../rigged/622.glb) | 147,722 | 15,558 | 16,428 | 53 | 60 | [Poses](poses/622.png) · [Contacts](poses/622.json) |
| [632 · The Bell Founder](../rigged/632.glb) | 156,666 | 13,432 | 13,847 | 52 | 77 | [Poses](poses/632.png) · [Contacts](poses/632.json) |
| [642 · The Bell Singer](../rigged/642.glb) | 157,214 | 14,926 | 15,084 | 61 | 66 | [Poses](poses/642.png) · [Contacts](poses/642.json) |

## Drawing decisions and checks

- **[612](../../veyr-wardrobe/plates/612.md)**. The drawing shows two latches on each side. In `action_612_release_fleece` the lower pair swings free first, then the upper pair. Both wings stay folded as each inner fleece edge eases out. I raised both attachment lines after the lower latch disappeared into the flaring hem. In the revised motion the outermost buckle points move 46.47 mm outwards in hip coordinates. Both pairs remain at least 99.82 mm from the nearest sampled flight vertex.
- **[622](../../veyr-wardrobe/plates/622.md)**. The tether ring hangs on the wearer's left, with the fringed red sash to the right. In `action_622_fold_headwind` the torso leans into the gust and the wings tuck back. I moved the strap pivot to the belt to keep the tether clear of the moving front. The span narrows to 1,088 mm. Minimum sampled clearance to the flight groups measured 267.33 mm for the ring and 234.21 mm for the sash.
- **[632](../../veyr-wardrobe/plates/632.md)**. I kept two laces below each wing and a broad leather apron in front, with split panels behind. In `action_632_bend_mould` the founder bends over a cylindrical review proxy, 300 mm across with its rim 900 mm above the floor. The mould stays out of the GLB. The first test leaned 30° along the spine-to-neck axis. I deepened the bend to 38°. At frame 36 the tip of the bill is 102 mm from the mould axis and 570 mm above its rim. No mesh crossed the mould through the 65-frame action. The closest sampled flight vertex stayed 168.29 mm from the front leather and 115.27 mm from the side laces.
- **[642](../../veyr-wardrobe/plates/642.md)**. The front and rear views disagree on the side of the panel. I followed the front and the original Blender study. One embroidered strip passes over the right shoulder and hangs clear on both sides of the folded wing. In `action_642_sustain_note` the lower bill opens and the throat widens, eases, then expands again for the intake of breath. An early run showed the panel slipping behind the coat. It now swings with the right thigh. The measured neck width at one cross-section grew from 88.13 mm to 108.86 mm during the sustained note and 120.44 mm on the breath. The mandible dropped by up to 45.42 mm in head coordinates. Minimum sampled clearance was 63.65 mm at the lapels and 167.89 mm between the long feathers and the panel.

## Evidence and limits

I reimported the final four GLBs into Blender 5.3.1. All 264 named contact pairs had zero crossing frames over the 227 frame samples per figure. All vertices stayed above the −0.1 mm floor tolerance. Each of the eight main body shells was connected after grouping duplicate exported positions, with two triangles per edge. Each GLB uses two materials. Every primitive carries colour and UV data, and every UV triangle had nonzero area.

The 25 validator tests, isolated Python validation, Godot 4.8 headless motion checks and byte comparisons passed. I reviewed the seven final views per plate, including front, side and rear views at the selected action frame. In early rear views of 612 and 632 I saw small points of plumage through the collar. I relieved those collars, shortened the feathers and repeated the checks. The final sheets showed the two buckle rows clearly and the blue stole outside the moving skirt. I saw no obvious tearing, clipping or broken joints in those samples.

This is a close-range pass. Vertex colour and geometry carry the ornament. Medium and far meshes, texture baking, runtime cloth and wind, terrain checks, chemistry and audio remain separate work. The gust and cloth movements use baked bone animation. The note is silent. The reports cover named part pairs at 30 Hz. Distances use sampled vertices against opposing triangles. They do not measure the narrowest gap between every edge or test continuous time, foot slip, every decorative overlap or contact with a live animal.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bird_original_men.py -- 612 622 632 642
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bird_original_men.py -- 612 622 632 642 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 612 622 632 642
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
