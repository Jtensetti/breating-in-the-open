# Bearfolk children in motion

[Static studies](bear-cubs.md) · [Rig and animation](../src/finish_bear_cubs.py) · [Re-import checks](../src/review_bear_cubs.py)

Each rig uses the child's own shoulder, wrist, waist, tail and boot measurements. Each export has three looping clips, a quarter turn and a 65-frame action. The feet follow two-link leg targets and the hand reaches solve from the moving shoulder. The scarf, ear tips, tail, ties, pocket panels and mantle use baked bone motion where present.

| GLB | Triangles | Joints | Materials | Action | Selected pairs | Review |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| [813](../rigged/813.glb) | 17,088 | 41 | 1 | `action_813_sled` | 7 | [Sheet](poses/813.png) · [Checks](poses/813.json) |
| [823](../rigged/823.glb) | 17,506 | 45 | 1 | `action_823_lean` | 9 | [Sheet](poses/823.png) · [Checks](poses/823.json) |
| [833](../rigged/833.glb) | 17,930 | 44 | 2 | `action_833_pockets` | 11 | [Sheet](poses/833.png) · [Checks](poses/833.json) |
| [843](../rigged/843.glb) | 16,206 | 45 | 1 | `action_843_skim` | 7 | [Sheet](poses/843.png) · [Checks](poses/843.json) |

## 813 · Seated toggle reach

The child settles back, bends both knees and reaches for the middle wooden toggle. I tucked the quilted knees under the patches and added depth to the centre of the seat pad after seeing yellow fabric break through it in the first rear render. The hips descend 209 mm. The pad shortens to 73% along its bone and its lowest point reaches 243 mm above the floor. The nearest sampled distance from the tail to the pad is 9.9 mm.

The drawing shows bare paws. A 7 mm allowance around the left paw reaches the toggle assembly at frames 30–42. The measured bare gap is 6.2 mm at frame 32 and 4.0 mm at its closest. This tests reach to one fastening. A solid mitten, a working clasp and contact against an actual sledge remain untested.

## 823 · Riding lean

The knees spread and the front wrap folds as the torso leans forward. The front band height measured near the centre falls from 67.1 mm to 40.9 mm. The closest point of the knot remains 81.1 mm off centre and the sampled gap to the lowest toggle is at least 29.7 mm. The tucked trousers and flared riding panels keep the knees behind the riding coat. There is no horse or saddle in the test.

## 833 · Both opposite pockets

I widened the pockets and moved the knot toward the side to clear the returning arm. The left paw enters the right pocket first. At frame 30 its knuckle centre sits 34.8 mm below the rim. The right paw reaches 34.8 mm below the opposite rim at frame 52. The knuckle bounds lie inside the rim bounds on both horizontal axes. These are bounding measurements. The separate mesh tests found no paw crossing either pocket wall or rim at any sampled frame. The child makes the retrieval gesture with empty paws.

## 843 · Low skim and recovery

The free left arm swings past the body while the right shoulder supports the mantle. The hips descend 191 mm before the child rises again. The left grip moves from 239 mm behind the hips to 497 mm ahead. The minimum sampled gaps were 21.4 mm between tail and skirts and 18.5 mm between each paw and sleeve. The cutaway sides and flared panels let the knees bend. The stone, release trajectory and water response are outside this character export.

## Review and reproduction

I re-imported the four GLBs and inspected seven views per sheet. From left to right these show idle frame 18, walk 15, run 7, turn 15 and the action at frame 32 from the front, side and rear. I also reviewed action frame 52, including the second pocket reach. I saw no obvious tearing, clothing breakthrough or anatomy fault in those final views. The small contrasting patches under the arms are sleeve inserts.

The mesh tests found no crossings in the selected pairs at any of the 227 integer frames per child, including clip endpoints. These checks cover named equipment pairs only. Gap estimates use the nearest surface from sampled vertices. They do not prove clearance between frames or during arbitrary blends. The GLBs retain normals, vertex colours and UVs in the unit square with no zero-area UV triangles. The four files passed the Python rig validator and Godot 4.8 headless smoke check. No controller, runtime wind, chemistry, cloth simulation, sound or props were tested.

Run in the wardrobe 3D directory with Blender, Python and Godot available.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_bear_cubs.py -- 813 823 833 843
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_bear_cubs.py -- --every-frame 813 823 833 843
python3 src/validate_rig.py rigged/813.glb rigged/823.glb rigged/833.glb rigged/843.glb
test_dir=$(mktemp -d)
cp rigged/813.glb rigged/823.glb rigged/833.glb rigged/843.glb "$test_dir"
godot --headless --script "$PWD/rig_smoke.gd" -- "$test_dir"
```
