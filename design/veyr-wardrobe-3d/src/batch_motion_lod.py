"""Run from the wardrobe directory with Python 3 and a Godot 4.8 binary.

python3 src/batch_motion_lod.py --smoke /tmp/scene-out
python3 src/batch_motion_lod.py /tmp/device-out --godot /path/to/godot

Use a fresh output directory and keep all 27 rendered windows focused.
Each process uses the original preview's camera and measurement routine.
The JSON summary lists membership of each measured crowd. A frame time
is shared by 24 actors and cannot be attributed to an individual actor.
"""
import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--godot", default="godot")
parser.add_argument("--wardrobe", type=Path, default=Path.cwd())
parser.add_argument("--motion", type=Path)
parser.add_argument("--smoke", action="store_true", help="Validate placements and visibility only")
args = parser.parse_args()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
root = args.wardrobe.resolve()
motion = (args.motion or root / "portrait/motion").resolve()
script = Path(__file__).resolve().with_suffix(".gd")
cmd = [args.godot] + (["--headless"] if args.smoke else [])
cmd += ["--resolution", "1280x720", "--script", str(script), "--", str(root), str(motion)]
if args.smoke:
    subprocess.run(cmd + ["--smoke", str(out / "batch-smoke.json")], check=True)
    raise SystemExit(0)

membership = {key: [[], [], []] for key in json.loads((motion / "build.json").read_text())}
settings = None
for index in range(27):
    path = out / f"crowd-{index:02}.json"
    subprocess.run(cmd + ["--benchmark", str(path), str(index)], check=True)
    data = json.loads(path.read_text())
    actual = {k: data[k] for k in ("engine", "os", "cpu", "gpu", "driver", "renderer",
                                      "resolution_px", "vsync", "msaa_3d", "render_scale")}
    if settings is not None and actual != settings:
        raise SystemExit(f"Device settings changed at {path.name}")
    settings = actual
    if data["frame_interval_ms"]["samples"] != 300 or len(data["actors"]) != 24:
        raise SystemExit(f"Incomplete capture {path.name}")
    for actor in data["actors"]:
        membership[actor["id"]][actor["tier"]].append(path.name)
if len(membership) != 213 or any(not group for rows in membership.values() for group in rows):
    raise SystemExit("Missing actor or distance")
(out / "coverage.json").write_text(json.dumps({
    "device": settings, "distance_m": [10, 40, 120], "mixed_crowds": 27,
    "memberships": membership}, indent=2) + "\n")
