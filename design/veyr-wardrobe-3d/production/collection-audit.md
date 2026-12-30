# Collection audit · 30 December 2026

[Measured audit results](collection-audit.json) · [Current registry](status.json) · [Production-quality continuation](QUALITY-GATE.md) · [Per-ID quality inventory](quality-status.json)

## Verified collection

| Check | Result |
| --- | ---: |
| Individual atlas IDs and checked high-detail Blender studies | 213/213 |
| Separate animated and skinned close GLBs | 213/213 |
| Five clips, including plate-specific action, reviewed report sets | 213/213 |
| Python rig validation | 213 passed, 0 failed |
| Godot 4.8 isolated animated import | 213 passed, 0 failed |
| One released secondary chain calibration per ID | 213 passed, 0 failed |
| Close geometry ≤18,000 triangles, after further optimisation | 213/213 |
| Separate 40 m / 120 m distance asset pair accepted | 1/213 |
| Additive response during five active clips (calibration only) | 213/213, 12,780 sampled poses |
| Full live collision-aware garment response | Not yet accepted |
| Rendered crowd performance | Not yet accepted |

The roster contains all eight peoples and four factions, 109 women, 72 men and 32 children, including the 12 women of the forest guardian lineage. The full audit re-opened each Blender study, checked the exported neutral models, compared base digests, ran the specified fit checks and rechecked the rigged files. All 852 registered base artifact hashes matched the published tree. The [tested collection](https://github.com/Jtensetti/breating-in-the-open/commit/e37bc10c672dd749398e8ec8bbfd185e674a437f) includes the lower-cost V112, V212 and V321 meshes, updated footwear and repaired UVs. Both the Python validator and Godot replay passed again on these exact files.

The [delivery check](check_delivery.py) found 213 distinct close GLBs with 1,065 clips, 12,150 to 17,988 triangles and one to four materials each. It compared each export with the rig report, pose sheet checksums, six stage reports and measured ground and wind records. It checked the core joint set, normals, skin attributes and UV bounds and rejected collapsed UV triangles. [Ground samples](README.md#ground-contact-across-the-entire-mesh) use a 0.25 mm tolerance on flat surfaces. V121 had the lowest reading at −0.232 mm. V107, V109 and V309 require their own supports during the action clip.

## Motion under external forces

The [live layer](../response/live/README.md) was re-run against the exact revised 213 close GLBs. The [full additive calibration](../response/live/calibration-roster.json) passed 12,780 samples, with movement in 12,649. This measures joint offsets during playback. Mesh clearance needs its own test. At a 3° limit the braid on 111 crossed the pack flap in 18 of 1,135 steady wind poses. The [fitted guard](../response/live/pass-runner-fit.md) brought that to zero in the same poses. Variable gusts and transitions still need review.

On 841 the bell produced no strikes over 893 baked samples. The [bench test](../response/test_bell.gd) recorded no events from a blocked clapper and two metal contact events from a free swing. The test did not play audio.

The [V121 pilot](../lod/V121.md) includes individually fitted distance meshes and a standalone Godot switching preview. The [earlier test](https://github.com/Jtensetti/breating-in-the-open/commit/e307f41ca27455228f62284d2d24f30b272197fc) preserved animation time at all 16 switches. Maximum bone origin discrepancy was 5.409 mm and maximum rotation discrepancy was 0.493 degrees. The 120 m silhouette is simplified deliberately.

## Decision

All 213 base studies and close motion sets passed the design checks. Live garment collisions across the roster, remaining distance cuts and rendered crowd performance are separate [production tasks](QUALITY-GATE.md). The game client was unchanged.
