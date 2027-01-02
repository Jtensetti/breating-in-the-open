# V406 · First Voice of the Opera — pinned silk, linen train and white crest

[Original plate](../../../veyr-wardrobe/plates/V406.md) · [Approved close rig](../../rigged/V406.glb) · [Separate material partition candidate](../../production/refinement/V406-wing-material/README.md).

The theatrical Birdfolk woman's asymmetrical copper drape hangs from a rigid sunburst pin; the long sea-blue suspension cloth and spiral embroidery must remain attached above scaled ankles and tail fans. The towering pale crest is part of her faction-readable profile, not hair. This controller adds exactly four secondary chains on the approved source (SHA-256 `34b6e1bc0eed7eab438b1ad17d1190964ca5328c9ed34b0614a1a58a3529e5f0`), without changing the imported animation, feathers of the wing and tail, fixed pin, eyelids, bill, or approved material binding. The separate material trial is not silently adopted.

The [fitted controller](opera_fit_V406.gd) uses the explicit library profiles: shoulder silk/fringe 3°, linen gown/train 1.5°, linen pleat 1.5°, head crest feather 3°. Angles are total bounded additive chain offsets, engineering/artistic calibration rather than physical textile constants. Fifty-two [fitted weighted vertex-pair probes](opera_probes_V406.json) from imported surfaces provide local clearance checks; no full cloth solver or continuous collision claim. The first experimental train response used the incorrect silk profile and introduced a train/ankle contact at run frame 18; the final linen response follows the registered sea-blue fabric and removes this newly introduced pair in all sampled final traces.

| Capture | Copper silk peak | Blue train peak | Spiral trim peak | Crest peak | Newly intersecting named pair/poses |
|---|---:|---:|---:|---:|---:|
| [Wind, wet, frost, thaw](opera-evidence/V406/gust.json) | 45.73 mm | 18.88 mm | 18.55 mm | 8.75 mm | 0 |
| [Reverse wind/carrier, wet, frost, thaw](opera-evidence/V406/reverse.json) | 45.73 mm | 18.94 mm | 18.67 mm | 8.75 mm | 0 |
| [Still control](opera-evidence/V406/still.json) | <0.001 mm | <0.001 mm | <0.001 mm | <0.001 mm | 0 |

Godot 4.8 emitted actual skin matrices, geometry and weights in 809 paired 60 Hz poses (129 final-note, 145 idle, 41 run, 73 turn, 61 walk, 360 crossfade). Independent Blender 5.3.1 BVHs compared all 146 named pairs of four moving sections against each other and the other 35, **354,342 pair/pose comparisons** across the final traces. Five reverse-wind local guard backoffs, zero unsafe baselines. Zero new *named* intersections does not imply zero changes to triangle pairs within the pre-existing train/bodice, train/tail, crest/head, crest/earrings or pin/silk contacts. Those inherited contact regions remain open for visual and topology finishing. Train/ankle stays clear in the final traces. The comparison does not test self-intersections within one skin section or continuous impact between frames.

[Attachment audit](opera-evidence/V406/attachment.json) tests 129 final-note pose pairs per trace: 58 fully pin-weighted cloth vertices and all pin vertices have zero paired movement. The 315 fringe hardware vertices move up to 44.99 mm while their radial shape deviation from a rigid anchor stays <0.001 mm. The tested silk/fringe-to-three-tail-fan vertex/surface gap stays at least 317.22 mm across final traces; that is a sampled gap, not an analytical or continuous collision bound. A chain-metal audio cue would still require actual hardware contacts and audio integration; no clink is invented.

[Lifecycle](opera-evidence/V406/lifecycle.log): 24,501 checks, zero failures, seven deliberate guard rejections of 108 trials, dry chain angle peaks 2.784/1.162/1.168/1.949°, wet 2.198/0.751/0.757/1.705°, frozen relative drift 0°, thaw change 3.654°. Exact hash rejection, pose ownership and reset tested. This is a per-section live result; full character cloth/feather simulation, live wing and tail response, material/weather shader rendering, all distances, hardware and art sign-off remain open. No full live-collision approval is added.

[Same-pose visual proxy](opera-evidence/V406/comparison.jpg), [pose and camera metadata](opera-evidence/V406/pose.json): final-note sample 39, largest sampled silk movement in that action. The actual Godot skinned position/bind capture was repeated including source colours and material constants; all earlier matrix bytes and geometry arrays matched exactly. Reconstructed triangles are rendered in Blender from a common quarter and side camera. The pinned braid of cloth is intact, fringes and train shift subtly without a visible new broad crossing, and the large white wing remains unchanged. The proxy uses reconstructed normals and original vertex dye/metallic/roughness, not Godot weather shading. Faceted fabric and stylized plumage remain unlike the more closely tailored concept.

## Reproduce

From the wardrobe directory, Godot 4.8, Blender 5.3.1, Python/NumPy/SciPy:

```sh
set -eu
D=$(mktemp -d)
L="$PWD/response/live"
godot --headless --path "$PWD" --script "$L/opera_stress_V406.gd" -- "$PWD/rigged" "$D/unguarded" unguarded
OPENBLAS_NUM_THREADS=1 python "$L/fit_opera_probes_V406.py" "$D/unguarded/V406.json" "$D/probes.json"
cmp "$D/probes.json" "$L/opera_probes_V406.json"
for scenario in gust reverse still; do
  godot --headless --path "$PWD" --script "$L/opera_stress_V406.gd" -- "$PWD/rigged" "$D/linen-$scenario" "$scenario"
  OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$L/audit_opera_V406.py" -- "$D/linen-$scenario/V406.json" "$D/$scenario.json"
done
OPENBLAS_NUM_THREADS=1 blender -b -t 2 --python-exit-code 1 -P "$L/audit_opera_attachment_V406.py" -- "$D" "$D/attachment.json"
godot --headless --path "$PWD" --script "$L/test_opera_fit_V406.gd" -- "$PWD/rigged/V406.glb"
OPENBLAS_NUM_THREADS=1 blender -b -t 3 --python-exit-code 1 -P "$L/visual_opera_V406.py" -- "$D/linen-gust/V406.json" "$D/visual"
```
