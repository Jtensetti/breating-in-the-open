# 941 · Guardian at the Water's Edge — optical aperture refit

[Atlas and wading brief](../../../veyr-wardrobe/plates/941.md). This woman of the
Cinderweald has amber eyes, branching cheek marks, rope-like hair and a richly
draped Merefolk ensemble. The approved rig remains intact. The close source
had independently overlapping low-poly sclera/iris/pupil spheres; the resulting
jagged intersecting irises were especially conspicuous in front and profile.
The [material-partition candidate](../mixed-tailoring/evidence/941-partition.json)
is the exact intermediate. Rebuild each eye as a continuous curved aperture
conforming to the existing facial profile, with integrated amber iris, dark
pupil, and a small painted catchlight. Preserve head binding, brows, lids,
cheek filaments, antler foliage, mantle, skin, UVs and all five original clips.

[Before/after at matched poses](evidence/matched.jpg). The new eye surface is
cleaner and symmetrical; the front and wading poses no longer show the broken
fragmented central gaze. The eyes are still larger and more alert than the
mature expression of the concept, and profile protrusion, hair layering, lips,
and coarse facial planes need further sculpt and eyelid animation. The face is
still stylized. This is a separate candidate, not promotion, and the original
source and approved distance files are retained.

* [Exact refit](evidence/refit.json): 720 optical triangles replace 69;
  17,347 total close triangles within the 18,000 target. Only the optical
  primitive is replaced; the entire input binary prefix, animation, skin and
  all other primitives are unchanged. Minimum sampled vertex clearance from
  underlying facial skin 0.65 mm.
* [Authored dye boundary check](evidence/boundaries.log): facial skin intersection
  triangle pairs at rest decrease from 13 to zero. Upper and lower lid contacts
  remain, 56 total pairs vs 46 in the source; tessellation changed and raw
  pair count is not penetration depth. These contacts are not claimed removed.
* [Motion check](evidence/motion.json): 227 actual integer frames across five
  Blender-reimported clips including the wading action, exact unchanged other
  triangle sets on all 227 frames, joint matrix delta zero; 7,264 named contact
  pair-poses, no newly contacting sections. [Static checks](evidence/static-rig.json)
  and [Godot 4.8 five-clip playback](evidence/godot-rig.log) passed.
* [Alternate material bindings](evidence/binding-verification.json): rebuilt
  against the new digest in the 42-candidate combined stage; 405 files and
  11,309 Godot checks, zero failures. [Rebuilt portrait](evidence/portrait-manifest.json),
  [packed comparison](evidence/portrait-audit.json), and [Godot playback](evidence/portrait-godot.log)
  pass against the changed model hash. The current portrait is not promoted.

[Source proof](evidence/source-proof.json). Reproduce with
[refit_orbits_941.py](../../../src/refit_orbits_941.py),
[audit_orbits_941.py](../../../src/audit_orbits_941.py),
[check_orbit_boundaries_941.py](../../../src/check_orbit_boundaries_941.py),
[review_orbits_941.py](../../../src/review_orbits_941.py), and
[stage_orbits_941.py](../../../src/stage_orbits_941.py). The source is the prior
partition GLB, not the original rig. The stage script extends the combined trial,
rebuilds the binding hash, and leaves dependent LODs withheld in the isolated
trial. Use the same materials and portrait verification steps. No client,
active registry, accepted rig or renderer changes.
