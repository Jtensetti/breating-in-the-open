# Wardrobe live response layer — isolated production checkpoint

This module supplements the baked five-clip GLBs on the design branch. It does
not change any authored GLB, existing model acceptance records, or game client.
It bridges a previously missing case: a bounded environmental offset while
the animator is still driving the secondary joints.

## How to integrate

1. Instantiate one `wardrobe_live_layer.gd` for one imported Skeleton3D.
2. Register each individually reviewed chain; give the rest-space anchor-to-tip
   vector, a conservative total angular budget (25 degrees is the hard safety
   maximum, not a recommended fitting value), frequency and an explicit
   clearance callback. The capsule/probe helper `bone_clearance.gd` is one
   option. Its dimensions must come from the actual mesh; do not reuse the
   synthetic fixture dimensions.
3. Switch the AnimationPlayer or AnimationTree to manual evaluation and drive
   it at the presentation tick. Call `begin_pose()` before evaluating the
   animator; call `end_pose(delta, world_air, world_velocity, flags)` only
   after the evaluation. The old additive pose is stripped before evaluation,
   and the new offset is applied to the newly evaluated base. No second
   free-chain driver can own the same bones.
4. World wind minus carrier/attachment velocity drives a two-axis bounded
   spring at 120 Hz. Wet offsets attenuate and damp; frozen offsets hold.
   Pass optional complete anchor velocities for turning heads or moving
   carriers. `strength` in [0,1] can fade out the contribution at distance.
   Call `reset()` before a seek, teleport or replacement. Recreate it for a
   different skeleton. Do not call reset after a newer animation evaluation.
5. The guard checks the authored base, then the candidate from base to full
   increment at five fractions. It backs off at the first rejection, and
   rechecks the combined result. An unsafe base is reported separately and
   not silently repaired. A missing or invalid callback fails closed except
   for explicit calibration tests.

The callback must check all relevant pairs (including cross-chain contacts)
and use the current pose. Capsules are skeleton-space, not physics colliders.
This is **sampled proxy clearance**, not continuous collision detection or
surface cloth simulation. The layer does not change gameplay status, hitboxes,
mass, reach, damage or conductivity. No audio or surface shader work is implied.

## Reproduce the current checks

Run from the wardrobe 3D directory with Godot 4.8 and Blender 5.3.1:

```sh
set -euo pipefail
timeout 60 godot --headless --script "$PWD/response/live/test_live_layer.gd" 2>&1 | tee live.log
grep -q '233 passed, 0 failed' live.log
! grep -E '^[[:space:]]*(SCRIPT ERROR:|ERROR:|Parse Error:)' live.log
# Negative control must exit 1, not 0.
timeout 60 godot --headless --script "$PWD/response/live/test_live_layer.gd" -- --negative-control || test "$?" -eq 1
timeout 300 godot --headless --script "$PWD/response/live/test_live_exports.gd" -- "$PWD/rigged" "$PWD/production/wind.json" 2>&1 | tee exports.log
! grep -E '^[[:space:]]*(SCRIPT ERROR:|ERROR:|Parse Error:)' exports.log
timeout 60 godot --headless --script "$PWD/response/live/test_live_blend.gd" -- "$PWD/rigged/111.glb"
```

[Full calibration](calibration-roster.json) covered 213 actual GLBs with five
clips and 12 samples per clip, for a total of 12,780 poses. Every imported
chain moved in each clip. In 12,649 samples the movement exceeded the
reporting threshold. The [initial run](calibration-results.json) covered
179 rigs. Unowned local rotations and owned joint positions remained
unchanged. Restoration returned the animation-only rotation. The independent 111 instance also matched the
restored pose through three actual 0.2 s crossfades (180 frames, 723 checks).
The synthetic guard stopped 83 of 240 high-wind steps with no sampled
collision. The negative control exited nonzero.

**Do not turn calibration into a shipping profile.** The 111 braid has a
known close fit against the top flap. I captured actual CPU-skinned GLB
triangles at 30 Hz, with no wind, four 8 m/s horizontal directions, and 8 m/s
updraft, settling first at the start of each clip. Each wind has 227 samples
and five named braid/garment pairs. The offline Blender BVH cross-check found:

| Total additive budget | No-wind collisions | Wind poses with crossings |
| --- | ---: | ---: |
| 10° | 0 / 227 | 105 / 1,135 |
| 3° | 0 / 227 | 18 / 1,135 |

[10° control](mesh10.json) · [3° control](mesh3.json). Both controls
cross the flap. The [plate-specific guard](pass-runner-fit.md) follows
two points on the skinned braid relative to the pack. With the same 3°
limit, [the guarded audit](guarded3.json) found zero crossings in 227
still-air poses and 1,135 windy poses. All five wind directions retained
measurable movement. These results cover the exact 111 mesh, the five
tested surface pairs and steady wind. Gusts, transitions and continuous
collision clearance still need separate checks.

```sh
# Expect exit 1 on these known negative controls, and a complete JSON report.
mkdir -p /tmp/veyr-111-capture
godot --headless --script "$PWD/response/live/capture_live_111.gd" -- "$PWD/rigged/111.glb" /tmp/veyr-111-capture 3
blender -b --python-exit-code 1 -P "$PWD/response/live/audit_live_111.py" -- /tmp/veyr-111-capture /tmp/veyr-111-report.json
```

The compact JSON records retain GLB hashes. The temporary full vertex capture
is not committed; the two scripts regenerate it. The offline audit checks
selected triangle intersections at sample times, not penetration depth,
continuous collisions, rendered appearance, cloth self-collision, the
world-space simulation, or performance on target hardware. Full per-plate
profiles, live integration and target CPU/GPU crowd measurements remain
separate production gates.

## External skill review

The following open-source guidance was consulted from
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills):
[animation](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/godot/godot-animation/SKILL.md)
for explicit pose ownership and real transition tests;
[physics tuning](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/disciplines/physics-tuning/SKILL.md)
for fixed steps, relative motion and bounded hitch handling;
[headless testing](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/godot/godot-gdscript-headless-testing/SKILL.md)
for real exit results, diagnostics and negative controls;
[performance](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/disciplines/performance-optimization/SKILL.md)
for the remaining target-hardware gate. The existing project tooling and
source layout were retained; no plugin installer or external code was run.

## 313 membrane fit

[The individually fitted four-wing controller for 313](wing-313-fit.md) adds opt-in signed wind/carrier response, wet attenuation and frozen/thaw behavior on the actual close imported rig. The independently audited rotating and reversed traces, still control and unguarded comparison each cover 809 paired poses and all 66 selected named mesh pairs. No sampled intersections occurred; lifecycle and forced-guard checks also pass. This is a partial membrane result only; coat, keeper cords, braid, antennae, weather materials, live distance tiers and rendering remain open. No full per-plate live verdict has been added.

## 341 membrane fit

[The individually fitted 341 near-pair controller](wing-341-fit.md) adds signed wind/carrier response, wet attenuation and frozen/thaw behavior with a tighter three-degree chain budget, hash-bound to the actual imported adult Merefolk Wingfolk close rig. The 25 fitted skin-weighted point-pair guards, four active traces of 809 paired poses and all 70 selected mesh pairs per pose yield zero sampled crossings; the lifecycle test runs 23,533 checks, zero failures, and exercises forced guard rejection. Shoulder fall, wrap, sash, hair, feelers, material/weather rendering, live distance tiers and hardware remain separate tasks; no full live verdict is added.

## 342 combined cape, sash and membrane fit

[The 342 courier controller](courier-342-fit.md) tests four membranes and the embroidered cape and sash at the same time. It preserves an actual failed point-only reverse-wind trace (two new cape/sleeve intersections) and adds an exact skin-weighted local triangle patch. The three final traces have zero *newly intersecting named pairs* in 415,017 sampled pair/pose tests. Baseline sleeve/coat/hair and attachment contacts remain visible in the evidence. No whole-character live approval.

## 421 relay coat and scarf

[The individually fitted riding coat and scarf controller](relay-421-fit.md) covers both front panels, both rear vents with their rigid swallow embroidery and the scarf. The point-only gust control exposed a new waist contact; a fitted six-by-six triangle patch prevents it. Final signed wind and still traces retain measurable movement without new named contacts in 303,375 pair/pose comparisons. The separate [saddle-insert trial](../../production/refinement/421-insert/README.md) removes the original overlap in authored and replayed live poses, without replacing the approved rig.

## V406 pinned silk, linen train and white crest

[First Voice of the Opera — individually fitted live response](opera-V406-fit.md) preserves the pin and drives silk/fringe, the linen gown/train and pleat, and crest feather offsets. Actual Godot 60 Hz gust, reverse and still traces, plus independent Blender BVH tests, cover 354,342 selected named pair/pose comparisons without new pair contacts. The final-note attachment test measures 58 exact cloth anchors, pin immobility, rigid metal fringe shape and silk-to-tail sampled gaps. Pose-matched visual proxy and 24,501 lifecycle checks accompany the work; inherited source contacts remain and full live quality approval is not added.

## 611 rescue rope and 612 fleece lining — combined feather response

[The individually fitted 611 Mountain Rescuer](weather-611-fit.md) covers the
rope and three tail fans during landing flare. The point-only gust and
reverse tests introduced one and six named intersections respectively.
Three fitted local skin-weighted triangle patches eliminate those new
named contacts in the repeat tests. The signed wind and still traces
compare 393,174 named pairs/poses. Existing attachment overlaps remain.

[The individually fitted 612 Shaft Guard](weather-612-fit.md) covers the
two fleece openings and the three tail fans during the buckle release.
Point-probe backoffs occur in signed wind; all 509,670 final named
pair/pose comparisons have zero newly intersecting named pairs, and the
unguarded trace also passes that criterion. Both use independently fitted
exact-hash resources, retain actual pose-matched whole-character visual
proxies and lifecycle/negative-control evidence, and do not replace the
approved close rigs. These are bounded CPU-skinned secondary response
tests, not complete live or hardware approval.

## 631 pear pocket and 632 foundry sash

[631 Pear Picker](weather-631-fit.md) covers both hip ties and the three
tail fans while the loaded apron opens. Initial tests found new named
tie/apron and tail/waist contacts, so four local triangle patches were
fitted. [632 Bell Founder](weather-632-fit.md) covers the distal sash end
and three tail fans during mould bending while retaining the authored
apron, side laces and wing fold. The final six 60 Hz traces contain
876,147 sampled named-pair comparisons with no newly intersecting named
pairs. Inherited attachment intersections remain. Actual Godot lifecycle
checks, failed controls for 631, and matched central-action visual
evidence accompany the independently fitted resources. No full live,
shader, hardware or client approval.

## 641 pilot and 642 singer — additional individually fitted weather tests

[641 Channel Pilot](weather-641-fit.md) and [642 Bell Singer](weather-642-fit.md)
use the individually weighted distal sash ends and feather fans. Six final
60 Hz traces compare 689,268 named pair/poses with zero newly intersecting
named pairs. [642 combined vine fit](weather-642-vine-fit.md) additionally
owns the two three-joint front/back silk falls; a failed reverse trace
showed five new vine/hem contacts, corrected by a fitted 10-by-6 local
triangle patch. The three final combined traces add 424,725 sampled
comparisons with zero new named contacts. Atlas-specific active action
audits, measured gust/reverse/still poses, lifecycle and actual pose-matched
visuals accompany these exact-hash resources. Existing attachment overlaps,
full actor coverage, continuous contact, weather shader and hardware
validation remain open. Do not stack narrow and combined layers on 642.
