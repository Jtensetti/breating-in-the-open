# Birdfolk women · First collection in motion

[Adult body](../src/bird_first.py) · [Clothing](../src/bird_first_cuts.py) · [Rig and actions](../src/finish_bird_first.py) · [Frame checks](../src/review_bird_first.py)

The original 611, 621, 631 and 641 Blender studies contain 149,076 to 153,236 triangles each. I kept the original studies and rebuilt the animation copies around the adult anatomy used for [S106](bird-alarm.md). Each has a joined chest and wing shell, a second shell through the inseam and raised ankles, three forward toes and one rear toe per foot. The wings replace the arms. Each wrist has five independently weighted flight groups. The tail has three groups.

| Plate | Triangles | Vertices | Joints | Tested pairs | Review |
| --- | ---: | ---: | ---: | ---: | --- |
| [611 · The Mountain Rescuer](../rigged/611.glb) | 14,324 | 16,677 | 49 | 57 | [Poses](poses/611.png) · [Contacts](poses/611.json) |
| [621 · The Herd Scout](../rigged/621.glb) | 13,234 | 14,102 | 50 | 41 | [Poses](poses/621.png) · [Contacts](poses/621.json) |
| [631 · The Pear Picker](../rigged/631.glb) | 14,116 | 15,744 | 54 | 53 | [Poses](poses/631.png) · [Contacts](poses/631.json) |
| [641 · The Channel Pilot](../rigged/641.glb) | 13,396 | 13,621 | 55 | 62 | [Poses](poses/641.png) · [Contacts](poses/641.json) |

## Drawing decisions and checks

- **[611](../../veyr-wardrobe/plates/611.md)**. The rope sits higher in profile than in the rear drawing. I kept one coil centred on the Y-harness. It first caught the barred tail as the wings opened. I raised the fastening, narrowed the coil and rebuilt the strap where it turned under the line. In `action_611_landing_flare` the wings span up to 2,057 mm. The first side render showed a low fold stretching from the seat behind the knees. I shifted more of the inner trouser weight onto each thigh and repeated the checks. The lowest coil vertex remains at least 12.61 mm above the highest tail vertex during the action. Its largest measured shift on the chest across all five clips was less than 0.001 mm.
- **[621](../../veyr-wardrobe/plates/621.md)**. The poppies sit outside the central rear split. In `action_621_saddle_fan` the hips lower from 1,020 mm to 709 mm above the floor and the tail spreads. Its span reaches 521 mm. The nearest sampled tail vertex stays 33.84 mm from the coat and 345.92 mm from the flight groups. This checks the seated pose without a mount.
- **[631](../../veyr-wardrobe/plates/631.md)**. The outer apron and returned striped lip share their bottom edge. In `action_631_pear_pocket` the mouth opens first. The torso then tips and both wings spread. The opening between the centre of the returned lip and the inner panel increased from 10.90 to 110.03 mm in the apron bone's local frame. The button vertices stayed fixed within 0.001 mm in hip coordinates.
- **[641](../../veyr-wardrobe/plates/641.md)**. I placed the embroidered flap over the right wing and shortened the rear edge after it caught two folded flight groups. The left wing points out the channel during the stoop. In `action_641_point_channel`, at frame 32 the line from shoulder to outermost wing vertex lies 0.58° below horizontal. The inner edge of the extended flights is 251 mm from the crest in frontal projection along the horizontal axis. The nearest sampled tail vertex stays at least 30 mm from the wrap throughout the signal.

## Scope

I imported each delivered GLB into Blender 5.3.1 and evaluated all 227 integer frames per figure at 30 Hz, including clip endpoints. The 213 selected pairs had zero crossing frames. No point passed below the floor by more than 0.1 mm. All eight main shells were connected after grouping duplicate exported positions, with two triangles per edge. Every exported primitive has vertex colours and UVs, with no collapsed UV triangles. Each GLB uses a dyed opaque material and a metal material. Colour fields and relief geometry carry the ornament. The far and medium distance meshes and texture bakes remain separate work.

The 25 validator tests, isolated Python validation and Godot 4.8 headless motion checks passed. The checked GLBs matched the deliverables byte for byte. I reviewed 28 views across the four final sheets, covering the movement clips and three angles of each action. On 611 the trouser profile follows the raised leg in the revised landing. On 621 the poppy panels part around the bent knees. On 631 the mouth projects in profile and the side ties swing clear. On 641 the signal and swept crest stay distinct, with the opposite shoulder still covered.

Clearance checks on the coat, flights and wrap use exported vertices against the named triangle meshes. An edge between two sampled points could pass closer. These checks cover named contacts at integer frame times. Positions between frames, foot slippage, every possible decorative overlap and collisions with game terrain remain outside the tests. The crest, wings, tail and clothes use hand-keyed baked motion. No live wind, collision response, sound or chemistry is included.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bird_first.py -- 611 621 631 641
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bird_first.py -- 611 621 631 641 --every-frame --fast
python3 -m unittest discover -s src -p 'test_validate_rig.py'
folder=$(mktemp -d)
for id in 611 621 631 641
do
    cp "rigged/$id.glb" "$folder"
    python3 src/validate_rig.py "$folder/$id.glb"
done
godot --headless --script "$PWD/rig_smoke.gd" -- "$folder"
```
