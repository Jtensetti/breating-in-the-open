# Material boundaries for Individual Motion 03

The [42 reviewed partitions](../combined-material-trials/README.md) originally used five-clip rigs. This build carries the same boundaries into the [ten-clip performances](../../../portrait/motion/README.md). Open the resulting 321, 541, 941 or V303 and play `idle-loop`. The eyes catch light separately from the face while the original blink and gaze continue across material slots. The 12 joined sleeve and hand assemblies have separate responses for cloth and skin. Birdfolk have independent plumage, textile and scale profiles. V116 retains the separate hardware and six conservative composite panels.

## Rebuild

From `design/veyr-wardrobe-3d` on the design branch, with Python 3, NumPy, Pillow and Godot 4.8, run the following in one shell.

```bash
set -eu
D=$(mktemp -d)
P="$PWD/production/refinement/motion-materials"
python3 "$P/build.py" "$D/out"
godot --headless --script "$P/verify.gd" -- "$D/out"
godot --headless --script "$PWD/portrait/motion/probe.gd" -- "$D/out/rigged" "$D/out/playback.json"
python3 "$P/compare.py" "$D/out"
cmp "$P/evidence.json" "$D/out/evidence.json"
```

The 42 standalone GLBs in `$D/out/rigged` include the new roughness and metallic coefficients. For the optional overlay, use the generated `$D/out/materials` library and its sibling bindings for this group only. [verify.gd](verify.gd) shows how to bind the loaded scene against its file hash and change the per-instance wet and frozen flags. Keep the 171 other performances unchanged. Keep this trial separate from the active registry, distance cuts and client.

## Evidence

[Per-actor results and hashes](evidence.json) cover 68 source sections partitioned into 159 material surfaces. [build.py](build.py) matches authored triangle corners by exact attribute bytes and preserves their winding. It applies the same vertex map to each shape key. It reopens every output and compares all 94,146 affected triangles including UVs, colors, normals, joints, skin weights and shape displacements. The original binary prefix, animation data, skins, other material slots and node hierarchy stay intact. The added slots cost 91 extra surfaces in total. The retained source buffers add to the file size. Two rebuilds produced the same output digests.

Godot checked 5,228 material conditions including stale-hash rejection and per-slot profiles. It bound 147 surfaces with detail maps and 12 with scalar profiles, leaving 1,587 existing painted or special surfaces alone. The shared cache used 20 materials and ten maps. [compare.py](compare.py) matched all 42 playback records against the original Godot results across 420 clips, 28,454 samples, 252 transitions and 126 loop boundaries.

This is a headless material and animation test. Rendered shading, live garment collision, crowd cost and transitions to other distances remain unverified for these changed hashes. The 941 trial uses the original animated eyes. The separate [optical aperture sculpt](../941-orbits/README.md) would require newly fitted blink shapes.
