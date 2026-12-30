# Willowmere · First Collection men in motion

[Pattern and rig builder](../src/finish_willow_men.py) · [Pose and contact review](../src/review_willow_men.py) · [Finishing](../FINISHING.md)

The original studies remain intact, including 142. Running their generators in memory gave 157,506, 155,642, 159,252 and 72,526 triangles respectively. The animation copies use the study patterns on new adult bodies with continuous armholes, additional elbow loops and a shared trouser fork. The heads use the adult Elven face with broader jaws, long ears, new crowns, beards and plaits. I simplified the original stitch work, fur and curls. I used separate geometry for the grain, horses, mantle leaves and clasps.

| Character | Triangles | Joints | Exported vertices | Action | Review |
| --- | ---: | ---: | ---: | --- | --- |
| [112 · Bathing at Hushfell](../rigged/112.glb) | 16,138 | 42 | 17,277 | `action_112_unwrap` | [Sheet](poses/112.png) · [Contacts](poses/112.json) |
| [122 · The Winter Migration](../rigged/122.glb) | 14,692 | 55 | 14,821 | `action_122_headwind` | [Sheet](poses/122.png) · [Contacts](poses/122.json) |
| [132 · The Malt Carrier](../rigged/132.glb) | 17,460 | 45 | 19,230 | `action_132_lift` | [Sheet](poses/132.png) · [Contacts](poses/132.json) |
| [142 · Bells of Remembrance](../rigged/142.glb) | 15,454 | 45 | 16,012 | `action_142_memorial_bow` | [Sheet](poses/142.png) · [Contacts](poses/142.json) |

## Drawing choices and action tests

- **[112](../../veyr-wardrobe/plates/112.md)** · I used the open front and low armholes from the profile, the Y trim from behind and the coil on his left hip as seen from the front. I resampled the open panels and bare foot arches. The hand initially caught a projecting side pocket. I moved the pockets closer to the thighs and led the hand outward on release. The left foot rose to 346.51 mm and the right stayed within 0.2 mm of the floor. A point on each front panel stayed fixed relative to the hips within 0.001 mm beside the knot. The two sampled lapel points moved up to 74.27 and 69.22 mm relative to the chest. During frames 28–37 the closest sampled distance from the loose cord to his left hand varied from 0.15 to 3.12 mm. The action shows the first pull on the binding. The wrapping remains in place.
- **[122](../../veyr-wardrobe/plates/122.md)** · I kept the pair of plaits over the shoulders and the separate pair visible from behind. I raised the cap edge, rerouted the front plaits around the fleece and narrowed the overlap at the armhole. The coat opens over a cream underlayer. As he steps into the wind the diagonal flap extends at least 66.04 mm across the centre line in the sampled chest band. The two horse appliqués are projected onto their individual rear panels. Their farthest sampled vertices stayed within 8.15 and 8.24 mm of the respective coat panels through the action.
- **[132](../../veyr-wardrobe/plates/132.md)** · The profile shows apron cloth on both sides, so I retained the front and back striped patterns. The right waist knot, cropped waistcoat and three rear stalks follow the drawing. I opened the inside of the sash around the shirt and attached the wooden sole and foot strap to each shoe. The two wrists rise together to 196.66 mm above the shoulders. The tucked shirt edge stayed at the same height and radius in hip coordinates to 0.001 mm. The sampled beard clearance from the collar never fell below 44.63 mm. The action tests the two-handed lift with empty hands.
- **[142](../../veyr-wardrobe/plates/142.md)** · I used the right half-cape and the single rear plait, with its binding clear of the border. I resampled the original coat and mantle, raised the shoulder and flared it over the upper arm. Its outside follows the arm near the shoulder and the lower border trails the bow. The pale sash ends initially lifted off the coat in the running and bow profiles. I made the sash ends, piping and leaf stitching coloured facets of the lower coat, keeping the sash flat against the cloth. I matched 40 sash vertices to the adjacent left panel. The maximum measured seam gap was zero over all 227 frames. I reduced the sideways swing of the braid as the head rises. The closest sampled plait distance to the mantle varied from 11.22 to 46.94 mm through the bow. The lowest point on the plait swept a lateral range of 72.21 mm in chest coordinates. The full mantle, including the border, was checked against the joined torso and sleeves as well as the plait.

## Review and reproduction

Each sheet shows idle, walk, run, turn and three views of the plate action at frame 32. I reviewed these 28 renders. I saw no obvious tearing, clipping or anatomical faults at the review scale. The broad coats and aprons spread quite stiffly in a run. The bather’s coil lifts over the raised thigh, the front winter braids swing wide in profile and the brewer’s beard projects forward during the lift. The mourning cape has a pronounced fold over the shoulder.

The Blender 5.3.1 review imports the exported GLBs and evaluates 227 integer frames per figure at 30 Hz, including both endpoints of every clip. The 55 selected pairs returned zero intersecting frames, with 12 for 112, 17 for 122, 13 for 132 and 13 for 142. Each JSON names those pairs. The sole results use the complete foot or shoe meshes. The `FIT` output records extra measurements in millimetres. Distances from sampled vertices to other surfaces estimate spacing. Surface crossing checks compare triangles. The checks cover the named pairs at exported frame times. They cannot rule out every intersection between samples, every combination of garment layers or new contacts during gameplay.

The 25 validator unit tests passed. Each isolated GLB passed the Python validator and Godot 4.8 headless smoke check. I compared the tested copies with the deliverables. Every primitive has UVs and vertex colours with no zero-area UV triangles. I grouped duplicate positions at the seams of the exported torso and trouser shells and checked their edges. All eight shells were connected and had two triangles per edge. The bather uses one opaque material. The other three separate metal hardware into a second material.

Each long ear has two animated joints. Long hair and braids have four joints per chain. The wind, garment and hair movements are baked. No live wind, cloth solver, chemical response, object pickup, foot contact sound or metal impact sound was configured in the game client.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_willow_men.py -- 112 122 132 142
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_willow_men.py -- 112 122 132 142 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 112 122 132 142
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
