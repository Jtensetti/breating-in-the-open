# Finishing handoff · Veyr

[Production register](index.md) · [Current state](status.json) · [Modelling procedure](README.md)

Codex owns the 213 base studies, integration and publishing on `design/veyr-kit-1.5.1`. Claude supplied the validator patch integrated at [207a2be](https://github.com/Jtensetti/breating-in-the-open/commit/207a2be2523fce42fe1df52ab38d9cb5312c240c). The [first assignment](V108-handoff.md) returned a V108 source implementation. Codex corrected the fit, regenerated the export and checked the [result](V108-motion.md). The [second assignment](V207-handoff.md) covers the Dust Rider at an exact 103-base revision. The production register records acceptance separately from these assignments.

After each base batch is checked, give Opus an explicit list of IDs from the register and the applicable atlas pages. Keep other workers on distinct IDs. Return source, test fixtures, observed results and unresolved defects to the integration owner. Keep sessions private. Codex tests and publishes the accepted changes and continues any unclaimed or blocked work. Use the current branch tip, preserve previous studies and leave gameplay and release branches untouched.

## One acceptance record per character

| Stage | What to deliver | How to check it |
| --- | --- | --- |
| anatomy | Correct proportions, hands, feet, jaw and garment intersections against four reference views. | Compare neutral, reaching and crouching poses from front, side and rear. Record any deliberate deviations. |
| geometry | Deforming topology, UVs where required, material consolidation and distance meshes. | Compare triangles, material surfaces, memory and silhouette at fixed camera distances against the source. Keep a close view of hands, face and ornaments. |
| rig | Armature, usable controllers, normalised joint weights and attachment sockets. | Check joint bounds, bind pose, weight sums, planted feet and deformation at shoulders, hips and knees. Inspect each species-specific extremity. |
| animation | Idle, walk, run, turn and an action based on the plate’s motion check. | Sample actual motion after export. Check timing, ground contact, transitions, loop seams and joint travel. The action may be unique to this plate. |
| cloth | Appropriate moving hems, wings, scarves or ornaments with anchors and collision volumes. | Test rest, a sharp turn, a stride and the plate action. Document model-specific rigid pieces. Verify Godot secondary motion or a tested bake. A Blender modifier alone does not travel in glTF. |
| engine | Working Godot 4.8 scene, resources, reproducible tests and motion preview. | Load the final deliverable in isolation, play every clip, inspect screen captures and measure the actual performance and clipping. Re-run the base audit. |

Keep evidence in `production/reports/<ID>/<stage>.json` with `id`, `stage`, `passed` and `evidence` containing measurements, test commands, asset paths and observations. Register the relative report path under `finishing[ID][stage]` in status.json only after review. Stages are ordered as in the table. The register checks report structure. The reviewer must verify the underlying measurements and observe the motion.

## Anatomy and garment constraints

- **Elves.** Test long ears against collars and headwear. Separate hair constraints from shoulder cloth and watch a high arm raise.
- **Knytlings.** Preserve short strides, large heads, gripping digits and the tail opening. Check the spiral at full extension and on a seat.
- **Wingfolk.** Give the wing pairs independent roots. Test the membrane against rear seams, hair and transparency sorting.
- **Hornfolk.** Make head turns clear the collar and both horns. Include the guardians’ distinct branch silhouettes. Give long trains separate lateral controls.
- **Shadowfolk.** Preserve the eye openings while the head turns under the hood. Keep the mask rigid and check the layered ruff.
- **Bearfolk.** Fit a broad shoulder and padded elbow around a real bending joint. Test the weight shift and each paw against the ground.
- **Birdfolk.** Test talon contact, folded wings and the bill against the chest. Let hat pennants follow the same wind.
- **Foxfolk.** Preserve ear clearance and the volume of the brush. Test saddle clearance, a crouch and a full turn.

For every people, keep children’s proportions and stride lengths distinct. Let faction identity come from tailoring and materials that remain readable in motion.
