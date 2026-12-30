# Collars, velvet and flounces

[Pattern choices](shadow-lantern.md) · [Builder](../src/finish_shadow_lantern.py) · [Motion review](../src/review_shadow_lantern.py)

These rigs use independent cuts for movement. Their armatures carry a seat, two grips and two sole markers. Each has three in-place loops, a 90° turn and a separate 64-frame action sampled from frame 0 through 64 at 30 Hz. The recorded motion owns the moving panels, stiff trims and jewellery. A runtime controller would have to take ownership of specific chains before adding wind. There is no live cloth solver or sound in these assets.

| Plate | Action | Measurement on the exported rig |
| --- | --- | --- |
| [V104](poses/V104.png) | `action_V104_signal` raises the front of the storm collar as the mask tips down. | [Measurements](poses/V104.json) recover the forward direction from the lens centres and the head axis. Rays from the front of each lens test the collar, hood, cross wrap, head band and both outer panels. They sample two forward lines, not peripheral vision. |
| [V204](poses/V204.png) | `action_V204_stride` sends the left foot forward and the right foot back. The rear vent opens as the velvet swings. | [Measurements](poses/V204.json) include ankle separation along the line of travel and distances from buckle vertices to velvet, trim and embroidery. The separate triangle tests include both boots. |
| [V404](poses/V404.png) | `action_V404_stair` climbs three treads, gathering the feet at the top. Three separate joints lift the flounces from high to low with a delay. | [Measurements](poses/V404.json) record the soles, the relative height of each fall and selected contacts with a rigid stair gauge. The gauge stops 0.1 mm below each tread surface to allow sole contact. |

## Reproduce

Run from the 3D wardrobe directory with Blender. The check rebuilds the private patterns for a rest inspection and reads the exported rigs for UV and size checks. The review reimports the GLBs and evaluates the named pairs on every integer frame.

```sh
for script in finish_shadow_lantern check_shadow_lantern review_shadow_lantern
do
    options=""
    if [ "$script" = review_shadow_lantern ]; then options="--every-frame"; fi
    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P "src/$script.py" -- $options V104 V204 V404 || exit 1
done
```

The pose sheets show one sample each of idle, walk, run and turn, then the front, profile and back of the midpoint of the action. The steps are review geometry only. The reported `ground_check` uses every skinned mesh vertex. The shared reviewer's `lowest_sole_m` tracks boot-labelled pieces and can sit above the true sole. Trims and their attachment points deliberately meet. These checks cover named pairs on the sampled frames. Subframes, engine blending, arbitrary obstacles and live weather require a separate test.

## Pose inspection

I inspected all 21 cells of the three sheets at their exported size. The cerise silhouette remained visible through the back of V104’s shell. The top of the folding collar reached the lower mask with both eyes still clear. V204’s hands and bow remained distinct, the velvet opened over the split stance and the gold sun stayed above the rear vent. The broad brim reflects the studio key light in the action profile. In V404’s profile the two feet meet different treads. The rear view separates all three flounces and the front view shows the gold leg. I saw no obvious tear, penetration or broken limb in those samples.

| Rig | Recorded action |
| --- | --- |
| V104 | Collar control travel 90.7 mm, downward angle up to 19.3°. Both forward rays cleared all 65 samples. At least 96% of the sampled back-facing skirt positions had an outer shell behind them along the rearward axis. This is a geometric measure, independent of alpha sorting. |
| V204 | Peak separation 615 mm. The smallest sampled buckle-to-garment distance was 157 mm. I increased the left panel’s travel during the raised-knee phase after it caught the upper boot. |
| V404 | Each stair rises 126.5 mm and runs 279.4 mm. The three falls reached approximately 20°, 23° and 26° of rotation. The seven named groups cleared the stair interiors. The forward rays from the gold embroidery missed all three flounces throughout the climb. |

These cuts use simplified geometric trims and vertex colours with UV0. The near models do not include baked embroidery textures or distance meshes. The stair clip has authored hip travel and requires matching step spacing. Walk and run use controller-driven displacement.

The three GLBs passed `src/validate_rig.py` and an isolated Godot 4.8 headless `rig_smoke.gd` run on all 15 clips. I found no named crossings in 15,663 pair tests across 681 integer frames. The per-frame whole-mesh floor test and the separate `src/check_ground.py` sweep both bottomed out at 0.000 mm to three decimals. The [pattern and UV checks](shadow-lantern-checks.json) found 12,766, 17,604 and 13,900 triangles respectively, with no collapsed UV triangles.
