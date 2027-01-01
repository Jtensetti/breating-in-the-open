# V102 — Steam valve cleaner live-response fit

Source branch head: `17d3e3069f931eb0e1583908a080d3dc44941dd4`  
Source GLB: `ef8fb73ba0c6075db8056b605920bc432f5932e15c7165ffc99c8cf93265db0c`

## Scope and ownership

Only the eleven imported tail bones (`tail_0` through `tail_10`) are live-owned. They drive the named `Grasping tail` and `Tail scutes` sections. The valve mechanism, hands, guards, coolant tubes, cooling shells, clothing, anatomy, authored action and all locomotion remain animator-owned.

The coolant tubes and shells have no dedicated secondary bones in this GLB. They are bound to hips/leg bones, so no tube or shell dynamics were invented.

## Sampling

Each scenario uses the actual imported GLB, all five actual clips, and a 360-frame crossfade sequence at 60 Hz:

- `action_V102_regulate`: 129 paired poses
- `idle-loop`: 145 paired poses
- `run-loop`: 41 paired poses
- `turn`: 73 paired poses
- `walk-loop`: 61 paired poses
- crossfade: 360 paired poses

Total: **809 authored/live pose pairs per scenario**.

The Blender BVH audit covers both moving named sections against each other and all 37 animator-owned named sections: 75 section pairs, or 60,675 pair/pose checks per scenario. Gust, reverse and still introduced zero new sampled section-pair intersections. The tail and hip harness already overlap in the authored base; guarded motion changed eight triangle-pair sets in gust and two in reverse but did not introduce a new intersecting section pair. This is reported rather than concealed.

## Guard

Seventeen skin-weighted point probes cover nearby tail relationships with Tail scutes, angular binding, coat braid, hip harness, jacket body and both cooling shells. Each threshold is 75% of the minimum distance measured across all 809 authored poses. More distant relationships remain in the full BVH audit instead of being promoted to point guards.

The accepted controller keeps the whole tail to a 0.15-degree additive bound with the shared membrane response profile. Gust peaks were 0.1381 mm (`Grasping tail`) and 0.1369 mm (`Tail scutes`); reverse peaks were 0.1395 mm and 0.1386 mm. Still peaks remained below 0.00025 mm. No unsafe authored baseline or controller backoff occurred in the representative captures.

The ordinary unguarded control also introduced no new sampled intersection, so this run does not claim that a guard prevented an otherwise observed representative collision. A deliberately nonrepresentative 10-degree unguarded overdrive is retained as a rejected control: it moved the tail by 9.17 mm and changed 131 overlap triangle-pair sets against the already-contacting hip harness. Production limits and guards were not weakened.

## Plate-specific result

`Flow wheel` is exclusively driven by the imported `valve` bone and turns **58.0000 degrees relative to chest** during `action_V102_regulate`. `Fixed grille` and `Return wheel` are exclusively chest-bound and show zero relative rotational drift. The left exposed-finger hand approaches the Flow wheel to a minimum sampled 2.7288 mm vertex gap at action frame 71 with no sampled triangle overlap; the left guard remains 45.1433 mm clear.

Across the action, the guarded live tail has no sampled triangle intersection with either coolant tube or either cooling shell. Minimum sampled gaps are 59.9278 mm to coolant and 21.5628 mm to a cooling shell for `Grasping tail`; `Tail scutes` remain at least 116.6116 mm and 72.5865 mm away respectively.

## Godot lifecycle

Godot 4.8 completed 20,675 checks with zero failures. The test covers stale-hash refusal, strict begin/end ownership, exact reset, dry/wet attenuation, freeze hold, thaw response, long-hitch refusal, 1,188 forced rotations (31 rejected), and 14 weighted collapsed-probe cases (14 rejected). The first final-only lifecycle sampling method is retained as a rejected trace; the accepted test records peaks over the stage and changes no controller or guard parameter.

## Evidence boundary

These are discrete 60 Hz CPU-skinned samples plus Blender BVH checks. They do not prove continuous collision, torque, grip force, cloth simulation, GPU rendering, hardware performance, crowd behavior, global integration or game-client behavior. The montage is a Blender material approximation for manual comparison, not a Godot GPU capture.
