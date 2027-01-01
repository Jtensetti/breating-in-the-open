# V115 — The Snowdrift Driver live-response fit

This isolated package binds to close GLB SHA-256
`4a399f44fa1f6cf222160840c37ecdddc31ee7aa19707fcad54f0b7dcae33650`
at source HEAD `a349a8bae863f961dd6313e99aa0a9bb261db8bf`. It does not edit the
character, rig, materials, LODs, portraits, shared live helper, production
status, registry, client, Git branch, commit or remote.

## Ownership and plate intent

The seated drive action, shoulder glance, `Seat`, head, chest, hips, ear roots,
goggles, padded hood, jacket panels and hems, and the complete seven-joint
`brush_00` through `brush_06` chain remain animator-owned. The brush already has
authored action tracks and is not double-driven. Live ownership is deliberately
limited to unkeyed additive response on `ear_tip.L` and `ear_tip.R`, with a
0.35-degree limit on each distal tip. The `fur_fox` coefficients are normalized
art-direction parameters, not measured material physics.

The plate asks for a seated figure, brush below the jacket, a rearward shoulder
glance and a hood/headrest check. The exact action contributes 129 authored/live
pairs at 60 Hz. The protected brush and jacket have zero BVH intersection frames
in both authored and live captures, and protected geometry has exactly 0.0 mm
authored/live vertex delta. The source motion report also records a 49.16 mm
minimum brush-to-floor height at 30 Hz. The GLB contains a `Seat` control but no
headrest mesh, so hood-to-headrest clearance cannot be measured from these
bytes; no vehicle/headrest result is claimed.

## Response, weather and collision audit

Gust, reverse signed wind, updraft, carrier velocity, still air, dry, wet,
frozen and thaw states are exercised across the five imported clips and a
360-frame active crossfade. Each of four scenarios captures 809 authored/live
pairs: 129 drive action, 145 idle, 41 run, 73 turn, 61 walk and 360 crossfade.
The exact captured topology contains 26 named sections. Both moving ear
sections are checked against every named section, excluding self-pairs, for 49
section pairs and 39,641 pair/pose checks per scenario.

The retained 0.35-degree fit introduces zero new named-section BVH contact
pairs in gust, reverse, still and isolated unguarded controls. Peak exact-vertex
motion is 0.349076 mm in gust, 0.350120 mm in reverse and 0.000238 mm in still
air. No runtime backoff or unsafe-baseline event occurs in the retained four
captures. Dry and wet peak summed angular response in lifecycle testing are
0.321092° and 0.250229°. Frozen relative drift is 0.0° and thaw change is
0.039565°.

Lifecycle testing executes 28,470 checks with zero failures. It covers exact
hash rejection, begin/end discipline, hitch rejection, restoration, strict
ownership, dry/wet response, freeze/thaw, active action evaluation and 72
forced angular guard controls. Nine forced controls are rejected and retained
verbatim in `V115_rejected_candidates.json`; no rejected pose is accepted.

## Existing source defects and visual review

This is not an intersection-free source model. Both cupped-ear meshes already
overlap the guard-hair/throat mesh and the ice-goggle mesh in all 809 authored
samples. Live response retains those four pre-existing named-section contact
pairs rather than introducing a new pair, but triangle membership inside the
already-overlapping ear/hair pairs changes in moving scenarios. This is a
source-model fitting defect, not evidence that the defect was repaired.

The exact concept comparison shows a substantially more compact, faceted and
toy-like source model than the concept's tall, naturalistic fox anatomy. The
lime jacket, diagonal closure, pink/black trousers, goggles, hood, guards and
orange/white brush remain recognizable, but fur volume/direction, fabric bulk,
seams, pockets, fasteners, boots and lens/material detail are simplified. The
same-pose authored/live montage confirms that the accepted response is subtle
and isolated at the ear tips; brush, hood, jacket and seated silhouette are
unchanged.

## Scope limits

The collision result is exact imported topology with discrete 60 Hz sampled
BVH plus selected fitted point probes, not continuous collision detection. The
visuals are Blender proxies from captured Godot CPU-skinned transforms, not
Godot GPU output. No continuous cloth, physical force/load, hardware
performance, headrest, gameplay integration, client, crowd, LOD, portrait,
global quality or production-completion claim is made.
