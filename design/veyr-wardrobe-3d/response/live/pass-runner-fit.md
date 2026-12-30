# Pass Runner 111 · braid and flap trial

A [two-point guard](pass_runner_guard.gd) limits the existing 3° additive braid
response on the GLB with SHA-256
`d7bd39acd164f85bbda4b3b41831ae5981c176d2142a388aa7b48024f30022b6`.
The original [unguarded reference](mesh3.json) stays in place. The
[guarded result](guarded3.json) is a separate, opt-in trial.

The top flap is rigid on `pack`. I measured its upper bend near height
1.4552 m and depth −0.2749 m, with a farthest rear point at −0.28397 m.
Braid vertices 237 and 103 approach those two areas. The guard follows their
two-bone skin weights and transforms them back to the pack's rest coordinates.
A sloping depth limit with a flat stop protects the lip. The lower probe
stays behind −0.2842 m. The existing layer reduces a proposed bend if either
test fails. Probe margins measure distance along the depth axis to these
limits. They do not measure triangle separation.

Create a new guard per skeleton, retain the guard alongside the layer and
call `guard.install(layer, rig, FileAccess.get_sha256(glb_path))` once before
the first pose. Check the return value. Use the same rig for the layer and
the guard. This replaces the calibration registration for the four braid
bones. Continue to follow the [pose ownership rules](README.md).

## Measured result

Godot 4.8 sampled all five clips at 30 Hz after 45 settling frames per case.
Blender 5.3.1 checked the braid against the top flap, pack, harness and both
ears on every sampled frame. The unguarded run reproduced the recorded
3° report byte for byte. All 227 no-wind captures were identical between
runs, as were the five non-braid meshes in every capture.

| Air at 8 m/s | Original crossings in 227 poses | Guarded crossings | Frames with backoff | Peak braid displacement |
| --- | ---: | ---: | ---: | ---: |
| East | 6 | 0 | 5 | 13.125 mm |
| West | 0 | 0 | 0 | 13.274 mm |
| North | 0 | 0 | 0 | 13.942 mm |
| South | 12 | 0 | 10 | 13.901 mm |
| Updraft | 0 | 0 | 3 | 8.589 mm |

At least one braid vertex moved by more than 0.1 mm from the corresponding
no-wind sample in 1,134 of 1,135 windy poses. The remaining pose moved by
0.086 mm. The first joint moved by more than 0.1° in 1,003 windy poses.
The guard backed off 18 times. Spring recovery can affect subsequent frames.
No guarded sample reported an unsafe authored pose. The five selected pairs
had zero intersections in 6,810 tests, including no wind.

## Repeat the comparison

Run from the 3D wardrobe directory. The first audit must return 1 and match
the existing negative control. The second must return 0.

```sh
set -eu
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
base="$PWD/response/live"
godot --headless --script "$base/capture_live_111.gd" -- "$PWD/rigged/111.glb" "$scratch/control" 3
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P "$base/audit_live_111.py" -- "$scratch/control" "$scratch/control.json" && exit 1 || test "$?" -eq 1
cmp "$scratch/control.json" "$base/mesh3.json"
godot --headless --script "$base/capture_guarded_111.gd" -- "$PWD/rigged/111.glb" "$scratch/guarded" 3
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P "$base/audit_live_111.py" -- "$scratch/guarded" "$scratch/guarded.json"
cmp "$scratch/guarded.json" "$base/guarded3.json"
# Count braid displacements above 0.1 mm, then show minimum and maximum.
python3 - "$scratch" <<'END'
import json, math, struct, sys
from pathlib import Path
root = Path(sys.argv[1])
read = lambda name: json.loads((root / name / "manifest.json").read_text())
trial, control = read("guarded"), read("control")
assert trial["parts"] == control["parts"]
size = 12 * sum(p["vertices"] for p in trial["parts"].values())
end = 12 * trial["parts"]["Silver braid"]["vertices"]
still, movement = {}, {}
with (root/"guarded/poses.f32").open("rb") as a, (root/"control/poses.f32").open("rb") as b:
    for row, other in zip(trial["pose_records"], control["pose_records"]):
        assert all(row[k] == other[k] for k in ("clip", "wind", "frame"))
        key, air = (row["clip"], row["frame"]), row["wind"]
        x, y = a.read(size), b.read(size)
        assert len(x) == len(y) == size and x[end:] == y[end:]
        if air == "base":
            assert x == y
            still[key] = x[:end]
        else:
            points = zip(struct.iter_unpack("<fff", x[:end]), struct.iter_unpack("<fff", still[key]))
            movement.setdefault(air, []).append(1000 * max(math.dist(p, q) for p, q in points))
assert len(still) == 227 and len(movement) == 5
for air, mm in movement.items():
    assert len(mm) == 227 and min(mm) > 0
    print(air, sum(v > 0.1 for v in mm), round(min(mm), 3), round(max(mm), 3))
END
```

This is a numerical fit for one asset and these steady winds. It leaves the
GLB and client untouched. The test does not certify continuous clearance,
gusts, transitions, other directions, actor velocity, wet or frozen poses,
other contact pairs, rendered appearance or runtime cost.
