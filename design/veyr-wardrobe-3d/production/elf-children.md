# Four children of Willowmere

[Register](index.md) · [Atlas](../../veyr-wardrobe/catalog.json) · [Shared child block](../src/elf_children.py) · [Finishing](../FINISHING.md)

The Blender studies and their exports under `glb/` are static. The [animation pass](#animation-pass) has its own files under `rigged/`. The four outfits start from a child's rounded facial planes, short neck, broad cranium, shorter forearms and narrow palm. The shoulders, sleeves, wrist and palm share one surface. The two trouser legs meet through a common inseam bridge. Fingers, ears, plaits, fitted hardware and loose cloth remain accessible for fitting. The four children vary in stature, face width, ear sweep, skin tone and cut.

## 113 · The Road to School

[Plate](../../veyr-wardrobe/plates/113.md) · [Source](../src/m113.py) · [Blend](../blend/113.blend) · [GLB](../glb/113.glb) · [Views](../renders/113.png)

The yellow cape has two long points and short sides over the cream sleeves. I followed the front view for the two plaits. Their ends cannot also hang outside the rear of the hood, as suggested by the rear drawing. The hood has an open gusset on either side and a raised centre seam. Blue straps converge on both faces. Two cords suspend the mittens from the front ring. I simplified the woven border to one zigzag band.

In motion, turn the head into a gust. Check the two gussets throughout the turn and allow the shoulder cloth to lift separately. Keep the ring and harness attached. Watch both mittens near the hands.

## 123 · On a Foal’s Back

[Plate](../../veyr-wardrobe/plates/123.md) · [Source](../src/m123.py) · [Blend](../blend/123.blend) · [GLB](../glb/123.glb) · [Views](../renders/123.png)

The side drawings put the plaits at the shoulders, the front shows both ends over the chest and the back shows both against the jacket. I chose the forward fall and kept the red flowers visible beside the rear vent. The hat has a raised front brim and a braided crown band. Three angled gold closures follow the short jacket. The two cream shirttails have their own hems, lower at the back. The lower sash appears between the front panels.

Lean over a saddle in the action test. Check the lowest loop against the pommel and compress the shirt independently of the shorter jacket. Inspect the boots and back vent in the riding pose.

## 133 · The First Apples

[Plate](../../veyr-wardrobe/plates/133.md) · [Source](../src/m133.py) · [Blend](../blend/133.blend) · [GLB](../glb/133.glb) · [Views](../renders/133.png)

The rear apron stops higher than the front in the drawing. I retained that difference and cut the striped panels separately. The child's jacket has a centre seam at the back and an ochre inset with crossed laces and two apple motifs. The waistcoat shares the torso surface. The curled locks use broad masses. Gathered dark breeches end above bunched socks and carved clogs.

The action needs a two-handed scoop. Follow the front hem to the palms and let the centre sag under the apples. The rear panel must remain free of this lift.

## 143 · At the Lock Gate

[Plate](../../veyr-wardrobe/plates/143.md) · [Source](../src/m143.py) · [Blend](../blend/143.blend) · [GLB](../glb/143.glb) · [Views](../renders/143.png)

I kept the two front plaits and a single low corner on the child's right as seen from behind. The hood has two ear openings. The cape opens at the front above the long blue coat. Pale blue reeds follow the sloping edge, and the sash falls to the child's left. The coat is split for the climb. Each tall boot carries an outer buckle.

Turn the head beneath the hood. Measure both ear clearances as the cloth lags. Follow the rear corner past the boot on steep steps and through the recovery.

## Animation pass

[Blender script](../src/finish_elf.py) · [Pose review](../src/review_export.py)

| Rigged child | Height at rest | Triangles | Joints | Plate action | Evidence |
| --- | ---: | ---: | ---: | --- | --- |
| [113](../rigged/113.glb) | 1.2662 m | 16,098 | 57 | `action_113_gust` | [Poses](poses/113.png) · [Measurements](poses/113.json) |
| [123](../rigged/123.glb) | 1.3114 m | 15,240 | 50 | `action_123_lean` | [Poses](poses/123.png) · [Measurements](poses/123.json) |
| [133](../rigged/133.glb) | 1.2077 m | 15,882 | 38 | `action_133_scoop` | [Poses](poses/133.png) · [Measurements](poses/133.json) |
| [143](../rigged/143.glb) | 1.2963 m | 16,808 | 53 | `action_143_climb` | [Poses](poses/143.png) · [Measurements](poses/143.json) |

Each rig carries `idle-loop`, `walk-loop`, `run-loop`, `turn` and the listed action, keyed at 30 fps. Locomotion is in place. The hips turn a quarter circle. The two materials use vertex colours and UVs. Connected pieces of metal each follow a single bone.

- **113** turns into the wind. The hood follows the head, with extra motion in the ears. Both cape wings lift over the sleeves. The harness rides the centre of the cape, with two mitten controls under the front point. A separate rear control keeps the back clear of the legs.
- **123** leans forwards with the boots off the ground in the saddle pose. The two shirt panels fold separately from the jacket and the rear vent stays open. A spherical pommel gauge of radius 35 mm follows the seat marker, 220 mm forwards and 170 mm above it. The closest point on the set of closures was 20.25 mm clear of this sphere across all 65 action frames. This is a proposed fit. A real mount and saddle still need checking.
- **133** scoops the front hem with both hands. Two corner controls gather the fabric to the fingers through the lift, while the middle hangs from four linked bones. The rear panel has its own control. The closest finger vertex on each hand stayed 1.40–2.97 mm from the front apron through frames 17–47. There were no finger intersections with it in any of the 65 action frames. The sling is empty. The clip has no simulated load or moving fruit.
- **143** turns under the hood and lifts the left boot about 207 mm. The split coat and sash follow the bent knee. The rear cape point trails behind. The test checks the boots against this cape without a physical stair.

### Run from the wardrobe studio

```sh
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf.py -- 113 123 133 143
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_elf.py -- --check-contacts
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_export.py -- --fast 113 123 133 143
python3 src/validate_rig.py rigged/113.glb rigged/123.glb rigged/133.glb rigged/143.glb
"$GODOT" --headless --script "$PWD/rig_smoke.gd" -- "$PWD/rigged"
```

All four files passed the Python validator and the Godot 4.8 smoke test. The `--check-contacts` pass reloaded the exports, checked both gauges above and tested the two capes against the sleeves, trousers, coat panels, plaits and any loose shirttails on every integer frame of all five clips. Those pairs were clear. The sash on 143 overlaps the coat where it wraps around the waist.

All four static sheets and four exported pose sheets were visually inspected. The inspection caught a sleeve through the rain cape, a folded front point on the school cape and a drifting apron grip. The new cape weights, clearance for the plaits and two apron corner controls address those issues. The final sheets showed no obvious tearing or anatomy faults. The static sheets used 4–6 samples. The pose sheets for 113 and 143 used `--fast`, 123 used four samples and 133 used three. The run view for 123 uses frame 4. A fresh run of the shared review now selects frame 7.

The pose review reloads each GLB in Blender 5.3.1 and measures named pairs every second frame, plus the selected view and final frame of each clip. Each sheet shows idle, walk, run, turn and the same action frame from three directions. The review uses triangle intersections. It does not measure penetration depth or cover every pair of layers. Hair overlaps the ear roots where it frames the face. The hoods, braids and hanging cloth have baked motion. No live cloth, weather or game-client integration was tested.
