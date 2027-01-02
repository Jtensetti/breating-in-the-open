# How a Veyr outfit responds to the world

**Scope.** These are requirements for rig authors and an isolated Godot preview. The code references describe design branch revision `251eb86414e4cb338654835fa4c2f139001f18db`. No client integration, simulation or individual character pass is implied. Each of the 213 [atlas entries](../veyr-wardrobe/catalog.json) has its own `motion_check`. Use that text when designing the fifth clip and evaluating the result. Follow the [export contract](FINISHING.md) for bone names, species chains, weights and clip naming.

## What the simulation knows

| Source on this branch | Available information | Consequence for the model |
| --- | --- | --- |
| [Body, support and locomotion](../../karna/src/kropp.rs) and [mount overrides](../../karna/src/strid.rs) | The simulation owns position, facing, collision dimensions and mode. Ground, air, glide, climb, swim, shield surf, roll and downed are distinct. A mount changes the body profile. | Keep the actor root separate from hip sway. Author in-place clips and put turn yaw on `hips`. Drive stride phase from distance relative to the supporting surface. Preserve contact points for feet, grips and saddle. Never enlarge gameplay reach or collision to fit a hat, horns or wings. |
| [Horizontal wind](../../karna/src/varld.rs) and [updraft](../../karna/src/kropp.rs) | `vind(p,t)` is a signed radial vector in XZ over a shared 60 s cycle. `Omgivning::uppvind` is separate and includes nearby fire. | Use one world sample for all free ends on a figure. Wind direction needs to agree with nearby scenery. Head rotation only changes the local frame. |
| [Local and remote snapshots](../../karna/src/proto.rs) | `JagLage.kropp` and `.st` include velocity and status timers. Remote `Rorelse` has pose, state bits, attack phase and no full timer set or velocity. `Hande::Traff` carries a reaction. | Use the latest state for a sustained effect. Use confirmed events for transients. For remote motion estimate velocity from consecutive positions and times. Reset on respawn, teleport or world-origin change. |
| [Material rules](../../karna/src/kemi.rs), [actor definitions](../../karna/src/data.rs) and [effect resolution](../../server/src/sim.rs) | `paverka` and `slag` operate on a material and state. A player inherits `KOTT`, a guard uses `RUSTAD`. Chain selection considers wet or conductive actors within 9 m. | A metal buckle is a rendering and sound surface. It cannot turn a player into a lightning target, add armour or propagate a hit. Individual garment conductivity, fuel and saturation would require corresponding game data. |

The five required clips demonstrate a subset of locomotion. A mounted, swimming or climbing pose in one plate action does not supply a complete traversal system. [G-03](../../docs/GAME_DESIGN.md), [C-07 and C-08](../../docs/COMBAT.md) and [M-02](../../docs/MOUNTS.md) describe design goals beyond the existing simulation.

## Build the interfaces into the figure

- **Body and tools.** Work in metres with ground origin, Y up and +Z forward after export. See [source axes](BUILD.md). Keep continuous weighted loops across shoulders, elbows, hips and knees. Verify that fingers, claws or webbing can actually close around a prop. Provide local transforms for applicable grips, planted soles or talons and seat. A Birdfolk wing follows the arm chain without an extra human hand. The [kit](../veyr-kit/people/README.md) calls its hand slots `GripL` and `GripR`. Use those names or document a mapping. Attach each rigid item once. A second hand can follow a target on the item.
- **Soft surfaces.** Pin the scalp, roots, waist, knots, shoulder seams and cuffs to the appropriate body bones. Give a long braid, split skirt, loose sleeve or tail its own weighted chain where the plate calls for independent movement. Keep weight gradients smooth at the anchor. Use a tip mask for short fur or feather flutter. Preserve UVs, weave direction and attachment IDs when merging materials. Keep translucent wing membranes independently sortable.
- **Hard surfaces.** Weight each rigid shell, clasp, bell or spring end to its own carrier. Place pivots at hinges and suspension points. Let overlapping plates slide without scaling metal. Mark which pairs can strike, which remain in continuous contact and which must stay clear. Separate the audible striker from the resonator.
- **Collision.** Fit local capsules or spheres to head, shoulders, torso, thighs and the base of each relevant tail or wing. Add a pack, saddle, rail or tool proxy where the action needs it. Restrict collision tests to relevant pairs. Allow deliberate seams and mount contacts explicitly. Use final deformed triangles to inspect suspect intervals, since proxies can miss a thin layer.
- **Per-plate evidence.** In the [finishing reports](production/HANDOFF.md), record the actual exported bone or socket names, constrained and free parts, surface masks, allowed contacts, forbidden pairs and chosen view for any disputed feature. For each moving part, state whether clip tracks, a preview solver or a shader supply its motion. A missing runtime path means the effect is baked or still pending.

## Drive secondary motion once

A GLB can carry skinning and baked transforms. A Blender cloth modifier does not run in Godot. For a baked delivery, key settling and collisions in each relevant clip and record the wind used. A fixed wind pose cannot reverse with the world. For a reactive preview, evaluate the body pose first, then drive designated unkeyed chains with a Godot spring simulator and collision proxies. Give each chain one owner per clip, baked or live.

As a preview calibration, use the horizontal scale already used by the glider in `steg_inre`. If `w = vind(p,t)`, form `air_world = (2*w.x, uppvind, 2*w.y)` in m/s. This scale is a test choice for cloth. Subtract the attachment's world velocity, including its carrier, then rotate the result into the attachment frame. Use a fixed update step, bounded bend angles and damping. Apply collision constraints before displaying the pose. Reset stored velocity when seeking, switching distance meshes or correcting discontinuous positions.

A scarf can lag a turn, hair can skim a pack, and a heavy pendant can settle later than the fabric. Under water, attenuate air flutter on submerged parts. Treat water current as an explicit preview input if supplied. Keep wing strokes, tail grips and planted fingers under authored control. Wind can affect free tips without displacing a load-bearing grip.

## Show the current chemical state

Read the named flags in [kemi.rs](../../karna/src/kemi.rs) from the low six bits of remote `flaggor`. Higher bits also encode movement and attacks. Use the local timers when available. Change per-instance parameters so one soaked coat cannot darken everyone sharing a material.

| State or confirmed reaction | Proposed presentation and negative check |
| --- | --- |
| `BLOT` | Darken absorbent areas, clump fur and increase damping on loose edges. Preserve wetness through a change in locomotion. A wet-looking surface alone never grants a status. |
| `BRAND`, `Anga`, `Slackt`, `Flakt` | Use stable surface anchors for fire and steam. Water on a burning actor extinguishes it and leaves it wet. Fire on a wet actor produces steam and consumes wetness. Air can fan an existing fire. Avoid starting fire from a cosmetic spark. |
| `KYLA`, `FRUSEN`, `Tinade`, `Kross` | Distinguish chill from a locked pose. Reduce flutter on frozen parts and restore from the current pose on release. Fire thaw leaves moisture. On a confirmed break, shed the frost layer only. Do not infer breakage from a swing or impose a fixed freeze duration. |
| `STEL`, `Stot`, `Kedja` | Show a confirmed shock or chain separately from sustained stun. Lift fur tips or feathers briefly and retain a low-flash silhouette cue. A warning before discharge requires a real warning source. |
| `SKOR` | This is brittleness of cooled glowing material. Keep it separate from ordinary frozen cloth and skin. |

## Make metal sound like contact

Use [SD-01, SD-02 and SD-06](../../docs/SOUND_DIRECTION.md) as the listening tests. For an isolated preview, track contact per pair of surfaces. On separation followed by impact, sample the closing speed along the contact normal and emit one local event with the plate, pair, surface types, time, point and speed. Scale the response by the participating mass and damping. Re-arm after separation. A resting clasp stays quiet. Sustained sliding can drive a scrape. Continuous pressure damps a bell. Never trigger a metallic impact merely because a walk clip reached a timestamp.

Keep soles against terrain, cloth rustle and hardware impacts distinct. Compare a padded strike with exposed metal. [I-02](../../docs/ITEMS.md) proposes Hushling Fur as a rattle damper that loses its effect when soaked. That variant needs an explicit item and saturation input. Muting all sound must leave simulation outcomes intact. A model event cannot alert a guard, move a body or award a hit.

## Reproducible inspection cases

The following inspection cases are pending. Compare named pairs at rest and every second frame using Blender’s BVH overlap test. Measure the depth of any new crossing separately. The finishing targets are at most 5 mm for adults and 3 mm for children and Knytlings. Sample more densely around contact and transitions. Save the frame, camera, depth or clearance and front, side and rear renders of the worst case. Inspect the final export in Godot as well as the authoring scene.

| Plate and test | Expected result |
| --- | --- |
| [111](../veyr-wardrobe/plates/111.md), uphill stride | The shoulder harness holds the pack. The plait slides over its flap without passing through it. Inspect the high knee and the trailing sole in profile. |
| [311](../veyr-wardrobe/plates/311.md), forward reach and [941](../veyr-wardrobe/plates/941.md), high step | All four membranes clear the coils. Hair can slide over shoulder cloth while the antler foliage stays attached to the head. |
| [V214](../veyr-wardrobe/plates/V214.md), stationary at positive X and zero Z | At world seconds 10, 28, 40 and 58 the horizontal inputs are outward, calm, inward and calm. Check both pennants, gap between brims, a 90° turn and a separate vertical updraft. For a bake, compare controlled test takes. |
| [841](../veyr-wardrobe/plates/841.md), cross-body reach | Bell and clapper move independently. Compare a free strike, a blocked clapper and sustained contact. Count duplicate and missed events. The [static sweep](production/bearfolk.md) moved both parts together. |
| [V405](../veyr-wardrobe/plates/V405.md), turn and stride | Each bank of flounces lifts independently and keeps the heel corridor open. Inspect low rear and side views at peak lift and on recovery. |
| Every plate | Play idle, walk, run, turn and its exact action. Check ground contact, seams, grip, transitions, silhouette and relevant reaction states. Repeat with sound muted and with secondary motion disabled to isolate defects. |

For a later crowd trial, [A-07](../../docs/ART_DIRECTION.md) sets starting budgets of 18,000, 5,000 and 900 triangles **including equipment** at 10, 40 and 120 m. Reduce small chains and distant foley first. Preserve readable wind, contact and danger signals. Record actual material surfaces, memory, CPU, GPU and 95th-percentile frame time with hardware and graphics settings. Report an isolated preview separately from a test in the game.

## Reproduce the response tests

The [Godot preview](response/README.md) exercises relative wind, separate updraft, clip ownership, contact events and isolated material state on a synthetic skeleton. It can be used without opening the game project.

[The export test](response/test_exports.gd) also exercises one secondary chain per imported character. [Measurements](production/wind.json) separate baked animation ownership from a free-joint response to wind, water and freezing. To use live wind, leave the chosen links free in the active clips or provide a separately tested additive layer. The exported bakes remain playable on their own. Gameplay still needs to supply velocity, wind, contact and material state, then route the resulting events to rendering and sound.
