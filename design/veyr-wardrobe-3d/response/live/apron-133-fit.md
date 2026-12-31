# 133 — The First Apples: active apron fit

[Original plate](../../../veyr-wardrobe/plates/133.md). The action is a two-handed
scoop of the front panel while the rear panel hangs independently. The accepted
close rig is unchanged. This optional layer guards the four authored front apron
joints and the independent rear panel. The existing additive cloth layer uses the
shared linen profile (an artistic textile proxy, not a measured physical weave)
and 1.5-degree total angular limits. It retains the keyed animation as the base.

A local fit of skin-weighted point distances initially failed: 12 and 36 new
intersecting named-pair poses in gust and reversed flow. An unguarded gust
control reproduced 19 new pair-poses. Observed contact triangles and their
one-ring neighbours were then fitted as original weighted triangle patches:
front apron against gathered trousers, right fingers and laced waistcoat.
At each frame, baseline SAT contact state is cached; AABBs expanded by 2 µm
conservatively exclude distant triangle pairs before SAT checks. Candidate
additive bends that create a new local patch intersection back off; existing
authored contacts are not removed by this layer.

The independent Blender 5.3.1 BVH audit uses actual Godot 4.8 imported topology,
bind matrices, weights and captured authored / active bone transforms.
Both gust directions evaluate all five clips and the 360-frame crossfade
sequence (809 paired poses per trace at 60 Hz). Rotating world wind, updraft,
carrier velocity, dry, wet, wet-frozen, and thaw states are supplied explicitly.
These are sampled collision tests, not continuous cloth physics.

| Trace | New intersecting pair-poses | Backoffs | Front excursion mm | Rear excursion mm |
|---|---:|---:|---:|---:|
| [Unguarded](apron-evidence/control.json) | 19 | 0 | 4.465 | 5.156 |
| [Point-only gust](apron-evidence/point-gust.json) | 12 | 5 | 4.465 | 5.156 |
| [Point-only reverse](apron-evidence/point-reverse.json) | 36 | 7 | 4.412 | 5.112 |
| [Patch + point gust](apron-evidence/guard-gust.json) | 0 | 140 | 4.465 | 5.156 |
| [Patch + point reverse](apron-evidence/guard-reverse.json) | 0 | 176 | 4.412 | 5.112 |

Each guarded trace includes 439 dry, 193 wet and 177 wet-frozen samples, and
13,753 named pair-poses (27,506 total). No unsafe baseline guard state was
reported, but existing geometric overlaps persist — notably waistband, sleeves
and apron ties and the trouser panel during scoop. Existing-contact triangle
membership also changes in 1,626 / 1,566 pair-poses. No newly contacting named
pair in these samples does **not** mean every contact is clean. The local patch
guard evaluated tens of millions of broadphase candidates in the test. It is
not suitable for a crowd performance sign-off; optimize/cache the contact
candidates and profile real hardware before adoption. It does not simulate
cloth folds, apple mass or gameplay contact. No client integration or acceptance
record is created.

## Reproduce

From the complete design wardrobe root, using Godot 4.8 and Blender 5.3.1:

```sh
base="$PWD/response/live"
out=$(mktemp -d)
for mode in gust reverse; do
  godot --headless --script "$base/apron_stress_133.gd" -- "$PWD/rigged" "$out/$mode" "$mode" 133
  blender -b -t 2 --python-exit-code 1 -P "$base/audit_apron_133.py" -- "$out/$mode/133.json" "$out/$mode.json"
done
```

[Fit driver](apron_fit_133.gd) · [Capture](apron_stress_133.gd) ·
[Point fit](fit_apron_probes_133.py) · [Patch fitting](patch_apron_probes_133.py) ·
[Measured probe manifest](apron_probes_133.json) · [Independent audit](audit_apron_133.py).
To regenerate, capture unguarded gust, generate the unpatched point manifest,
then capture initial gust and reverse. Their audits deliberately fail and leave
the measured reports. Merge both reports' introduced sample lists per named
pair and fit the patches before rerunning the guarded traces. Use a disposable
copy of the probe manifest so the reviewed asset is not replaced accidentally.
The prior [point-only still-air trial](apron-evidence/point-still.json) remained
within 0.00025 mm of the authored animation.
