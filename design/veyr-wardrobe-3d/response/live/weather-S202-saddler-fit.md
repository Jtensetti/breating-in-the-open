# S202 · The Saddler's Seal · isolated live-response trial

This package adds a bounded, collision-checked presentation response to the
already verified S202 rig. It does not replace the authored model, rig, five
clips, materials, distance models or portrait. The tested input is the exact
`rigged/S202.glb` at SHA-256
`bdb27bef4cae18f5248694a7e658fd789dd55e9e1ac82ba7754b3ae0338c255a`.

## Plate decision

The plate asks for a backward prehensile-tail reach below two red ribbons and
for the six blue drops on the black-and-ivory fan to swing independently. The
authored action remains responsible for the deliberate tail reach and the two
ribbons. The additive layer owns the ten existing `tail_*` bones and the six
existing `drop*.L/R` bones only. It never owns the fan, ribbons, body, jacket,
hat or facial anatomy.

The tail uses the shared `scale` response profile. Its low flexibility keeps
the authored spiral and reach dominant: the largest sampled additive tail
vertex offset is 0.770 mm in the forward gust and 0.769 mm under reversed
flow. Each drop is treated as a hard ornament suspended on cord, so the shared
`cordage` profile controls the suspension response; this is not a claim that
the blue jewel itself bends. The six frequencies range from 2.25 to 2.75 Hz,
preventing lockstep motion while preserving the fan silhouette.

## Motion-check measurements

The 129-frame action was sampled at 60 Hz. Seventy-five vertices with more than
50% `tail_9` weight define the transparent tail-tip proxy.

- The tip remains below the lowest red-ribbon vertex in all 129 samples, by
  6.497–203.007 mm.
- The authored tip travels 27.413 mm along the backward axis relative to the
  seat proxy.
- The bounded live layer adds at most 0.747 mm at the tip.
- Each blue drop moves independently. Peak live vertex displacement is
  3.396–3.398 mm; pairwise response differences reach 0.130–0.435 mm.
- Drop-centroid paths differ rather than sharing a phase: 183.479–205.000 mm
  on the left and 357.418–381.850 mm on the right during this action.
- No new tail/ribbon or drop/fan triangle contact is introduced. Existing
  drop/fan contact is the authored suspension attachment and is retained.

## Collision fitting and audits

Twenty-six skin-weighted point guards were fitted from the actual imported
mesh across all authored clips and the crossfade. They cover close tail/body,
tail/seat, tail/scute, drop/drop and drop/fan regions. A guard threshold is 75%
of the smallest measured authored vertex-pair separation. The point guard is a
bounded runtime engineering guard, not triangle collision proof.

The independent Blender BVH audit compares authored and candidate CPU-skinned
triangles at identical times. Each of `gust`, `reverse`, `still` and the
unguarded control covers 809 poses: every frame of the five clips plus a
360-frame clip transition sequence. All 284 moving-section pairs are compared,
for 229,756 pair-poses per scenario. The final forward, reverse and still runs
have zero introduced-contact poses and zero unsafe authored bases. Forward and
reverse runs exercise all eight moving named sections; still air stays below
0.001 mm numerical displacement. Two forward candidates and one reverse
candidate were conservatively backed off by the point guard.

The first full audit deliberately failed because `Tail scutes`, a separate
named mesh weighted to the tail bones, had initially been classified static.
It was moved into the live-owned set and every capture, fit and audit was
rebuilt. The failed classification and correction are retained in
`classification-correction.json`; no guard was weakened and no local triangle
exception was required.

## Godot 4.8 lifecycle

The actual GLB passes 23,064 checks with zero failures. The test rejects a stale
model hash, duplicate begin/end calls, a one-second hitch, forced angular
violations and 24 deliberately collapsed fitted probes. It checks exact pose
restoration and verifies that unowned bones remain unchanged. Dry response sums
to 16.606 degrees across the registered joints; wet response is attenuated to
11.274 degrees. Frozen relative drift stays at 0.040 degrees and thaw permits a
4.601-degree reversed response. The forced sweep rejects 45 of 1,728 deliberately
extreme cases.

## Visual review

The pose-matched Blender montage shows the authored and live versions with
identical framing in quarter, rear-quarter, side and fan-close views. Manual
review found the scaled Knytling anatomy, tall striped fan, red ribbons, puffed
burgundy outfit, gold horse marks and coiled tail intact. The close view makes
the six drops readable; the side and rear views show the small additive tail
offset without changing the authored curl. No visual inversion, detached
ornament, fan break, ribbon jump or gross body clipping is visible. Blender
approximates the source albedo/metallic/roughness and is not a Godot GPU image.

## Evidence boundary

This is an isolated source-bound response trial. Discrete 60 Hz sampling does
not establish continuous collision or physical mass. The cordage/scale values
are normalized presentation coefficients, not measured materials. There is no
Blender cloth simulation, renderer acceptance, hardware-performance result,
crowd result, global 213-character approval, new LOD, portrait rebuild or
material-registry change. Global live-collision and crowd gates therefore stay
unchanged.

Evidence: [source proof](weather-S202-saddler-evidence/source-proof.json),
[correction](weather-S202-saddler-evidence/classification-correction.json),
[action](weather-S202-saddler-evidence/action-reach.json),
[forward audit](weather-S202-saddler-evidence/gust.json),
[reverse audit](weather-S202-saddler-evidence/reverse.json),
[still audit](weather-S202-saddler-evidence/still.json),
[unguarded control](weather-S202-saddler-evidence/unguarded.json),
[Godot lifecycle](weather-S202-saddler-evidence/godot-lifecycle.json), and
[visual montage](weather-S202-saddler-evidence/authored-live-montage.jpg).
