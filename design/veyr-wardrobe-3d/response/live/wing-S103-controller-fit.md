# S103 Flight Controller · four-membrane live-response trial

This isolated trial adds bounded, collision-aware environmental response to the
four existing S103 membrane chains. It does not change the verified GLB,
authored clips, model source, materials, portrait, distance cuts, production
status or client. The exact source is pinned in
`wing-S103-controller-evidence/source-proof.json`.

## Plate and ownership decision

The reference presents three overlapping tip outlines on each side, while the
exported rig contains exactly two articulated membrane pairs:

- `fore_root -> fore_mid -> fore_tip`, left and right, drives the two long
  membranes; and
- `hind_root -> hind_mid -> hind_tip`, left and right, drives the two lesser
  membranes.

The trial preserves those four independent three-joint chains. It does not add
visual tips, merge the pairs or take ownership of `chest`, Wing sockets, Flight
webbing, Cold light, shoulders, body, limbs, feelers or the Power coil. The
existing membrane material response supplies a provisional six-degree chain
budget and 2.2 Hz spring response. These are bounded art parameters, not
measured aerodynamic constants.

## Action measurement

Godot imported `action_S103_check_harness` as a 129-frame clip. Across its
authored samples, the fore tips travel 487.938 mm left and 497.188 mm right;
the hind tips travel 248.699 mm left and 258.460 mm right. Fore-to-hind tip
separation changes by 88.838 mm on each side, providing direct evidence that
the two pairs are separately articulated rather than duplicated outlines.

All four named membranes receive live motion in all 129 action frames. Peak
authored-to-live vertex displacement is 49.138 mm for the left long membrane,
48.868 mm for the right long, 32.976 mm for the left lesser and 32.642 mm for
the right lesser.

Minimum sampled live nearest-vertex gaps during the action are:

| Moving membrane | Flight webbing | Cold light | Wing sockets |
| --- | ---: | ---: | ---: |
| Left long | 44.834 mm | 42.346 mm | 6.252 mm |
| Right long | 45.945 mm | 42.606 mm | 6.252 mm |
| Left lesser | 75.202 mm | 64.167 mm | 6.699 mm |
| Right lesser | 74.685 mm | 64.618 mm | 6.656 mm |

These are geometric proxies. The full triangle audit below supplies sampled
intersection evidence.

## Guards and rejected trace

Eighteen skin-weighted point guards were fitted from the actual imported
topology across all authored poses. They cover each same-side long/lesser pair
and each membrane against Wing sockets. No point guard was removed or relaxed.

The first reverse-flow BVH audit still exposed 33 newly intersecting poses in
`Right long wing / Right lesser wing`, despite 46 point-guard backoffs. The
rejected report is retained. Its exact triangle provenance comprised four long
membrane seed triangles and ten lesser-membrane seed triangles. One-ring
expansion produced a local nine-by-fifteen triangle runtime guard. It compares
the authored baseline with the additive candidate and rejects only a newly
intersecting candidate.

After that patch, reverse flow rejected 132 local candidates and recorded 84
total backoffs; gust rejected 11 local candidates and recorded 24 backoffs.
The complete final BVH audits contain zero new contacts. The local patch adds
coverage; it does not waive an intersection or reduce the original point set.

## Full sampled audit

Each accepted scenario contains all five authored clips plus a 360-frame
crossfade sequence: 809 paired authored/live poses at 60 Hz. Four moving named
membranes were compared with one another and all 28 other named mesh sections:
118 named pairs and 95,462 pair-poses per scenario.

| Scenario | Introduced contacts | Unsafe authored bases | Backoffs | Exact-patch rejections |
| --- | ---: | ---: | ---: | ---: |
| Gust | 0 | 0 | 24 | 11 |
| Reverse | 0 | 0 | 84 | 132 |
| Still | 0 | 0 | 0 | 0 |

Peak accepted gust displacement is 49.138 mm for Left long wing, 49.117 mm
for Right long wing, 33.438 mm for Left lesser wing and 33.432 mm for Right
lesser wing. Still-air numerical residual remains below 0.0004 mm.

## Godot lifecycle and visual review

Godot 4.8 completed 23,533 assertions with zero failures. It checked the exact
source hash, four original chains, authored-pose restoration, unchanged
unowned joints, duplicate begin/end handling, wet attenuation, frozen hold,
thaw, hitch rejection and 216 exaggerated joint configurations. Six forced
configurations were correctly rejected by the fitted guard. Dry aggregate
local response settled to 19.071 degrees, wet response to 18.591 degrees,
frozen drift was 0.0 degrees and thaw changed the held response by 3.140
degrees.

The pose-matched montage compares authored and guarded geometry at action frame
40 from front, rear, side and close rear harness views. It was inspected for
root discontinuity, pair inversion, socket clipping and harness contact. No
obvious defect was visible. The render is a Blender approximation of captured
CPU-skinned geometry, not a Godot GPU or weather-shader capture.

## Evidence boundary

- Collision audits are discrete 60 Hz Blender BVH comparisons, not continuous
  swept collision.
- Tip paths and nearest-vertex gaps do not establish lift, drag, load or
  volumetric clearance.
- This result covers the close S103 rig only. It is not approval of any other
  model, the global live-response gate, crowd behavior or client integration.
- No renderer, GPU or hardware-performance claim is made.
