# V113 — The Rail Breaker live-response fit

This isolated package binds to close GLB SHA-256
`321d8bb7c3402d9fe0f375b06df11f49831b3b00e738ca2f1bb189c059314e9d`.
It does not edit the character, rig, materials, LODs, portraits, shared live
helper, production status, or registry.

## Authored ownership

The rail-lift action, wrist pivots/bearings, gauntlets, cuffs, hands, battery
pockets, torso, horns, knees and boots remain animator-owned. Live response is
restricted to the existing `plait -> beard_tip` chain. The material coefficients
are the exact normalized artistic `hair` profile, not physical measurements.

The plate's motion check is covered independently at 60 Hz. Both bearing origins
remain coincident with their hand origins; grip span is 0.542083–0.927426 m;
left/right grip-height mismatch is 0–0.005923 m. Minimum exact mesh-surface
cuff-to-pocket clearance is 53.032 mm on the left and 57.767 mm on the right.
There are no cuff/hand/gauntlet-to-pocket BVH intersection frames in either the
authored or accepted live action, and action-owned vertex delta is 0.0 mm.

## Response fit and weather lifecycle

The accepted total angular limit is 0.24 degrees across the two beard joints.
Negative model-X wind is deliberately given zero response strength because the
plait/vest junction moves inward in that half-space. The signed wind is not
clamped or rewritten; it is conservatively rejected. Positive-X gust, updraft,
carrier velocity, dry, wet, frozen and thaw states remain exercised.

Across each of gust, reverse, still and isolated unguarded controls, the suite
captures 809 authored/live pose pairs: 129 rail-lift, 145 idle, 41 run, 73 turn,
61 walk and 360 crossfade samples at 60 Hz. Full named-section BVH covers 39
moving-vs-all section pairs, or 31,551 pair/pose checks per scenario. Final
introduced collision counts are zero in all four scenarios. Gust and reverse
peak at 0.943139 mm and 0.946563 mm; still is 0.000358 mm. This deliberately
subtle result is the largest tested fit retained with zero sampled introduced
overlap.

Lifecycle testing executes 22,111 checks with zero failures, including exact
hash rejection, begin/end discipline, hitch rejection, restoration, strict
ownership, dry/wet response, freeze/thaw and 72 forced angular guard cases (27
rejected). Dry and wet summed angular peaks are 0.216584° and 0.147657°;
maximum frozen relative drift is 0.039565° and thaw change is 0.079129°.

## Honest limits

This is exact imported topology with discrete 60 Hz sampled BVH, not continuous
collision detection. The visual review uses Blender proxy renders from captured
Godot CPU-skinned transforms, not Godot GPU output. No cloth solver, force/load,
hardware performance, gameplay integration, crowd, LOD, portrait or global
quality claim is made. The retained rejected-candidate report documents why
larger, more visible motion was not accepted.
