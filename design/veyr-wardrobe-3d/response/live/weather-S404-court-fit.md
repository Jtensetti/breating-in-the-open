# S404 court response — isolated fit

This package adds an opt-in, hash-bound live response for the existing S404
rig. It does not modify the GLB, authored animations, model source, LODs,
materials, portraits or game client.

## Design reading

The concept and plate make the diagonal pale sash, double pearl border and two
square silver-bough coat tails the motion hierarchy. The controller therefore
owns only the existing `silk`, `pearls`, `tail.L`, `edge.L`, `tail.R` and
`edge.R` secondary bones. Body, base panels, sleeves, shoes and locomotion stay
animator-owned. The pearl child naturally lags the sash parent; each two-link
coat tail has its own frequency, giving the sash and tails separate settling
without replacing the authored approach-to-bench performance.

## Guard provenance

`chain-patches/S404.json` already exists on the branch and is bound to the same
rig SHA-256. `import_chain_patch_S404_court.py` consumes its 29 fitted triangle
pairs exactly and writes the local controller document. It does **not**
overwrite or duplicate the original chain-patch path. The tiny point rows in
the local document are finite-value diagnostics only. Exact fitted triangles
are the runtime guard, and the full named-surface Blender BVH audit is the
sampled collision authority.

An impossible control translates the pearl child until an imported fitted
triangle is centred on its paired coat-tail triangle. The exact guard rejected
1/1 introduced contacts and the test restored the original pose. A previous
local trace ambiguously called the 648 non-colliding angular stress samples
“forced negatives”; it was discarded. The published lifecycle uses explicit
`angular_stress_*` counters and a separate asserted collision negative.

## Sampled results

- Rig: `90acda37e6acf44a127ea431a54d36bfaa311e75c6c99dbb3dbe5fa772ec5418`.
- Five authored clips plus a 360-frame crossfade sequence were sampled at 60 Hz:
  129 action, 145 idle, 41 run, 73 turn, 61 walk and 360 crossfade frames,
  totalling 809 paired authored/live poses per scenario.
- Each audit covers 292 moving-vs-moving or moving-vs-other named surface
  pairs: 236,228 pair-poses per scenario.
- Accepted gust, reverse and still traces: zero unsafe authored baselines and
  zero live-introduced intersection frames. The unguarded comparison also
  introduced zero contacts at this accepted amplitude.
- Peak live displacement in gust: sash 0.922 mm, outside pearls 0.960 mm,
  inner pearls 0.890 mm, left tail 1.145 mm and right tail 1.035 mm.
- Action check: sash settled at 60 Hz frame 64, pearl border at 83, and both
  coat tails at 92 using the declared 4 mm terminal envelope.
- The pearl-border centroid travelled 96.768 mm relative to the coat waist.
  Minimum sampled pearl-to-split-tail vertex gap was 40.868 mm; no sampled
  pearl/tail triangle intersections occurred.
- Godot 4.8 lifecycle: 21,629 checks, zero failures. Wet peak response was
  0.324° versus 0.357° dry; frost relative drift was 0.000°; thaw changed the
  response by 0.088°; stale hash, ownership, begin/end, reset and hitch paths
  were exercised.

## Evidence boundary

The montage was manually reviewed: the mask, fluted collar, diagonal sash,
pearl edge and split silver-bough tails remain concept-readable, with no new
visible clip. The response is sub-millimetre, so geometry/BVH evidence—not
image comparison—supports the displacement and contact claims.

These are discrete CPU-skinned samples and exact fitted proxy triangles, not
continuous cloth collision or a force simulation. The montage is a Blender
proxy of captured geometry, not a Godot GPU frame. No hardware performance,
crowd, global live-collision, portrait, material-library or client-integration
claim is made. S404 remains an isolated live-response trial; global quality
status stays unchanged.
