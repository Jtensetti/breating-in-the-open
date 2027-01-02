# V203 live response — partial evidence package

## Decision

**Partial; not production-live accepted.** The exact 8-degree calibration is clean and visually meaningful, and the 12/24-degree negative controls are genuine geometric failures rejected by the installed guard. The normal signed reverse-wind run still produced `Left cap streamer / Crest` contact. The package therefore records the supported work without claiming the plate requirement is complete.

## Exact source and ownership

- Rig: `V203.glb`, SHA-256 `0f2fc7af48306280296225c859f2d543ce2d8d0a7159258de98f8487facb7986`.
- Live-owned joints: `streamer.L`, `streamer.R` only.
- Animator-owned: both forward feelers, all fore/hind wing chains, black plait, head, cap and wing sockets.
- The left rest frame is mirrored, so its local response axis is negated to make both rear points follow one world-space crosswind.
- Fitted guard: 68 exact-topology skin-weighted probes plus a 9-degree additive envelope.

## Measured result

| Check | Result |
|---|---:|
| Exact 60 Hz poses | 809 |
| Clips | 5 clips + 360-frame crossfade sequence |
| Named sections / exact-BVH pairs | 37 / 71 |
| Clean 8° introduced contact poses | 0 |
| Left / right 8° peak displacement | 35.819 / 36.255 mm |
| 12° negative introduced contact poses | 8 |
| 24° negative introduced contact poses | 67 |
| Protected action transform delta | exactly 0.0 |
| Streamer over wing-socket clearance | 163.678 mm |
| Streamer over forewing clearance | 199.787 mm |

Both negative controls produce real `Left cap streamer / Crest` triangle overlap. Direct 12- and 24-degree installed-guard probes are rejected. The controls are not synthetic counter increments.

## Plate check

The exact plate was read as a wingfolk Stormkin scout with a low red cap, two rear cap points, two forward feelers, black plait, saffron suit and four translucent wings. The response is confined to the rear points. The action measurement proves the feelers, wings, plait and head remain byte-identical across every paired action sample, while both rear streamers move. Both complete streamer sections stay vertically above the wing roots and forewings in the sampled action.

## Remaining blocker

The normal reverse run exposed a pose-dependent crest graze not covered by the current sparse fitted probes. Tested conservative left limits of 6°, 4° and 0.2° still yielded 10, 8 and 1 reverse-wind contact poses respectively; 0.2° moved only 0.896 mm. A denser crest edge/triangle guard or a different physically authored left chain is required. Until that is implemented and gust/reverse/still all report zero introduced exact-BVH contacts, V203 must remain partial.

## Evidence scope

The montage uses exact paired CPU-skinned topology. It is not a GPU, alpha-sorting, continuous-collision, physical-cloth or hardware-performance claim. No source GLB, Blend, LOD, material, portrait, status or client file was changed.
