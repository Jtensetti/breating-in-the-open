# V206 — The Standard Bearer: bounded crest, riding-panel and ruby response

## Decision

`ACCEPT_BOUNDED_CREST_PANEL_DROP_RESPONSE` for close rig SHA-256 `82ebecce7bd648a6bd1d1ac17a3dc852f9864e97053b6cf67ab14a2312626e88`.

The exact Stormkin plate asks for a wind-responsive high crest and separated riding panels below rigid shoulders. The rig mapping resolves an ambiguity in the earlier generic calibration: `fan4.L` fully skins `Left fan 4`, a wrist primary, and is not the crest. The actual high crest is bone `crest`; it weights 1,011 upper-crown vertices and all 265 crescent vertices. This package therefore moves the upper crown and crescent together as one internally rigid unit, both `panel → hem` chains, and both ruby drops. Wings, tail fans, rigid shoulders, signal-yellow chest carrier and the authored rider turn remain animator-owned.

## Exact tests

All retained scenarios cover 809 paired authored/live poses at 60 Hz: all five clips plus the six-clip crossfade sequence. Every pose checks 308 exact named-section pairs, or 249,172 pair/pose comparisons per scenario.

| Scenario | Peak exact movement | Guard backoffs | Introduced exact-BVH contacts |
| --- | ---: | ---: | ---: |
| signed gust | 36.224 mm | 183 | 0 |
| reversed wind/carrier | 36.515 mm | 202 | 0 |
| still | 0.0004 mm | 0 | 0 |
| unguarded full response | 36.224 mm | 0 | 1 |

The unguarded full response produces one real `Left ruby drop / Nape feathers` contact. The 215 topology-derived fitted probes prevent that contact in both signed normal scenarios. Clean unguarded controls were also retained at 0.32 and 0.64 response scale, with 11.590 mm and 23.182 mm peak movement.

The deliberately invalid geometric control rotates all seven owned crest/panel/hem/drop joints +90° about local X. It produces 10,631 introduced exact-BVH pair/poses, including crown/bill, riding-panel/jacket, leg, wing, shoulder and tail contacts. The same runtime guard rejects the corresponding joint rotations. This is a real skinned-mesh collision control.

Godot lifecycle testing executes stale-hash rejection, strict begin/end discipline, signed wind and carrier motion, wet response, frozen hold, thaw, hitch rejection, reset and strict ownership. It records 30,217 checks, zero failures, 252 forced controls, 251 guard rejections, 0.056° maximum frozen drift and 0.079° thaw change.

## Authored ownership and visual review

At all 129 `action_V206_rider_turn` samples, the head carrier, rigid shoulders, both five-feather wing fans, split anchors and all three tail fans have exactly zero authored/live 3×4 transform-component delta. The source action remains 2.133 seconds with frame 64 as the reviewed rear endpoint. The same-pose montage shows the crown/crescent moving as one unit and the riding panels separating below the shoulders.

The source preserves the concept's tiered turquoise crown, long bill, ruby drops, signal-yellow chest, stiff shoulders, copper-blue wings, teal split panels, layered tail and talons. Crown lattice, face plumage, embroidery, individual feather edges and cloth folds are simplified and more faceted than the painting. No source geometry was altered in this response-only checkpoint.

## Limits

The evidence proves discrete 60 Hz Blender 4.3.2 exact-topology BVH behavior plus a fitted Godot 4.8 runtime guard. It does not claim continuous collision, Godot GPU equivalence, hardware performance, client integration, crowd behavior, physical cloth, weather shaders or distant-LOD behavior. This package changes no model, rig, animation, material, LOD, portrait, status, registry or client file.
