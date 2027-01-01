# V201 — The Race in Oruun bounded two-ribbon response

This isolated package is bound to rigged `V201.glb` SHA-256 `30b1661620963890721179f429e2124362ebaa8abe201de0cea55db8f53dd74c` and source HEAD `45d9d1cbc2be0ac5f582470efc6a73c7a92ac849`. It changes only V201-prefixed files below `response/live`; model, rig, materials, LODs, portraits, production status, shared helpers and client remain unchanged.

The animator runs first. Two independent chains (`ribbon.L`→`fringe.L`, `ribbon.R`→`fringe.R`) then add bounded response to the two red streaming-ribbon mesh sections. The hat, hair, ears, jacket, scalloped yoke, pockets and the other 35 named sections remain animator-owned. Inspection found mirrored rest frames, so the right response axis is mirrored into common world wind. Exact-BVH fitting also rejects the right chain's positive local-X fold toward the ochre brim.

Each gust, reverse and still trace contains 809 paired authored/live poses at 60 Hz: all five clips plus a 360-frame crossfade sequence. Signed three-axis wind includes up/down flow, carrier velocity, dry, wet, frozen and thaw states. The retained conservative budget is 2° per chain. Gust peaks at 12.1768 mm, reverse at 12.2206 mm and still at 0.000358 mm. All normal traces introduce zero exact-BVH contacts across 57,439 named pair/pose checks each. All 35 protected meshes remain exact, preserving the starting crouch and jacket/yoke relationship.

The deliberately unguarded 25° control moves ribbon vertices by 151.5388 mm and introduces 178 right-ribbon/ochre-brim pair-poses. The same 25° profile through the installed runtime guard is rejected 189 times. Lifecycle testing passes 22,649 checks with four owned bones, 144 forced rotations, strict unowned preservation, stale-hash rejection, begin/end discipline, hitch reset, wet/frozen/thaw and action playback.

Evidence includes exact concept comparison and same-pose authored/live proxy views. The subtle result is intentional: this is discrete sampled skeletal secondary response, not continuous cloth, fabric torsion, GPU/alpha-sort proof, target-hardware performance, LOD/crowd approval or client integration.
