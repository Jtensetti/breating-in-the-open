# S303-S401 live-response continuation

This continuation started from branch head
`5217ce733f12dd80a421790fb7a99e2f304d996c` and published three isolated,
source-pinned close-mesh trials. It did not change model, rig, animation, LOD,
material, portrait, production-status or client bytes.

| ID | Commit | Sampled result | Plate-specific result |
|---|---|---|---|
| S303 | `d79b441c52d10d0fb11b977d73f02bf4f8ee9987` | 809 paired poses x 102 named pairs; zero introduced contacts in accepted gust, reverse and still traces; 24,027 Godot checks with zero failures | All four wing chains respond while sleeves, cuffs and hands remain authored. A point-only fit introduced long/lesser-wing contacts at action frames 124 and 126; the failed trace is retained and exact local triangle patches pass the full rerun. Wing-to-sleeve sampled gaps are 50.507-69.257 mm. The asset contains no ladder or trunk, so cuff-to-bark remains open for an environment fixture. |
| S304 | `389aaae8b73fe4e5828b35bfd2ed2e304bf7ee21` | 809 paired poses x 75 named pairs; zero introduced contacts or unsafe bases in every accepted trace; 24,509 Godot checks with zero failures | The striped rosette remains on the wearer's left with 0.0 mm live drift. The chain and pendant retain a measurable decaying stop while mask, cap, sash, cape and skirt remain authored. |
| S401 | `776a8ebfb6067549bc4f0770202292f01962656f` | 809 paired poses x 170 named pairs; zero introduced contacts or unsafe bases in every accepted trace; 24,509 Godot checks with zero failures | The mantle settles at frame 117 and the long pearls at frame 119. The strand stays outside the shoes with a 188.141 mm sampled vertex gap. Two larger pearl amplitudes introduced 9+3 and then 1+1 pose contacts against belt/piping; both rejected reports are retained before the clean 0.04-degree result. |

All three authored/live montages were reviewed at matched poses. The evidence is
discrete 60 Hz Blender CPU skinning plus Godot 4.8 lifecycle testing, not
continuous collision or a hardware-render benchmark. No source, distance-pair,
rig, material or portrait hash changed, so the material registry did not need
regeneration. Global quality-gate counts remain unchanged: base, motion, close
budget, additive calibration and distance pairs are 213/213; global live
collision and crowd acceptance remain 0/213.

The next unclaimed atlas ID in catalogue order is **S402**.
