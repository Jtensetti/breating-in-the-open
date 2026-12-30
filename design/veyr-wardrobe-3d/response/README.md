# Wardrobe response preview

[Character mechanics](../MECHANICS.md) · [Godot helper](wardrobe_response.gd) · [Synthetic test](test_response.gd)

Run in this directory with Godot 4.8. The test creates a small skeleton and an animation in memory.

```sh
godot --headless --script "$PWD/test_response.gd"
```

A successful run ends with `Response checks: 58. Failures: 0`. It checks world and local wind direction, matching carrier speed, a separate updraft, fixed-step convergence, deflection limits, freezing, blend ownership, isolated shader values and contact events. It tests no wardrobe GLB. The headless run does not judge rendered shader output, collisions, clothing clearance, sound playback or game integration.

## Connect a preview figure

Use one helper per skeleton. This example assumes a free pennant hanging along the anchor's negative Y axis. Replace the illustrative names and angles with measurements for the imported rig. In Godot, `Vector3.BACK` is +Z.

```gdscript
const Response = preload("wardrobe_response.gd")

var response := Response.new(plate_id, skeleton)
var registered := response.add_chain("head", ["pennant", "fringe"],
    Vector3.BACK, Vector3.DOWN, 30.0)
var pair_registered := response.add_pair("bell", "metal", "metal", 0.5, 0.0)
```

Check both return values. Register chains before selecting clips. Each chain is a continuous series of direct child bones with the same hinge axis in the anchor frame. The first free bone pivots at a fixed attachment. Use a different chain for each independent panel. The total angle limit is split across the joints. This is a bounded single-axis approximation for free tips. Provide collision constraints separately for clothing near the body.

1. Before evaluating a new clip or blend, call `response.select_clips([outgoing, incoming])` with the actual Animation resources. Call it again with just the incoming animation when the blend ends. Use `[]` only when there are no active clips. One enabled keyed track on a free joint reserves that entire chain. Track matching assumes one skeleton and uses the first path subname. Avoid feeding a second live driver into those bones.
2. After evaluating the body pose, call `response.step(delta, air_world, actor_velocity, flags)`. Both vectors are world metres per second. Include the carrier. Optional final argument `{"head": head_velocity}` supplies the complete velocity at that attachment. The hinge uses a damped spring at 120 Hz, independent of the game's tick. Wet parts have a smaller target and greater damping. Frozen parts hold their last angle. The caller supplies state flags directly from the simulation.
3. Call `response.reset()` on seeks, teleports and discontinuous corrections. Re-evaluate the current pose before the next sample. The solver rejects gaps over 250 ms, invalid velocities and calls before clip selection. It returns false for a rejected step.
4. For a diagnostic opaque swatch, assign [surface_preview.gdshader](surface_preview.gdshader) to a ShaderMaterial. Install `response.actor_material(template)` on this actor's swatch. Call `response.set_surface_state(flags)` whenever the state changes, including initialisation. The shared template stays untouched. For the actual outfit, reuse the uniforms in the existing textured shader and mask absorbent areas.

## Supply contacts

Call `response.contact(pair_id, seconds, gap_m, normal, velocity, point)` on both approach and separation. Use the normal from B to A and the point velocity of A minus B. Register the effective mass in kilograms and damping from 0 to 1. The caller supplies contact geometry. A separation over 2 mm arms the pair. A subsequent touch closing at 0.05 m/s or more can produce one event. Initial overlap, chatter and prolonged contact are silent. These are preview thresholds.

The returned dictionary is empty for silence. Otherwise it includes the plate and pair, two surfaces, cue, time, world point, closing speed and gain. Route it to a local sound system. A metal pair produces `metal_clink`, fabric or fur produces `rustle`, and other pairs produce `impact`. Gain scales with the square root of impact energy before saturation and damping. No sound files, simulated hearing, damage or game rules are included.

## Test the imported skeletons

From the wardrobe 3D directory, run the following against the rigged GLBs. Append individual plate IDs to restrict the run.

```sh
godot --headless --script "$PWD/response/test_exports.gd" -- "$PWD/rigged"
```

[Export evidence](../production/wind.json) gives the selected joint names and the measured angle at the first free joint. The test imports each GLB, registers one recognised chain, reserves tracks from all its clips and samples playback 41% into each clip. The driver must leave the keyed joint alone.

It then stops playback and resets the skeleton. Each stage applies a 5 m/s calibration wind along the attachment's local X axis for 90 ticks at 60 Hz. The test checks movement, a frozen hold during reversal, a thawed reversal, weaker wet deflection and a final reset. For example, the V425 fur root moved 8.38° dry and 5.028° wet. The wet response is a tuning choice. The test does not measure real wind fields, the entire garment, fur strands, collisions, lighting or sound.

For V105, use the raised tips of the short crest. The rigid ears follow the head and the heel springs belong to the action. The exposed hair tips now have their own weighted joint.

## Test metal contact on the council bell

```sh
godot --headless --script "$PWD/response/test_bell.gd" -- "$PWD/rigged/841.glb"
```

[The bell test](test_bell.gd) follows the bell and clapper joints from the imported Bearfolk rig. The collision proxy uses the spherical striker and a circular section of the lower inner lip, sized from [the study](../src/m841.py). Relative velocity is measured in the bell frame. World movement of the wearer therefore cannot trigger a strike by itself.

The five authored clips give 893 samples at 120 Hz including endpoints. The smallest measured gap to the proxy rim was 24.871 mm. None fired a cue. With playback stopped, the calibration pass swung the bell and held the clapper fixed relative to it. This also stayed silent. A separate ±21° sweep of the free clapper fired exactly two `metal_clink` events, at 0.342 and 1.025 seconds. Holding the striker at either limit did not retrigger. The synthetic sweep intentionally goes 1.283 mm into the proxy to test the contact edge. Neither calibration motion is written to the GLB.

The contact preview identifies when a sound could play. The game still needs to choose a sound and place it at the reported world position. It would also need to supply actual collider data and establish whether an event has gameplay consequences.
