# S402–V101 live-response continuation

Source branch head: `4e9161b47ad3482ef5b44a7fe0a068203f77a9cf`  
Published continuation head before this log: `ee589946d00d67758cce22b42fcb2d502871e297`

This batch adds isolated, hash-bound live-response trials for S402, S404 and
V101. It does not change any model, rig, animation, LOD, material, portrait or
game-client asset. All results remain outside the global live-collision gate.

## Accepted trials

| ID | Sampled poses / scenario | Named-surface pair-poses / scenario | Godot 4.8 checks | Accepted result |
|---|---:|---:|---:|---|
| S402 | 809 | 222,475 | 19,229 | 0 unsafe authored bases; 0 introduced contacts in gust, reverse and still |
| S404 | 809 | 236,228 | 21,629 | 0 unsafe authored bases; 0 introduced contacts in gust, reverse and still |
| V101 | 809 | 68,765 | 20,192 | 0 unsafe authored bases; 0 introduced contacts in gust, reverse and still |

Each 809-pose set contains all five authored clips plus a 360-frame crossfade
sequence at 60 Hz. The evidence directories contain exact source hashes,
scenario audits, action measurements, Godot lifecycle results and matched
authored/live review montages.

## Corrections retained

- S402's first tail response used the scale-surface profile and produced only
  0.002 mm sampled movement. The failed gust and reverse traces are retained.
  The accepted controller uses the membrane profile for living tissue below
  the scales; the guards and pair coverage were not reduced.
- S402's first audit also counted animator-owned tail/scute sections in its
  active-response assertion. Ownership was corrected and all accepted
  scenarios were recaptured and re-audited.
- S404's first local lifecycle wording called a non-colliding angular sweep a
  rejection test. That trace was discarded. The published test reports it as
  angular stress and separately proves a deliberately introduced fitted
  triangle collision is rejected 1/1 and restored.
- V101's first ownership pass classified `Back map fold` as live-owned even
  though it receives no additive displacement. The section was returned to
  animator ownership and all accepted scenarios were recaptured and re-audited.

## Plate-specific results

- S402 preserves a 256.851 mm sampled plume-to-company-ship gap and a
  204.988 mm tail-to-pearl gap during the procession action, with no sampled
  triangle intersection.
- S404 settles the sash, pearl border and paired coat tails at distinct frames
  64, 83 and 92. The sampled pearl-to-split-tail gap remains at least
  40.868 mm.
- V101 moves the detachable panel through 73.774 degrees and 597.768 mm while
  retaining a 14.875 mm sampled panel-to-knee gap. The authored mechanical
  index and thumb approach the panel edge to 1.533 mm and 2.751 mm; all grip
  bones remain animator-owned.

## Project status and next work

The established counts remain unchanged: base models 213/213, motion 213/213,
close budget 213/213, additive calibration 213/213 and distance pairs 213/213.
Global live-collision approval remains 0/213 and crowd approval remains 0/213.
No hardware-performance claim is made. Because no source model, rig, distance
pair or material hash changed, the material registry and portrait rebuilds were
not rerun.

The next unclaimed catalogue ID is **V102**.
