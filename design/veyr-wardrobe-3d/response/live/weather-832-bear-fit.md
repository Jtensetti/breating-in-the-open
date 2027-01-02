# 832 — Hearthbound coppersmith live-response trial

## Scope and source

This is an isolated Godot 4.8 and Blender trial for atlas plate 832 at source
HEAD `64a15854c0725d5a00418d28a62ad9b2b6f39c78`. It operates on the verified
`rigged/832.glb` SHA-256
`44633ae6f652f30deae946188f1cc7f1c8e9690f70ef6997d8908c5e63e43777`.
It does not replace the rig, base model, material registry, portraits or game
client.

The plate describes an adult male Bearfolk Hearthbound coppersmith in a
brick-red gilt jacket, striped sash, narrow laced cuffs and dark hide apron.
Its explicit motion test is a hammer strike past the off hand while the cuffs
stay tight and the apron remains centred.

## Actual model and controller boundary

The imported GLB contains 33 named meshes and the five clips
`action_832_strike`, `idle-loop`, `run-loop`, `turn` and `walk-loop`. It does
**not** contain a hammer, workpiece or anvil mesh. This trial can therefore
measure the exported right-paw strike trajectory and the off hand, cuffs and
apron, but it cannot approve hammer-head/off-hand or hammer/workpiece
clearance.

The additive controller owns six existing bones only:

| Anchor | Chain | Limit | Profile |
| --- | --- | ---: | --- |
| hips | `panel.L` | 1.10° | `leather` |
| hips | `panel.R` | 1.10° | `leather` |
| hips | `vent.R` | 1.05° | `leather` |
| hips | `sash` → `fringe` | 1.85° | `canvas` |
| hips | `tail` | 1.30° | `fur_bear` |

The sleeve, paw and lacing bones remain wholly authored. This preserves the
strike action and prevents the environmental layer from changing the cuff
fit being measured.

## Complete affected-pair proof

All vertices in all 33 named meshes were compared between authored and live
states over every captured pose. Exactly eight mesh sections changed:

- `Hammer apron`
- `Left apron closure`
- `Left apron return`
- `Right apron closure`
- `Right apron return`
- `Long sash fall`
- `Short sash fall`
- `Soot black tail`

The remaining 25 meshes were identical in the computed world-skinned arrays.
The complete affected matrix is therefore 28 moving/moving pairs plus 200
moving/unchanged pairs, or 228 named pairs. Each scenario audits 184,452
pair-poses (228 × 809) using Blender BVH triangle overlap. Existing authored
contacts remain authored contacts; acceptance requires zero *introduced*
contacts.

## Motion, guard and lifecycle evidence

The 809 paired poses are sampled at 60 Hz across all five clips and a
360-sample crossfade.

| Scenario | Poses | Named pairs | Pair-poses | Unsafe base | Introduced contacts | Backoffs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| signed gust | 809 | 228 | 184,452 | 0 | 0 | 2 |
| reverse | 809 | 228 | 184,452 | 0 | 0 | 0 |
| still | 809 | 228 | 184,452 | 0 | 0 | 0 |
| point-guard-only control | 809 | 228 | 184,452 | 0 | 0 | 2 |

Peak live vertex displacement is 0.933 mm in signed gust and 0.944 mm in
reverse flow. All eight affected sections exceed 0.1 mm in active flow. The
still-air maximum is 0.000304 mm; numerical changes affect 17 triangle-pair
records but introduce no contact.

The lifecycle test performs 20,658 checks with zero failures. It rejects
25/25 fitted weighted-coincidence collapses and 86/648 exaggerated angular
guard cases. Dry settled rotation sums to 0.3908°, wet response attenuates to
0.2634°, frozen relative drift remains below 0.056°, and thaw into reversed
flow changes by 0.209°.

## Plate-action measurement

`action_832_strike` has 129 samples. The right hand travels 570.981 mm
vertically and 1,010.150 mm along its largest horizontal axis; its low point
is frame 126. The left hand remains the lesser-moving off hand. At the right
paw's low point the nearest right-paw/off-hand vertex separation is
930.803 mm. This is a paw proxy, not a hammer clearance measurement.

Across the action, the left and right paw-to-lacing distances stay within
14.274–16.071 mm and 11.885–16.066 mm. Live apron-return midpoint error about
the imported hips origin remains 0.002–0.177 mm (authored 0.063–0.064 mm).
The full triangle audit, not these vertex distances, is the contact gate.

## Visual review and deviations

The pose-matched mid-strike images use identical camera, pose and lighting.
Manual inspection confirms the black Bearfolk silhouette, gilt brick-red
jacket, striped sash, narrow laced cuffs, asymmetric apron closures, boots and
short tail remain readable. The apron stays visually centred and the live
offset is intentionally too small to disturb the authored silhouette.

The render is a Blender vertex-colour approximation. The atlas has denser fur,
embroidery, leather wear and hammered-metal detail than this low-poly rig. The
missing hammer is the material plate deviation that blocks the complete action
test; no substitute prop was fabricated.

## Limits

This is discrete 60 Hz CPU skinning and triangle-BVH sampling, not continuous
collision detection, pressure cloth, strand fur, hardware render profiling,
crowd testing, client integration or production-wide approval. Any changed
rig hash, weights, response profiles, owned bones or affected mesh set
invalidates the evidence and requires a full rebuild and re-audit.
