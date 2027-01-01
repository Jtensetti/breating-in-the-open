# V117 isolated live-response trial — fail-closed result

## Decision

**No live ownership accepted. Count not advanced.** The exact `rigged/V117.glb` contains 56 skin joints, 44 geometry-influencing joints, and five animation clips. Every skin joint is keyed in every clip. The visibly weighted leaf, antler, hair, and lock joints are therefore animator-owned; taking any of them for procedural weather response would overwrite authored motion.

This package is bound to repository HEAD `620658874be15ef68cf60dece19c9588baa07e0f`, rigged GLB SHA-256 `dcd7ab47647b955d1d64ca6f0e1a5ab2e530e46abd08d3c53cfabf06581f3e81`, and concept SHA-256 `24665dd38548499d8e22ccf3520faa2ce82db8f113f32704713f78072ae8f513`.

## Ownership audit

- 56/56 skin joints are keyed in `action_V117_scan`, `idle-loop`, `run-loop`, `turn`, and `walk-loop`.
- 44 joints influence geometry; zero geometry-influencing joints are unkeyed.
- The 12 zero-weight joints are also keyed and cannot provide visible secondary response.
- Antlers and the silver right bracer remain animator-owned, as required.
- Required source repair: author and visibly weight a dedicated unkeyed hair, leaf, or ornament chain, then re-export and rerun action, BVH, Godot, distance, portrait, and material checks.

## Exact authored scan audit

`action_V117_scan` was sampled at 60 Hz for 129 poses over 2.1333335 s. The audit rebuilt exact deformed geometry and BVHs for all 41 named mesh sections at each pose.

- 495 unique moving-vs-all named-section pairs, 63,855 pair-pose BVH checks.
- 11 critical bracer, hand, antler, fork, and leaf sections against the documented temporary bark fixture: 1,419 section-pose checks and zero intersection frames.
- Right bracer signed bark gap: 233.859–701.645 mm.
- Temporary sensor gap: 28.666–574.242 mm.
- Exact top-15%-by-world-Z antler/fork tip vertices to named head/hair triangles: 18.567–39.234 mm.
- All 47 authored contact pairs are retained separately in `V117_scan.json`; these include intended attached-part/root contacts and are not presented as newly introduced collisions.
- Sensitivity control: moving the same bark proxy 0.35 m toward the actor, without installing it, produced 113 detected intersection frames (47 bracer, 66 right hand). The unchanged documented fixture produced zero.

This is discrete 60 Hz sampling, not continuous collision detection. With no accepted live owner and no pose writes, newly introduced live contacts are zero by construction rather than a positive live-dynamics result.

## Godot 4.8 negative control

Godot imported the exact GLB and exercised all five clips plus repeated five-clip crossfades under signed world wind, updraft, carrier velocity, dry, wet, frozen, and thaw states. Across 2,640 environmental samples (1,440 during crossfades), 237,674 assertions passed. All 44 geometry joints remained finite and bit-tolerance unchanged; maximum animator-owned pose mutation was 0.0 m.

The engine test deliberately evaluates weather while suppressing all pose writes. Any mutation of an animator-owned joint fails the run. The separate isolated rig smoke test reports one skeleton, 41 bound meshes, all five moving clips, and zero failures.

## Concept and source comparison

The exact model retains the dark gathered locks, paired slender antlers and orange leaves, white branching face marks, grey fitted waistcoat, crossed belts, cobalt trousers, silver right bracer, boots, and pale angular back panels.

Compared with the concept, the export is substantially more cartoon-like and simplified: head, eye, hand, and body proportions are rounder; anatomy is less defined; dreadlocks, antler branching, leaf layering, face/mycelium marks, waistcoat cut, belt hardware, bracer relief, trouser folds and seams, and boot construction all lose detail. The paired rest/action views use identical cameras, but the action views are authored animation—not a live-response pose.

## Limits

This package makes no claim of source repair, installed live secondary motion, continuous collision, cloth physics, GPU or hardware performance, 40/120 m acceptance, portrait/material rebuild acceptance, client integration, crowd behavior, or global model acceptance. It does not modify the source GLB, Blend, LODs, materials, portraits, shared status, or game client.
