# Pass 05 · Three roads that return

29 December 2026. Source implementation on top of 0921b68.

## Places

- **The High Drift — the southern common.** On the Crooked Loom, a new contour route connects the southern landing road to the east ropewalk. A short branch reaches the coast watch, with four additional house-type objects along the common and its eastern end, supplies, a crest and surviving shore markers. The server now attempts three additional local folk rounds and two additional wildlife rounds after the old roster. Bronwen gives an optional hint. Existing house geometry and material handling are reused.
- **The Reach — the Split Quarry.** Cairnfall's upper quarry route connects two points on the ferry slip, offering a different return from the shore. A level shelf, stone, broken masonry, cargo and lamps tell the history of the missing bridge. The place has an address and two intended local workers with distinct dialogue. The established inn and ferry paths remain.
- **The Underfold — the Green Lid's far glade.** A loop branches from the lamp road and rejoins it, with a graded side trail, mature fungi, harvestable crystal and the remains of a work rack. Merrin mentions the new trail in the existing optional job; it has no new quest gate. The original descent and raid locks remain.

## Evidence

Read the rebuild brief, previous pass, source and the reference study. Decoded and examined actual W090 (Halaa's four approaches and the slopes between them) and Z170 (layered rock, grass, canopy and distant landmarks) from the reference branch at c334cd73. The new routes follow the principles of alternative approaches and a landmark beyond the foreground. Third-party images are not included in the game. Consulted the Ponytail skill and Game Development Studio workflow; no new dependencies or assets were purchased.

Static JavaScript calculations from the authored waypoint and object coordinates: the common and watch branch total 330.3 m in plan, the quarry 145.8 m, and the glade 135.6 m. New object counts: 13, 10 and 14 respectively. Minimum new object-centre distance to the corresponding route polyline is 5.49 m, 5.21 m and 5.11 m. The first proposed glade layout failed this check; moved the lamp, crystal and wall. The revised common also clears sampled pre-existing object centres by at least 5 m. These are geometric source checks, not swept-collision, footing, or movement tests. The actor append order preserves the prior seed order but actual successful rounds and IDs still need a simulation check. The existing Underfold object-count and Cairnfall resident interaction tests were updated to cover the added content; they have not run.

## Open

The execution environment was Linux without a GitHub-network checkout, Rust/Cargo, Godot, Claude Code, Codex, Sculta or game-dev CLI. The changes were staged in an isolated GitHub branch instead. No model invocation, compiled build, packaged client, rendered gameplay, or new Mac artifact is claimed. Verify new and old footings, the four additional sky interiors, the resident interactions, the Underfold loop and its return, save compatibility and the existing Loom 100,000-triangle terrain budget before considering the pass playable in a released build. The current scale is still a local expansion, not a continental island or a completed world rebuild.
