# Elf hair fit and stress checks

The opt-in controller in [fitted_hair.gd](fitted_hair.gd) supports six high-detail rigs with a common four-link chain. Install it once per actor using a shared [material library](../../materials/library.gd), the imported skeleton, its plate ID and an independently verified source GLB digest. A different digest or unsupported plate must leave the actor on its baked animation. Package the JSON manifests, including hair_probes.json, in exported builds.

```gdscript
var fit = preload("fitted_hair.gd").new()
var enabled = fit.install(rig, plate, sha256, library)
# Manual animation evaluation each tick
if enabled and fit.begin_pose():
    player.advance(delta)
    if not fit.end_pose(delta, world_wind, world_velocity, kemi_flags):
        fit.reset()
else:
    player.advance(delta)
```

Use one driver for the chain. Retain the controller for the actor lifetime. Call reset before seeks, discontinuities and swaps. Plate 111 reuses the [pack-space guard](pass-runner-fit.md) with an optional material profile. The historical default is unchanged. For 112, a reversible 2° rotation at hair0 in the head parent frame fits loose hair behind the woven harness. This fit remains active in still air and at zero wind strength. Disable the driver after reset to return to the original pose. Neither GLB bytes nor gameplay collision shapes change.

The other five plates use skinned point pairs. Every sixteenth authored pose, the fitter samples vertex proximity over selected areas, groups hair probes at least 30 mm apart in a reference pose and uses 70% of sampled pair distance as a backoff threshold. Each runtime probe follows the original inverse bind matrices and skin weights. These are engineering margins selected for this trial. They estimate contact risk. The BVH audit independently checks triangles, including features outside those probes.

## Evidence

Godot 4.8 sampled all five clips and a 360-frame sequence with five 0.2 s crossfades at 60 Hz. The sequence visits idle, walk, run, turn, the plate-specific action and idle. Each wind trace tests 809 poses per plate, comprising 439 dry, 193 wet and 177 wet-frozen samples, including thaw. A rotating horizontal flow with a vertical component and periodic gusts is combined with time-varying carrier velocity. The second trace reverses both and scales the wind by 1.25. For each pose, the audit uses the imported Godot topology, bind transforms, skin weights and both the original and the fitted bone matrices. The Blender 5.3.1 BVH audit checks all named pairs, with a conservative broad phase, and asserts that obstacle positions remain unchanged.

| Plate | Moving hair | Pairs | Peak difference from authored pose, mm, gust / reverse | Backoffs, gust / reverse |
|---|---|---:|---:|---:|
| 111 | Silver braid | 9 | 11.872 / 11.897 | 7 / 2 |
| 112 | Loose silver hair | 7 | 24.105 / 26.042 | 0 / 0 |
| 131 | Copper fall | 6 | 15.088 / 15.190 | 0 / 0 |
| 132 | Dark ringlets | 6 | 7.780 / 7.806 | 0 / 0 |
| 141 | White plaits | 6 | 15.716 / 15.781 | 0 / 0 |
| 142 | Silver plait | 8 | 18.450 / 18.552 | 1 / 0 |

Across the two wind traces, 9,708 fitted samples and 67,956 named pair checks yielded zero sampled triangle intersections. For 112, the original animation had 12 frames intersecting Woven Y. The unguarded material wind trace yielded 33 such frames, 26 of them new. The fitted version had zero in both wind traces and a separate 809-frame still-air test. Differences from authored pose on 112 include the root fit. The still-air correction alone moved a vertex by up to 15.192 mm. A separate lifecycle test completed 2,742 checks covering stale digests, repeated pose restoration, resets and hitch recovery.

[Wind](hair-evidence/gust.json) · [Reversed wind](hair-evidence/reverse.json) · [Still air](hair-evidence/still.json) · [Unguarded control](hair-evidence/unguarded.json) · [Lifecycle](hair-evidence/restore.txt)

Coverage is limited to these meshes, traces, times and selected pairs. This does not certify continuous collisions, self-contact, crowd cost, other rigs, live client integration or visual approval. Check fit and transitions in the renderer before promoting. The authored control remains unchanged in the original GLB.

## Reproduce from the 3D wardrobe directory

Use a fresh scratch directory. The control audit requires reproduction of the known 112 defect.

```bash
set -eu
base="$PWD/response/live"
out=$(mktemp -d)
godot --headless --script "$base/test_fitted_hair.gd" -- "$PWD/rigged"
for mode in gust reverse still unguarded; do
    set --
    case "$mode" in
      still) set -- 112 ;;
      unguarded) set -- 111 112 ;;
    esac
    godot --headless --script "$base/hair_stress.gd" -- "$PWD/rigged" "$out/$mode" "$mode" "$@"
    OPENBLAS_NUM_THREADS=1 blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
      -P "$base/audit_hair_stress.py" -- "$out/$mode" "$out/$mode.json"
done
# Python with NumPy and SciPy
OPENBLAS_NUM_THREADS=1 python3 "$base/fit_hair_probes.py" "$out/gust" "$out/regenerated.json"
cmp "$out/regenerated.json" "$base/hair_probes.json"
```
