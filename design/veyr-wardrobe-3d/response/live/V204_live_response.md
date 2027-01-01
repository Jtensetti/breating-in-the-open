# V204 — Under a Black Sun · measured partial velvet response

This isolated package is bound to rigged `V204.glb` SHA-256 `1037b8738b601c1aebe640803ca57303a0f11a2d49bb7a8c1558aac2c93439ba`, concept SHA-256 `29e94b62b9dbee043d7be1335b6ad68df78da46540b5f0ccac9c2d4d5f764aff`, and source HEAD `6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa` (accepted as an ancestor). It changes only V204-prefixed response evidence. Model, rig, materials, LODs, portraits, shared helpers, production status and client remain unchanged.

Four existing split-coat chains (`panel/hem` and `rear/edge`, left and right) receive bounded additive response after the animator. The porcelain mask, black-sun brim, bow, pearl drops, sleeves, body and `action_V204_stride` remain animator-owned. Lifecycle testing passes 26,305 checks covering dry/wet/frozen/thaw, reset, hitch rejection, stale hashes, begin/end discipline and strict ownership.

Each signed gust, reverse and still trace contains 809 paired authored/live poses at 60 Hz: all five clips plus a 360-frame crossfade. Exact-mesh BVH covers seven moving named sections against all 44 sections: 280 pairs and 226,520 pair-poses per scenario. No normal trace introduces boot, leg or buckle contact. However, the normal traces introduce 63 / 634 / 7 pair-poses at the deliberately overlapping front opening; gust also has one border/sun attachment contact. Therefore this package is **partial**, not accepted live response.

The geometric negative control rotates all eight real owned joints +90° around local X. It produces 17,660 introduced pair-poses, including left and right velvet against their legs on all 809 poses. The same runtime guard rejects the corresponding joint rotations. The next fix is an exact runtime triangle guard or revised front-opening weights.

Evidence includes exact concept comparison and same-pose authored/live proxy views. It does not claim continuous cloth, Godot GPU rendering, wet/frozen shading, LOD/crowd approval, hardware performance or client integration.
