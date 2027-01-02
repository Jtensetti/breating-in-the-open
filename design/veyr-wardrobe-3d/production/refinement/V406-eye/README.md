# V406 — First Voice of the Opera, orbital shape correction

[Concept plate](../../../../veyr-wardrobe/plates/V406.md) · [four views](../../../../veyr-wardrobe/images/merefolk/V406.png) · [approved close rig](../../../rigged/V406.glb) · [experimental GLB](V406.glb) · [same neutral pose, three views](review.jpg).

The adult Merefolk Birdfolk singer's concept has narrow, warm rusty eyes beneath swept ivory plumage and a long tapered bill. The first mesh has conspicuously round eyes, reading more owl-like and surprised than the composed operatic character. The front render makes the roundness especially clear; the side render confirmed the bill was already long, so it was deliberately left unchanged. This independent trial changes exactly the orbital geometry, not the preceding [wing-root material trial](../V406-wing-material/README.md), nor the approved source used by the [active cloth controller](../../../response/live/opera-V406-fit.md). Neither trial is promoted.

[Source tool](../../../src/refine_eye_V406.py) identifies the five authored eye components per side in the exact source's `Brow and gaze` mesh by shared-position/dye topology: rust rim, black surround, amber iris, dark pupil and the small cream catchlight. The three cream brow feathers and ivory brow pipe on each side are excluded despite the shared catchlight pigment. All ten components receive a shared per-side affine fit around the outer rim's measured centre: horizontal width ×1.10, vertical opening ×0.63, 0.14 mm upward shear per lateral mm, unchanged depth. This gives a narrower, slightly oblique aperture without repositioning the eye or losing the catchlight. Normals are transformed by the inverse transpose, renormalized. The 711 orbital vertices change by at most 10.2162 mm; 233 eyebrow/feather vertices, all other meshes, indices, UVs, colors, joint indices, weights, inverse bind matrices and 780 animation channels remain byte-identical. The outer width changes from 48.96 to 53.86 mm and height from 52.61 to 33.14 mm on each side. All 17,654 triangles are retained.

The camera-matched neutral render uses the same lenses, light and rest pose; the narrowed aperture is visible from frontal, quarter and side views, with less round-eyed expression. The eye is still low-poly with a simplified dark pupil and a broad bright rim; this is not a sculpt-level match. The beak tip extends to the edge of the side crop in both images, intentionally not used to assess bill length. More anatomically integrated lids, feather grain and head/crest silhouette remain outstanding.

## Verification

- [Binary/edit proof](orbital.json): source SHA-256 `34b6e1bc0eed7eab438b1ad17d1190964ca5328c9ed34b0614a1a58a3529e5f0`; candidate `f5de4f4ca95adac9b7fb935458e3b9e71a734e13c80efffd813b93e729ab6d87`. Only POSITION and NORMAL bytes and position bounds changed. All 888 gaze mesh triangles retain connectivity; minimum area ratio 0.63089.
- [Blender imported deformation](motion.json): all 227 authored poses, gaze against each of the 38 other mesh sections, 8,626 pair/pose comparisons, zero newly intersecting named pairs. The existing gaze/head connection remains in all 227; maximum triangle pairs reduce 245 to 239. [Socket proof](socket.json) separately confirms both rust rims are attached to the head before and after (42→39 and 42→37 triangle pairs), with every contacted head and rim vertex fully weighted to the same head joint. This is a fixed orbital attachment, not simulated eyelids.
- [Static rig validator](validator.json): 52 joints, 39 meshes, 19,202 vertices, all five clips, zero errors/warnings. [Godot imported pose comparison](godot-material-motion.json): 711 actual imported eye vertices changed, peak 10.2162 mm; 11,804 joint-pose comparisons, zero translation/basis difference, 227 normalized wet/frost/dry material state updates during playback. Imported eye material `Veyr/eye/0/2`. Old digest rejected with no mutation. [Godot close smoke](godot-smoke.log) passed.
- [Isolated staging proof](stage-proof.json), [trial V406 binding](binding.json), [staged material verifier](stage-verify.log): rebuilt with 213 close rigs and 51 accepted distance pairs, 315 actual Godot imports, 10,496 checks, zero failures. The material builder and verifier exactly match the source-commit Git blobs; the accessor used by the local orbital tool is byte-identical to the staged builder accessor. All other source assets were previously validated against E83AB2409EE0BD9200CD88754989FEDD2506B95E. Only V406 was substituted within this private test stage; no override migration or distance invalidation was required.
- [Rebuilt portrait manifest](portrait.json), [single-ID audit](portrait-audit.json), [Godot portrait smoke](portrait-smoke.log): 71,928 portrait triangles, 2,647 fibre cards, 780 retained animation channels, 52 joints, zero audit errors. One unchanged back-facing source normal in copper silk (triangle 339). Portrait remains a generated product and was not promoted.

## Reproduce

From the complete 3D wardrobe directory, Blender 5.3.1, Python/NumPy, Godot 4.8:

```sh
D=$(mktemp -d)
python src/refine_eye_V406.py rigged/V406.glb "$D/V406.glb" "$D/orbital.json"
blender -b -P src/audit_eye_V406.py -- rigged/V406.glb "$D/V406.glb" "$D/motion.json"
blender -b -P src/audit_eye_socket_V406.py -- rigged/V406.glb "$D/V406.glb" "$D/socket.json"
blender -b -P src/review_eye_V406.py -- rigged/V406.glb "$D/source"
blender -b -P src/review_eye_V406.py -- "$D/V406.glb" "$D/candidate"
python src/validate_rig.py "$D/V406.glb" --json "$D/validator.json"
python src/stage_eye_V406.py . "$D/V406.glb" "$D/orbital.json" "$D/stage"
python "$D/stage/materials/build_library.py" --root "$D/stage" --skip-maps
python "$D/stage/materials/tests/verify_registry.py" --root "$D/stage"
godot --headless --script "$PWD/src/test_eye_V406.gd" -- "$PWD/rigged/V406.glb" "$D/stage" "$D/godot-material-motion.json"
```

For the isolated one-ID portrait, use [the existing portrait procedure](../../../portrait/README.md), original master GLBs, a new empty tailored folder, the staged rigged folder and an independently compiled `occlusion.so`. Build only V406, then call `portrait/hero/audit.py` module's `one((source, output, record, masters, tailored))` as the full CLI expects all 213. Rebuild and revalidate the active controller and all candidate-specific hash dependencies before any promotion; current active controller remains bound to the approved source. No full art, live physics, target GPU or client approval.

**Post-build live dependency recheck:** [candidate-specific refitted crest/gaze probes and final weather traces](live-recheck/README.md) pass scoped sampled contacts and lifecycle tests. Neither the candidate nor its regenerated controller dependencies have been promoted to the active registry.
