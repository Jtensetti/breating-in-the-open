# 811 Skeld Watch rescue-catch live response

This is an isolated, hash-bound Godot 4.8 live-response layer for atlas ID
`811`. It does not replace the authored rig and it does not edit the game
client, materials registry, portraits, global production status, or any other
ID.

## Source and plate read

The tested GLB is SHA-256
`10f5ee00ae434cb87489f765bcfb732fef71ddfbbb45779d70614076b93b45ba`
(Git blob `5f0dab0a9829c357f4384f4616af0b59a402cc6a`). The source proof also pins
remote HEAD, model source, plate and atlas-image blobs.

The Bearfolk rescuer is a broad, white-furred Skeld Watch adult in a red
padded weather coat. Her dark load harness and rear brass ring are functional
load-bearing shapes. The plate-specific action test is the catch moment when a
rescue line takes weight: padded cloth must settle below the straps without
changing the rear ring's diameter.

## Response ownership

The live layer owns only the two ears, pale tail, front apron/pocket, ochre
gores, short back skirt and side panels. The padded torso, shoulder webbing,
load belt, back load tab and brass ring remain authored-only. This is a
deliberate geometry choice: `Shoulder webbing` is 55.3% weighted to `quilt`, so
adding motion to `quilt` would move the harness itself and erase the visual
distinction between cloth settling and load hardware.

Five restrained chains are used:

| Root | Chain | Limit | Profile |
| --- | --- | ---: | --- |
| head | ear.L | 0.7 degrees | fur_bear |
| head | ear.R | 0.7 degrees | fur_bear |
| hips | tail | 1.0 degrees | fur_bear |
| hips | front | 0.5 degrees | canvas |
| hips | rear, train | 0.6 degrees | canvas |

The accepted gust peak displacement spans 0.924 mm (ears) to 2.141 mm (side
panels). Reverse air spans 0.926 mm to 2.119 mm. Every moving section crosses
0.1 mm in gust and reverse. Wet response settles below dry response; frost
holds the combined pose and thaw permits reversed response.

## Plate-specific catch measurement

The real imported `action_811_catch` has 129 samples at 60 Hz. At frame 44,
the median webbing-to-padded-body vertex separation reaches its minimum:

- nearest separation reduces by 4.555 mm;
- median separation reduces by 2.191 mm;
- mean separation reduces by 3.137 mm.

The brass ring's maximum vertex-pair diameter starts at 190.364061 mm and
ranges by only 0.000227 mm over the complete action. Its maximum authored to
live vertex delta is exactly 0.0 mm. This measures actual skinned meshes, not
chain movement. The cloth number is a discrete vertex-separation proxy; it is
not a pressure or soft-body simulation.

## Collision and lifecycle evidence

Each accepted environment samples 809 paired authored/live poses: all five
clips (`action_811_catch`, idle, run, turn and walk) plus the 360-pose
crossfade sequence. The exact BVH audit covers 220 named mesh pairs, or 177,980
pair-poses per environment.

| Environment | Unsafe authored bases | Introduced named-pair contacts | Pair-poses |
| --- | ---: | ---: | ---: |
| gust | 0 | 0 | 177,980 |
| reverse | 0 | 0 | 177,980 |
| still | 0 | 0 | 177,980 |

The lifecycle test passes 20,658 checks with zero failures. It rejects the
stale hash, restores all unowned rotations, rejects 19/19 deliberately
collapsed fitted probes, records 150 guard rejections across 648 exaggerated
rotations, rejects a one-second hitch, holds frost at 0.0 degrees drift, and
changes 0.893 degrees after thaw.

No local triangle patch was needed: 65 fitted point guards were sufficient,
the guard rebuilt byte-identically from the authored control capture, and the
complete point-only control was already clean. A first monolithic BVH
attempt was killed by shared-run memory pressure after pair 173/220. It is
explicitly rejected in the evidence. The accepted replacement uses eight
fresh-process moving-mesh partitions and asserts the exact same 220 pairs and
177,980 pair-poses before merging; coverage and collision criteria were not
reduced.

## Rebuild

Run `weather_stress_811_bear.gd` in Godot 4.8 against the exact approved GLB
for `gust`, `reverse` and `still`. Audit each capture with
`audit_weather_811_bear.py`; on memory-constrained workers pass moving indices
0 through 7 separately and merge them with
`merge_weather_audits_811_bear.py`. Run `test_weather_fit_811_bear.gd` against
the same GLB, `measure_catch_811_action.py` against an accepted trace, and
`visual_weather_811_bear.py` for shared-camera authored/live review.

The Blender matched visual is a proxy rendered from the actual Godot
CPU-skinned authored/live vertices. It approximates source vertex color,
metallic and roughness and is not a Godot GPU or weather-shader image.
