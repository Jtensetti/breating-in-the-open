# V120 isolated live-response trial — fail-closed result

## Decision

**No live ownership accepted. Count not advanced.** The exact `rigged/V120.glb` contains 47 skin joints, 35 geometry-influencing joints, and five clips. Every skin joint is keyed in every clip. The proposed `point0.L` is visibly weighted (299 vertex influences on `Left point 0`) but animator-owned in all five clips, so a procedural weather write would overwrite authored motion.

This package is bound to repository HEAD `4f632245ca5c8b34b76c283f2a8523125fcec7a1`, rigged GLB SHA-256 `f16d746e7d05b8d2ca303214a6fd0ed6b411eabe491ab8c2d2a2eac007384287`, and concept SHA-256 `c654f38b733be9c7f55677e601af58b874c1898acf2b34941b5157fd5aa2b7ee`.

## Ownership and Godot 4.8 guard

- 47/47 skin joints are keyed in `action_V120_crosswind`, `idle-loop`, `run-loop`, `turn`, and `walk-loop`.
- 35 joints influence geometry; zero geometry-influencing joints are unkeyed.
- The 12 zero-weight joints are also keyed and cannot provide visible response.
- Godot imported the exact GLB and evaluated signed crosswind, reverse crosswind, updraft, carrier velocity, dry, wet, frozen, and thaw states across all five clips.
- The lifecycle executed 1,500 direct environmental samples and 1,500 real crossfade samples. All 106,570 assertions passed; maximum animator-owned pose mutation was 0.0 m.
- The guard deliberately wrote to `point0.L`, detected the forbidden animator-owned mutation, restored the pose, and then ran the no-write lifecycle.

Required source repair: export a dedicated visibly weighted outer-point chain that is unkeyed in every gameplay clip, or separate additive tracks from animator-owned base motion. Re-export and rerun the plate action, exact BVH, Godot lifecycle, LOD, portrait, and material checks.

## Exact authored crosswind and collision audit

The exact exported `action_V120_crosswind` spans 1.7 seconds and was sampled at 60 Hz for 103 poses. The audit rebuilt evaluated triangle geometry and BVHs for all 41 named mesh sections (16,950 triangles) at every sample.

- Six moving point sections against all named sections: 225 unique pairs and 23,175 pair-pose BVH checks.
- 26 plate-critical point/hand/leg/shoe, closed-cape/limb, and collar/horn pairs: 2,678 exact triangle-pair pose checks and zero intersection frames.
- Attached point/cape, point/sleeve, and adjacent-point root contacts are preserved separately as 12 authored contact pairs; they are not reported as newly introduced collisions.
- Point centroid peak order is strictly sequential: right 0 at frame 18.5, right 1 at 21, right 2 at 25, left 0 at 25.5, left 1 at 29.5, and left 2 at 33. Peak lifts are 87.304–102.874 mm.
- The authored closed cape retains its nine-island topology and constant 0.528556 m world-X span, with zero exact triangle intersections against hands, legs, and shoes. This operationally verifies the plate's inner-flank closure at the sampled poses.

This is discrete 60 Hz sampling, not continuous collision detection. With no accepted live owner and no pose writes, newly introduced live contacts are zero by construction rather than a positive live-dynamics result.

## Concept and source comparison

The exact model retains the hornfolk woman, orange-banded ridged horns, high angular collar, diagonal grey facing and zip, square field pocket, orange lining, six pointed side layers, quilted upper back, and dark boots.

Compared with the concept, the export is substantially more cartoon-like and simplified: body and face are rounder; anatomy, eyes, hair, horns, and boots are less defined; cape folds, weathering, seams, zip and pocket hardware, lining transitions, layered tailoring, and material boundaries lose detail. The paired authored/fail-closed front views are byte-identical by design. They prove that the guard made no visual change; they do not prove live response.

## Limits

This package makes no claim of source repair, installed live secondary motion, continuous collision, cloth physics, GPU or hardware performance, 40/120 m acceptance, portrait/material rebuild acceptance, client integration, crowd behavior, or global model acceptance. It does not modify the source GLB, Blend, LODs, materials, portraits, shared status, or game client.
