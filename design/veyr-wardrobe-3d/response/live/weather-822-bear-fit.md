# 822 — Bearfolk night-watch live-response trial

## Scope and source

This is an isolated Godot 4.8 and Blender trial for atlas plate 822 at source
HEAD `dd2e19a140734f122178138918f9d2a7090f9e11`. It operates on the verified
`rigged/822.glb` SHA-256
`155dd28929477c4fdf963f151eb423964ea0153a969bf222ea674185a40f3a6e`.
It does not replace the rig, base model, material registry, portraits or game
client.

The plate describes an adult male Bearfolk Stormkin night watchman: a navy
diamond-quilted coat, rolled fleece collar, red loop closures, blue night cap
with red tassel between round ears, plum sash, rear gold crescents and round
tail. Its explicit motion test is a slow head turn side to side while the
collar compresses below the jaw without swallowing the round ears or cap
tassel.

## Authored model and controller choice

The imported GLB contains 34 named wardrobe/body mesh sections and five
imported animation clips: `action_822_watch`, `idle-loop`, `run-loop`, `turn`
and `walk-loop`. The capture also includes a 360-sample crossfade. The final
additive controller owns only these existing bones:

| Anchor | Bone | Limit | Response profile |
| --- | --- | ---: | --- |
| chest | `fleece.L` | 1.15° | `fur_bear` |
| chest | `fleece.R` | 1.15° | `fur_bear` |
| head | `ear.L` | 1.45° | `fur_bear` |
| head | `ear.R` | 1.45° | `fur_bear` |
| head | `tassel` | 2.35° | `cordage` |

The cap, sash, tail, undercoat and saddle skirts remain authored. This is a
deliberate plate-specific boundary, not a claim that those parts can never
receive live response in another trial.

### Why the accepted audit has 126 pairs

The first expanded experiment moved 12 meshes and audited 330 named pairs over
266,970 pair-poses. It was rejected because it introduced eight contacts:
three between long sash and left skirt, one between left skirt and undercoat,
and four between right skirt and undercoat. Those results are retained as a
rejected diagnostic and are not acceptance evidence.

For the corrected controller, every vertex in every one of the 34 named meshes
was compared between authored and live states across all 809 captured poses.
Exactly four meshes changed:

- `Rolled fleece collar`
- `Cap cord and tassel`
- `Left round ear`
- `Right round ear`

The other 30 meshes were byte-for-byte identical in the computed world-skinned
vertex arrays. Thus the complete affected named-pair matrix is six
moving/moving pairs plus 120 moving/unchanged pairs, or 126. No geometry that
the accepted controller actually moves is omitted. The proof is recorded in
`moving-set-validation.json`; any future controller change invalidates this
reduction and requires a new moving-set proof and BVH audit.

## Motion and environment evidence

The full capture contains 809 paired authored/live poses at 60 Hz. It includes
all five imported clips, the slow-watch action, the crossfade, dry gust,
reversed gust, still air, wet response, freeze hold and thaw into reversed air.

| Scenario | Poses | Named pairs | Pair-poses | Unsafe base | Introduced contacts | Backoffs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| signed gust | 809 | 126 | 101,934 | 0 | 0 | 0 |
| reverse | 809 | 126 | 101,934 | 0 | 0 | 0 |
| still | 809 | 126 | 101,934 | 0 | 0 | 0 |

Peak live offsets under the two signed flows were 0.769–0.770 mm for the
collar, 0.664–0.668 mm for the tassel, 0.332–0.335 mm for the left ear and
0.340 mm for the right ear. Still-air peaks remained below 0.0005 mm.

The lifecycle test performed 22,578 checks with no failures. All 26/26 fitted
weighted-coincidence negative controls were rejected, as were 48/540 angular
guard stress cases. Dry settled rotation summed to 0.8192°, wet response was
attenuated to 0.4757°, frozen relative drift was 0.0°, and thaw into reversed
flow changed by 0.3626°.

## Plate-action measurement

`action_822_watch` contains 129 sampled frames and turns the head through
103.828°. The authored collar vertical extent changes by 23.188 mm, with its
minimum at frame 100. At the sampled states, the live minimum muzzle-above-
collar vertex clearance is 103.680 mm, tassel-bottom-above-collar clearance is
58.045 mm, and the left/right ear-to-collar vertex clearances are 107.650 mm
and 113.245 mm. These discrete vertex metrics supplement, but do not replace,
the full triangle-BVH contact audit.

## Visual review and atlas deviations

The matched four-view sheet uses identical authored/live pose, camera and
lighting at action frame 100. It confirms the Bearfolk silhouette, navy quilted
coat, pale collar, red closures, plum sash, cap/tassel, round ears, tail and rear
crescents remain legible. The collar stays below the jaw and does not visually
swallow the ears or tassel. The live offsets are intentionally subtle and do
not alter the authored silhouette.

The render is an inspection approximation using Blender vertex-colour
materials, not a final material-library render. The atlas image is a stylized
four-view concept; the model has simplified low-poly facial planes, fur clumps,
quilt relief and closure hardware. Some authored collar/muzzle contacts persist
in both states; the acceptance condition here is zero *introduced* named-pair
contacts, not retroactive correction of authored topology.

## Limits

This evidence is discrete 60 Hz CPU skinning with triangle-BVH checks. It is not
continuous collision detection, a strand-fur or pressure-based cloth solve, a
GPU/hardware performance measurement, crowd testing, client integration or
production-wide approval. GLB does not carry a Blender cloth simulation into
Godot. Any changed source hash, rig, weights, controller ownership, response
profile or mesh set requires regeneration and re-audit.
