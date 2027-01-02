# Motion tests for four Foxfolk children

[Study notes](fox-cubs.md) · [Rig builder](../src/finish_cubs.py) · [Export review](../src/review_cubs.py)

The rig builder opens each child’s saved study, removes isolated stitch dashes, reduces sections according to their size and function, unwraps the surviving surfaces and assigns colour per corner. The two opaque materials separate dyed surfaces and hardware. It leaves the studies unchanged. Each cub keeps its own joint heights, ear pivots, foot spacing, tail length and clothing cut. The shared armature layout includes grip and sole markers and seven brush bones. Each export contains in-place idle, walk and run loops, a 90° turn and a 64-frame action at 30 fps.

| Rig | Triangles | Joints | Plate action | Review |
| --- | ---: | ---: | --- | --- |
| [713](../rigged/713.glb) | 17,345 | 42 | `action_713_kneel` | [Poses](poses/713.png) · [Pairs](poses/713.json) |
| [723](../rigged/723.glb) | 17,347 | 63 | `action_723_highstep` | [Poses](poses/723.png) · [Pairs](poses/723.json) |
| [733](../rigged/733.glb) | 17,364 | 40 | `action_733_cross` | [Poses](poses/733.png) · [Pairs](poses/733.json) |
| [743](../rigged/743.glb) | 17,331 | 43 | `action_743_balance` | [Poses](poses/743.png) · [Pairs](poses/743.json) |

## Fitting decisions

**[713 · In the First Snowdrift](../../veyr-wardrobe/plates/713.md)** — The visible cuff meets the boot top. Its concealed blue continuation extends farther inside the shaft. The right knee drops to 0.8 mm above the floor at frame 32 and the left foot stays forward. The cords swing both mittens clear of the bent knee and the brush swings away from the back boot. Across all action frames the projected cuff overlap along each shin remained at least 65.73 mm.

**[723 · On the Way to the Paddock](../../veyr-wardrobe/plates/723.md)** — The drawing shows folded boot tops. Each cuff uses ten rings from the folded and raised profiles in the original study. Row controls turn them up before the high step and fold them down again. The left trouser leg originally shared a mesh with the right cuff and one daisy shared a mesh with the opposite paw. Both were separated for skinning. The boot lip rises from 129.1 to 178.8 mm above the ankle marker. The minimum projected overlap along the shin was 81.65 mm during the raised interval, frames 13–51. These axial projections measure height coverage. They do not prove a watertight fit around the leg.

**[733 · The Harvest Dance](../../veyr-wardrobe/plates/733.md)** — The dancer looks down, lifts the left shoe before crossing and swings the apron towards the left. The two feet turn in separate arcs. Between frames 26 and 38 all 26 sightlines from the centre of the paired eye meshes to the two upper toe surfaces cleared the striped apron. The ray test covers the apron alone. The shared sole report leaves this plate blank because it recognises boots and clogs by name.

**[743 · The Wet Gangway](../../veyr-wardrobe/plates/743.md)** — The blue side of the mantle follows the wearer's right shoulder. I treated its gold piping as flexible thread and reserved rigid binding for the matching clasp. The two ear bases and two tips have separate pivots. The hood follows the head above the collar. The left and right boots lift in sequence while the arms rise. Each ear surface stayed at least 31.53 mm from the centre plane of the head during the action. That plane follows the crown seam. The test allows the ear roots to meet the bound edges of the openings.

## Review record

All four exported GLBs passed the Python rig validator and the Godot smoke test. All 16 selected pair definitions were clear at the sampled times in the five clips. I reviewed all four pose sheets. The first pass caught a mitten meeting a bent knee, a shoe passing through the supporting foot and a line of gold trim moving independently of the mantle. I corrected the swing of the cord, the foot paths and the trim weights. I saw no obvious tearing, exposed clipping or anatomy faults in the final sheets. The review does not cover every fold or every camera angle.

## Reproduction

Run in the wardrobe studio with Blender 5.3.1 and Godot 4.8 available.

```sh
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_cubs.py -- 713 723 733 743
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_cubs.py -- --gauges 713 723 733 743
"$BLENDER" -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_cubs.py -- --fast 713 723 733 743
python3 src/validate_rig.py rigged/713.glb rigged/723.glb rigged/733.glb rigged/743.glb
"$GODOT" --headless --script "$PWD/rig_smoke.gd" -- "$PWD/rigged"
```

The pair reports use re-imported triangles every other frame plus the selected view and clip end. Each sheet shows one pose from each clip and two additional views of the action. The review sheets use three samples at the fast resolution. The study's separate garment layers and sculpted tufts remain. Accessories and cloth use baked motion. No live weather, full cloth simulation, collision depth, game controller or distant LOD was tested.

The separate [ground check](ground.json) measures all skinned geometry regardless of naming. Both shoes on 733 were included. The lowest vertex on this figure was on a shoe in every clip, at ground level to the nearest 0.001 mm in the lowest sampled pose.
