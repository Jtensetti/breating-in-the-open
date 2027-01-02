# Three Knytlings in motion

[Rig source](../src/finish_knyt_men.py) · [Pose measurements](../src/review_knyt_men.py) · [Pattern choices](knyt-men.md)

All three men have breathing, walk and run loops, a 90° turn and a separate action. The feet use a two-link leg solve during baking. Each upper arm and forearm includes two twist controls. The tail has eleven segments. Weights follow the nearest point along the spiral, so adjacent turns of the coil can move separately. I reduced the bulk of the upper breeches on the skinned copies after the first seated poses exposed folds through the coat.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [V210](../rigged/V210.glb) | 17,914 | 62 | 2 | `action_V210_mounted_stride` | 12 | [Sheet](poses/V210.png) · [Checks](poses/V210.json) |
| [V310](../rigged/V310.glb) | 17,774 | 56 | 2 | `action_V310_seated_bend` | 14 | [Sheet](poses/V310.png) · [Checks](poses/V310.json) |
| [V410](../rigged/V410.glb) | 17,916 | 55 | 2 | `action_V410_seated_inspection` | 11 | [Sheet](poses/V410.png) · [Checks](poses/V410.json) |

## V210 · The Herd’s Bellman

The rider spreads his knees, reaches forward and alternates the stirrups. The throat fan, shearling edge, earflaps and tassels have separate controls. One leaf on the back of the coat belongs to the right-hand mesh in the pattern. I weighted it to the coat. A wider step in the turn clears the inside bells.

Each shaft has five hinged bells. The phase follows each leg with a small delay along the shaft. I measured the first bell on each boot relative to its own shin. Their pitches oppose one another to within 0.001° throughout all five clips, reaching about 13° in the walk, 16° in the run and 18° during the mounted stride. There is no embedded audio.

The tail tightens around a small saddle peg as the rider settles. The sampled gap between the tail and the embroidered hem stayed above 22 mm during the action. Frames 22–46 test a transverse proxy peg at the centre of the spiral, sampling 47 points along its axis. The minimum clearance to its 4.16 mm radius was 4.6 mm. This measures a peg fixed relative to the rider’s hips. A complete saddle and the moving mount remain outside the check.

## V310 · The Button Caster on His Day Off

The first bend compressed the gaps where separate button moulds followed different sections of the spine. I placed all six samples on one lifting placket. The green coat rises with the apron over the knees while the bird panel folds independently at its lower border. The first seated front view placed the top sample over the chin in projection. I moved the pivot forward, reduced the bend and added the skull to the contact checks. The nearest two sample centres stayed 58.2 mm apart. Their sampled surface gap was at least 5.3 mm. The bottom sample cleared the apron by more than 3.5 mm. The top sample cleared the chin by more than 21 mm.

## V410 · Chief Customs Clerk of the Canal

The clerk sinks into a seated pose and turns his head and upper body to inspect the raised left hand. The waist wraps remain on the hips. The front return, long silk panel, lower fold and fringe each have their own hinge. I lifted the silk farther outward after its fringe dipped below the floor in the first inspection. The plume curls on two bones and the tail cuff follows the second segment of the spiral. The largest change in waist-wrap edge length stayed below 0.001%. The middle of the tail moved about 60 mm sideways relative to the hips while the silk panel maintained a sampled tail clearance of at least 64 mm. The fringe remained more than 33 mm above the floor during the inspection.

## Scope of verification

The three GLBs passed the Python rig validator and Godot 4.8 headless smoke check. I checked the exported triangles for nonzero area in model and UV space and found the UVs within the unit square.

The contact tests compare the selected mesh pairs at every integer clip frame including both ends. The action measurements sample vertices against triangles unless otherwise stated. The floor measurements use the actual shoes on each foot. The mounted pose briefly lifts both shoes from the floor. All secondary motion is baked. Live wind, physics responses, a chair or saddle model, sound triggers, arbitrary retargeting and animation blends were outside the test.

I checked all seven rendered poses per character on the re-imported exports. The sheets show idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from three angles. Across 227 frames per character, none of the 37 selected pairs had triangle crossings. I saw no obvious tearing, clothing penetration or anatomy faults on the corrected sheets.

Run these commands from the 3D wardrobe directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_knyt_men.py -- V210 V310 V410
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_knyt_men.py -- --every-frame V210 V310 V410
python3 src/validate_rig.py rigged/V210.glb rigged/V310.glb rigged/V410.glb
test_dir=$(mktemp -d)
cp rigged/V210.glb rigged/V310.glb rigged/V410.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
