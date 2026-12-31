# Active wind on the close wardrobe

[All 213 close rigs](wind-coverage.json) · [Trial summary](wind-summary.json) · [Paired results by actor](patch-trials.json) · [Godot guard](contact_patch.gd) · [Rebuild](run_chain_study.py)

This standalone experiment drives one secondary chain per actor while Godot plays the five original clips. It compares skinned surfaces before and after the wind offset at identical animation times. The approved assets and the game client stay unchanged.

## What moved

The first pass exposed two chains whose bones rotated without moving weighted vertices. For this study 921 uses the rear plait instead of the unweighted locks and ends. V111 uses the topknot instead of the unweighted front control. The plait travelled 78.40 mm and the topknot 20.76 mm at peak. All 213 rigs now have measured mesh movement in this experiment.

V108 uses one combined surface. The [capture splitter](split_v108_capture.py) matched all 15,411 imported triangles to the source geometry and restored 44 part labels for the audit. It found zero corner error and measured the storm flap against 43 other parts. This prevents a single mesh from passing with no pair comparisons.

## Paired contact results

The first trace covered 21,300 sampled poses and 1,080,400 named surface-pair comparisons across 213 actors. On 78 actors the unguarded offset introduced contact between two parts that were clear at the same time in the authored motion. The other 135 had no new pair in that trace. Only the 78 affected actors enter the following comparison.

| Wind trace | New contacts without guard | With first guard | After the 623 refit | Actors with remaining contacts after refit |
|---|---:|---:|---:|---:|
| Fitting trace, 10° | 1,981 | 335 | 334 | 55 |
| Changed direction and gust timing, 10° | 1,875 | 426 | 422 | 63 |
| Crosswind, narrower limits | 302 | 118 | 116 | 26 |

Each row compares 463,300 part-pair samples per condition. A contact counts once per named pair and sample, regardless of how many triangles overlap. The original measurements remain in the paired results. The last two columns replace only the 623 measurements with the [separate follow-up](feathers-623/comparison.json). Twelve of these 78 actors have no newly intersecting pairs in all three sampled traces after that change. Contacts already present in the authored mesh remain, and the same two touching parts can intersect differently under load.

The first two traces use the original calibration budget of 10° across the chain. Crosswind uses the same smaller angular limit on both sides of each comparison. The [capture script](capture_chain_contacts.gd) lists the choices. Long hair and brushes use 3°, flight feathers and many draped parts 1.25°, and short attachments and remaining chains 1°. These are exploratory fitting limits. The crosswind also changes the airflow, so the difference between rows cannot isolate the effect of a smaller limit.

## How the guard works

The [fitter](fit_contact_patch.py) selects actual triangle pairs covering the failed poses of the first trace. The 78 [per-actor fits](chain-patches) contain 535 pairs described by 2,336 points with their bone weights and inverse-bind positions. Each patch is tied to its exact close GLB. The [fixture](test_contact_patch.gd) validates registration, malformed data, reset, invalid time and removal of stale contact exemptions. A separate playback test ran 93,444 steps, made 3,607,367 candidate pair checks and backed off 7,513 times.

On every pose, the guard first records which fitted triangles intersect before adding wind. It checks the proposed bend at five fractions and backs off before the first rejected step. A contact exemption lasts one pose. A new triangle pair outside the selected subset can still intersect.

For [623](../../../veyr-wardrobe/plates/623.md), the first guard actually increased contacts from three to four in the changed wind. The fourth and third left flight feathers needed a larger patch. The [refit](fit_623_feathers.py) uses 34 triangle pairs from that second trace. Use [the revised fit](feathers-623/623.json) for further experiments on this actor. The first two traces are now fitting data for 623. The independent crosswind check also went from two contacts to zero while retaining 6.12 mm peak feather movement. These checks do not address the vest knots against a physical saddle.

## Reproduce

From the wardrobe 3D directory, use Python 3, Blender 5.3.1 and Godot 4.8. The first command builds the study, including the original 623 result. The second runs the separate refit. Use a fresh output directory with room for intermediate meshes and transform captures.

```bash
set -eu
out="$(mktemp -d)/wind"
python3 response/live/run_chain_study.py "$out" --jobs 3
python3 response/live/compare_623.py "$out"
```

The [Blender audit](audit_chain_contacts.py) reconstructs vertex positions from Godot bone transforms at 60 Hz with ten samples per clip and wind direction. It includes signed wind, vertical airflow, carrier motion, wetting, freezing and thaw. The evaluator checks every section moving at least 0.01 mm against the others, with bounding-box rejection before triangle tests. It excludes self-contact within one part, motion between sampled frames and morph offsets. The folding hoods on 413, 423, 433 and 443 require separate morph-aware checks. The unguarded paths are negative controls. Keep the trial outside the client and separate from any existing multi-chain fit on the same bones.

## Next review

Start with 513's left pocket, split coat and toggles, followed by V412, V305 and 541. The [per-actor trial data](patch-trials.json) gives the first affected clip, 60 Hz frame, direction, state flags and part names. Continue checking all secondary parts, including off-axis contacts, independent of this one-chain test. No production collision or GPU record is granted by this study.
