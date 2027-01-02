# Combined alternate material registry · 42 individually authored candidates

This is a new, isolated integration exercise, not promotion to the active close
rig registry. All 42 lossless triangle-material partitions from the
[elf children](../elf-child-material/README.md), [other children](../other-child-material/README.md),
[Birdfolk](../birdfolk-surface-material/README.md), [mixed tailoring](../mixed-tailoring/README.md)
and [V406 combined](../V406-combined-material/README.md) studies coexist in a single
registry; their approved source GLBs and all earlier studies are retained.
The [candidate manifest](evidence/candidate-manifest.json) pins each original and
candidate digest and the complete reviewed material overrides. The [source tree
proof](evidence/source-proof.json) matches all 84 actual GLB Git blob IDs to the
branch tip at the start of this run.

All 68 originally flagged mixed slots no longer use the mixed-review fallback in
this isolated registry. Where pigment identity cannot distinguish physical
layers, the reviewed **composite conservative profile** still represents a mixed
physical surface. It is not a new mask or a proof of fibre identity. The
approved registry has not changed. The 25 already accepted distance pairs whose
source digests differ are withheld from this trial only; 96 pairs plus 213 close
rigs remain.

* [Candidate bindings and tests](evidence/binding-verification.json): 405 actual
  Godot imports, 11,309 checks and zero failures; 8,647 surfaces, 272 source-reviewed
  assignments, 244 preserved surfaces, 192 unresolved distance surfaces and **zero
  mixed-review policy slots in this alternate registry**.
* [Rebuilt portrait manifest](evidence/portrait-manifest.json) and
  [packed audit](evidence/portrait-audit.json): all 42 portraits regenerated from
  these candidate hashes, 42 passed. The old tailored overlays are excluded
  because they are bound to different hashes. Actual [Godot playback](evidence/portrait-godot.log)
  loaded 42 portraits/210 clips with zero failures. This is not a visual
  art-direction or hardware acceptance test.

Reproduce with the [combined staging tool](../../../src/stage_combined_material_trials.py),
[portrait subset builder](../../../src/rebuild_combined_material_portraits.py) and
[packed subset checker](../../../src/audit_candidate_portrait_subset.py).
Use a complete approved wardrobe root, a fresh trial directory, and the published
portrait hero tools and compiled visibility library. Rebuild material bindings
and run materials/tests/verify_registry.py in the trial. Source-specific live
response, corrected face/hair geometry, dependent distance rebuilds, and real
renderer measurements are still required before promotion.
