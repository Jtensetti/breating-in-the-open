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

The roster contains all eight peoples and four factions, 109 women, 72 men and 32 children, including the 12 women of the forest guardian lineage. The full audit re-opened each Blender study, checked the exported neutral models, compared base digests, ran the specified fit checks and rechecked the rigged files. All 852 registered base artifact hashes matched the published tree. The first collection close-motion audit was at [5df23269](https://github.com/Jtensetti/breating-in-the-open/commit/5df23269a3610f167cf54f5eacd453ef1a493557). After it, V112, V212 and V321 were reduced below the close budget and their own surface, movement and engine tests were repeated. The full 213-file Python and Godot checks were repeated against those revised close files.

The concurrently developed [live layer](../response/live/README.md) was re-run against the exact revised 213 close GLBs. The [full additive calibration](../response/live/calibration-roster.json) passed 12,780 samples, with movement in 12,649. This tests live offset ownership and application, not the actual mesh collision guard. The separate 111 negative test still found 18 crossings in 1,135 wind poses even at a 3-degree budget.

The [V121 pilot](../lod/V121.md) includes actual individually fitted distance meshes and a standalone Godot switching preview. It preserves animation time at all 16 tested switches; maximum bone origin discrepancy was 5.409 mm and maximum rotation discrepancy 0.493 degrees. The 120 m silhouette is simplified deliberately. No crowd frame-time or live collision result is inferred from this.

## Decision

The 213 base studies and first complete motion pass are verified. The remaining production-quality gates are separate and unresolved; follow the measured queue rather than creating duplicate base studies or treating a baked secondary motion as full live cloth simulation. The game client was not changed. Continue in the design branch.

