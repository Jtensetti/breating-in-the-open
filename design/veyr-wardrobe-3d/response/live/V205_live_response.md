# V205 — The Lasso Thrower: bounded striped-plume response

## Decision

`ACCEPT_BOUNDED_STRIPED_PLUME_RESPONSE` for the exact close rig SHA-256 `432e63951b8042f702e05b141c74373dae1c0eb6512f9b3b7944c4b21a2aa424`.

This package adds post-animation response only to the real striped feather fan through `shaft → barbs`. The horn pair, copper hair, feather ferrule, casting arm and lariat remain animator-owned. `action_V205_cast` and its full overhead rope turn are unchanged.

## Plate and implementation

The exact Stormkin plate shows a working Hornfolk woman with heavy curled horns, red hair, a striped plume fixed behind the left horn, cream floral shirt, fitted riding trousers and red boots. The response therefore follows the existing two-joint plume chain rather than substituting the hair or rope controls. The chain has a supported 25° total bound, 0.84 Hz response and a dry striped-feather profile. Twenty-two topology-derived fitted probes cover both horns, hair, ferrule, tapered ear, collar, left sleeve and roses, right casting hand and lariat.

## Exact tests

All retained scenarios cover 809 paired authored/live poses at 60 Hz: all five clips plus the six-clip crossfade sequence. Every pose checks the moving fan against 37 other exact named mesh sections, giving 29,933 pair-pose checks per scenario. No retained scenario begins from an unsafe authored baseline.

| Scenario | Peak exact fan movement | Guard backoffs | Introduced exact-BVH contacts |
|---|---:|---:|---:|
| signed gust | 33.220 mm | 65 | 0 |
| reversed wind/carrier | 24.007 mm | 89 | 0 |
| still | 0.00036 mm | 0 | 0 |
| unguarded supported 25° control | 57.596 mm | 0 | 0 |

The supported ladder remained clean at 8° (18.468 mm), 16° (36.912 mm) and 25° (57.596 mm). The retained fit is 25°, with an additional 11° per-owned-joint runtime bound and the fitted clearance probes.

The deliberately invalid geometric control rotates both real owned plume joints +90° about local X. It produces 2,497 introduced exact-BVH pair-poses: all 809 poses against the nose/cheek section, 806 against combed hair, all 809 against the left temple wave and 73 against the right temple wave. The same fitted runtime guard rejects that joint rotation. This is a real skinned-mesh collision control, not a synthetic distance assertion.

Lifecycle testing executes stale-hash rejection, strict begin/end discipline, signed wind and carrier motion, wet response, frozen hold, thaw, hitch rejection, reset, two-bone ownership and 72 forced joint controls. It records 27,164 checks, zero failures, 28 forced guard rejections, 0° frozen drift and 0.513° thaw change.

## Authored cast ownership

At all 129 cast samples, the lariat loop, right casting arm and hand, head/horn/hair carrier and body controls have exactly zero authored/live 3×4 transform-component delta. The source action records a 360° loop turn, 0.083752–0.728276 m rope-to-horn clearance, 0.215537–0.960696 m rope-to-feather clearance, and 0.014–1.831 mm grip error. The live layer does not rewrite those elements.

## Honest limits and observed deviations

The close model preserves the concept's broad Hornfolk silhouette, striped plume, floral shirt, fitted trousers and boots. Its face, curls, embroidery, trouser seams and feather count are more compact and faceted than the painting. This response package does not change model geometry, materials, rigging, authored animation, LODs, portraits, registries, status files or the game client.

The evidence proves discrete 60 Hz Blender 4.3.2 exact-topology BVH behavior plus the fitted Godot 4.8 runtime guard. It does not claim continuous collision, Godot GPU equivalence, hardware performance, client integration, crowd behavior or distant-LOD behavior.
