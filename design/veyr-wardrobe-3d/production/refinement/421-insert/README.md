# 421 — front saddle-insert relief trial

**Separate close-rig candidate; not an accepted replacement.** The current close rig, its original Blender study and its approved distance pair remain unchanged. Review [the concept](../../../../veyr-wardrobe/plates/421.md), [distance fit](../../../lod/421.md) and [active garment response](../../../response/live/relay-421-fit.md).

The source's cream front hip insert intersected the right split skirt at frames 26–37 of the 30 Hz mounting clip. Four affected source vertices lie near the front mid-hip. A narrow, symmetric, smooth front depression uses a compact radial field over the actual insert (not blanket character scaling). At maximum **15.988 mm** relief, 36 exported position vertices and corresponding normals change. All other GLB document fields except POSITION bounds, skin, animation, UV, colour, indices and material bytes are exact. The smallest affected triangle area remains 90.13% of original. The [same-pose comparison](review.jpg) shows the fitting does not broadly change the coat's silhouette; a slight change in front insert surface is visible. The painted reference has richer cloth folds, narrow eyes and finer tailoring than this stylized rig; this correction is not a complete close-art approval.

- Original SHA-256 `f4d45bec612c457214586664f6e5eb40a09212b3f90af33e58951e1acc2f9c73`. Trial [GLB](421.glb) SHA-256 `2fc61a96ec2c1f73b93d10ad0b3d1c0176dcf4196f14fec86fdd8f48e290d934`.
- [Edit](edit.json), [generator](../../../src/refine_insert_421.py), [authored contact audit](contact.json). Blender re-imported all 227 authored frames, 27 insert/other-mesh pairs per frame: 6,129 comparisons, zero newly intersecting pair/poses. Right skirt contact 12 frames → zero. Existing insert/left and right breeches and upper coat seams remain; four additional triangle contacts within the already overlapping right-breeches pair across mounting samples are disclosed. There are no newly intersecting named pairs.
- [Active replay audit](live-contact.json): actual candidate Godot import has 36 changed vertices, 27 unchanged other meshes, no authored bone matrix differences. Three original live traces were replayed on the candidate's actual imported skin arrays and independently checked in Blender. 65,529 insert/other pair/pose comparisons, each containing authored and live checks. The right skirt authored overlap 35/35/35 frames and live overlap 35/33/33 → zero in each trace; no newly intersecting named pairs. This is replay, not an installed candidate live guard. Registration still rejects the candidate until new source-dependent guards are verified.
- [Validator](validator.json), [Godot playback](godot-smoke.log): 44 joints, 28 meshes, 15,185 vertices, five clips, zero errors.
- [Isolated stage proof](stage-proof.json), [trial binding](binding.json), [material regression](stage-verify.log): updated content digest for the unchanged clasp artist override after exact non-insert-byte proof. Excluded the stale 421 distance pair from this isolated root. 295 actual Godot imports, 10,328 checks, zero failures.
- [Portrait rebuild manifest](portrait.json), [audit](portrait-audit.json), [Godot playback](portrait-smoke.log): 50,173 triangles, 44 joints, 660 channels, five clips, zero audit errors. Uses current branch portrait tools and original unrigged master; active portrait is not replaced.

Reproduce from the wardrobe directory (fresh paths):
```sh
D=$(mktemp -d)
mkdir -p "$D/candidate"
python src/refine_insert_421.py rigged/421.glb "$D/candidate/421.glb" "$D/edit.json" --depth-mm 16
blender -b -t 2 --python-exit-code 1 -P src/audit_insert_421.py -- rigged/421.glb "$D/candidate/421.glb" "$D/contact.json"
blender -b -t 2 --python-exit-code 1 -P src/review_insert_421.py -- rigged/421.glb "$D/candidate/421.glb" "$D/views"
# First capture the three final traces using response/live/relay-421-fit.md into D.
godot --headless --path "$PWD" --script "$PWD/response/live/relay_stress_421.gd" -- "$D/candidate" "$D/candidate-capture" insert-candidate "$(sha256sum "$D/candidate/421.glb" | cut -d' ' -f1)"
blender -b -t 2 --python-exit-code 1 -P src/audit_insert_421_live.py -- "$D" "$D/live-contact.json"
python src/stage_insert_421.py "$PWD" "$D/candidate/421.glb" "$D/stage"
python "$D/stage/materials/build_library.py" --root "$D/stage" --skip-maps
python "$D/stage/materials/tests/verify_registry.py" --root "$D/stage"
mkdir "$D/empty-tailored"
g++ -std=c++17 -O3 -fPIC -shared portrait/hero/occlusion.cpp -o "$D/occlusion.so"
python portrait/hero/build.py --root "$D/stage" --masters "$PWD/glb" --tailored "$D/empty-tailored" --materials "$D/stage/materials" --lib "$D/occlusion.so" --out "$D/portrait" --jobs 1 421
```

Remaining: verify actual on-body fit and surface grain, real external saddle, dependent distance rebuild if accepted, active guard calibration against the new digest, mixed-material/art review and rendered hardware performance. No game client changes.
