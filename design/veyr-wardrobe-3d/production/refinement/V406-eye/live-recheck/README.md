# V406 orbital candidate — live response dependency recheck

The [orbital candidate](../README.md) is not the active close model. Because the silhouette of the face changed and the crest probes include Brow and gaze, the original live fits were **not** blindly rehashed. The existing [source controller and tests](../../../../response/live/opera-V406-fit.md) were copied into the isolated candidate stage; an unguarded candidate-only Godot capture refitted 52 weighted point pairs against actual candidate import data. The [refitted probe file](probes.json) binds to SHA-256 f5de4f4ca95adac9b7fb935458e3b9e71a734e13c80efffd813b93e729ab6d87. Two crest/gaze probe records changed; the other 50 records matched. The active approved GLB and its original live probes remain unchanged.

| Trace | Sampled paired poses | Peak copper silk / train / crest | Newly intersecting named pair/poses |
|---|---:|---|---:|
| [Gust + wet/frost/thaw](gust.json) | 809 | 45.73 / 18.88 / 8.75 mm | 0 |
| [Reverse + wet/frost/thaw](reverse.json) | 809 | 45.73 / 18.94 / 8.75 mm | 0 |
| [Still control](still.json) | 809 | <0.001 / <0.001 / <0.001 mm | 0 |

All 146 moving-section named pairs independently tested in Blender BVHs: 354,342 comparisons, zero newly intersecting named pairs, zero unsafe baselines. Crest versus the changed gaze mesh has no intersections in either authored or layered poses across these traces. Five reverse-wind point-guard backoffs; no full collision solver. Inherited source garment and crest contacts remain. [Lifecycle](lifecycle.log): 24,501 actual Godot checks, zero failures, seven forced guard rejections of 108 trials, unchanged wet attenuation, zero frozen relative drift. [Attachment](attachment.json): 129 final-note pairs per trace, 58 fully pin-weighted cloth anchors and the pin remain exact, rigid fringe shape deviation <0.001 mm, silk/fringe-to-tail sampled gap ≥317.22 mm. These checks cover sampled candidate motion, not continuous contacts, eyelids, full feather/cloth physics or target renderer performance.

## Reproduce isolated recheck

After creating the candidate-only stage as described in the parent and rebuilding material bindings, copy the active response/live directory to the stage's response/live directory (never replace files in the source wardrobe). Execute the reproducible steps in the active [fit documentation](../../../../response/live/opera-V406-fit.md) with PWD pointing to the stage; instead of comparing fitted probes to the original, copy the newly generated probes into the stage's response/live/opera_probes_V406.json and compare against this candidate record. Run three captures, Blender independent audit, attachment and lifecycle tests. Verify the candidate digest before any use. Do not edit the active binding or register this as full quality approval.
