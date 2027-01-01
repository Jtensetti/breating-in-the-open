# S108, S202 and S301 live-response continuation

Source branch head read before the batch: `7e3b88939a0febde4c5de042de67b0edfeca389a`.

This batch adds isolated, source-bound response trials for three existing verified rigs. It does not modify a model, animation, LOD, portrait, material binding, production register or game-client file. The base, five-clip motion, close-budget, additive-calibration and distance-pair registers therefore remain 213/213. Global live-collision and crowd approval remain 0/213 because these isolated trials are not the complete shared gate.

## Published trials

- **S301 · The Blue Dyer's Midsummer Night** — commit `6bdbc41e34767276b30f21f03ef3b8b9328a4d4a`. Two bell-sleeve joints are live-owned; the rosette, sash and slit skirt remain animator-owned. Four traces each cover 809 poses and 134 named pairs. Godot completed 25,949 lifecycle checks with zero failures.
- **S202 · The Saddler's Seal** — commit `df25dbeb3762a12e59473e7f07241f058a0d63bb`. Ten tail joints and six fan-drop joints are live-owned; the ribbons and fan remain animator-owned. Four traces each cover 809 poses and 284 named pairs. Godot completed 23,064 lifecycle checks with zero failures.
- **S108 · The Ice Hotel Hostess** — commit `e159ced18ca515a49007d4f10f4764dda34158c2`. The accepted layer owns only the two ears and short tail. Three accepted traces each cover 809 poses and 111 named pairs. Godot completed 20,178 lifecycle checks with zero failures.

## Corrections retained as evidence

S202's first full audit exposed `Tail scutes` as a tail-skinned moving section that had been classified as static. The package records the failure, corrects the ownership set and reruns every trace.

S108's point-only shell trial and a reduced shell trial each introduced 11 sampled left/right dress-panel contacts. A local triangle patch disagreed between Godot's coplanar guard and Blender's BVH tolerance, so it was rejected. The accepted trial removes additive shell ownership instead of weakening the guard. Both rejected shell traces remain in the evidence directory.

## Resume point

The next unclaimed atlas candidate in catalogue order is **S303 · The Pear Grafter on the Ladder**. Re-read the current branch head and response directory before assigning it; another worker may have published in the meantime.

No rendered hardware-performance claim was made in this batch.
