# S402 rear-procession live response

This isolated package adds a bounded live-response layer for the existing verified S402 rig. It does not modify the model, rig, animations, materials, LODs, portraits, or game client.

## Ownership

Live-owned joints are the three-joint plume, the front and rear silk carriers, and the ten-joint articulated tail. The company ship, hat, brocade coat landmarks, shoes, and authored body motion remain animator-owned. Pearl borders follow their existing silk skin weights; this package does not invent independent bead joints.

The tested source is the exact close rig `e853de1866fdb4d0932986ff817d85f701f000b3d8bffd573baaf794827a7630`. A stale hash is rejected before installation.

## Measured result

- 809 paired authored/live poses at 60 Hz: all five clips plus a 360-frame crossfade sequence.
- 275 named-surface pairs, or 222,475 pair-poses per scenario, checked with Blender triangle BVHs.
- Accepted gust, reverse-flow, and still scenarios introduced zero new intersections and recorded zero unsafe baselines.
- Peak sampled authored-to-live displacement: plume 0.521 mm; front sash 1.000 mm; rear sash 0.978 mm; tail 0.135 mm.
- In `action_S402_procession`, the minimum sampled plume-to-ship vertex gap was 256.851 mm and the minimum tail-to-pearl gap was 204.988 mm; neither pair intersected in any sampled frame.
- Godot 4.8 lifecycle: 19,229 checks, zero failures, 60/1,620 angular negative controls rejected, and 10/10 collapsed fitted-probe controls rejected. Wet response attenuated the dry response; frozen response held and thaw restored movement.

## Correction retained

The first controller used the scale-surface material profile for the articulated tail. That produced only 0.002 mm sampled tail response and failed the active-response threshold. The rejected gust and reverse traces are retained. The corrected controller models the living tissue beneath the scales with the membrane response profile; collision guards and named-surface coverage were not weakened.

## Evidence boundary

These are discrete CPU-skinned geometry and Godot lifecycle tests. They do not prove continuous collision, fabric force, camera-space pixel occlusion, crowd behaviour, GPU rendering, hardware performance, or global live-collision approval. S402 remains outside the global live gate until the project-wide requirements are met.
