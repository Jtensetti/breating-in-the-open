# V124 · After Closing — bounded live beard response

This is an isolated, hash-bound additive response for the exact close rig
`58f6cee72272f9d9d324ac72ef9a3b71b89b57aef32989fd8fce6ea0f8d20175`.
It runs after animator evaluation through `wardrobe_live_layer.gd`; it never
writes the GLB and never owns the jacket, sleeves, loaded tool cases, straps,
hands or locomotion.

## Decision

Accept the visible pointed beard at a five-degree additive budget. This was the
largest tested ordinary budget with zero fitted-guard backoffs and zero newly
intersecting named surface pairs in both signed gust and reverse traces. The
exact peak vertex displacement was 8.352 mm. A 7.5-degree trial backed off 3
reverse samples and a 10-degree trial backed off 9, so neither is retained.

The blue tool cases retain their stiff loaded silhouette. Their dedicated
`case.L` and `case.R` joints are animator-owned; the rig has no separately
weighted flexible flap chain that could be safely driven without changing the
accepted asset. The explicit left/right sleeve-edge to tool-case guards remain
active and the 129-frame stroll audit measured a 115.992 mm minimum surface
distance, with zero protected-vertex movement from the live layer.

## Measured coverage

Each gust, reverse, still and unguarded trace contains 809 authored/live pose
pairs: all five clips at 60 Hz plus a 360-frame sequence crossing all five clips
with 0.2-second blends. Thirty-five exact named-section pairs were checked per
pose in Blender BVH (28,315 pair/poses per scenario). Gust and reverse include
signed horizontal flow, updraft/downflow and carrier velocity; their staged
flags exercise dry, wet, frozen and thaw states.

The final four accepted traces have zero introduced named-pair contacts, zero
unsafe bases and zero guard backoffs. The lifecycle test ran 23,073 checks with
zero failures, preserved all unowned joints, restored the animator pose exactly,
held frozen state, moved on thaw, rejected stale hashes and hitches, and rejected
4 of 36 deliberately rotated guard candidates.

The 25-degree unguarded overdrive is deliberately retained as a failing negative
control. It moved the beard 41.141 mm and changed 705 intersecting attachment
triangle-pair poses; its audit writes complete JSON and then exits 1.

## Limits

These are discrete CPU-skinned 60 Hz samples and offline Blender visual proxies.
They do not establish continuous collision detection, physical cloth, shader or
wet-surface appearance, audio cues, or target-hardware performance. Existing
attachment contact between the beard tuft and face remains authored; acceptance
is based on no newly intersecting named pairs and the fitted chest/collar guards.

