"""Collect retained V115 run evidence and bind it to exact read-only inputs."""
from pathlib import Path
import hashlib, json, shutil, sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
WORK = Path(sys.argv[1])
OUT = BASE / "V115-evidence"
OUT.mkdir(parents=True, exist_ok=True)

copies = {
    WORK / "audit-gust.json": "V115_audit_gust.json",
    WORK / "audit-reverse.json": "V115_audit_reverse.json",
    WORK / "audit-still.json": "V115_audit_still.json",
    WORK / "audit-unguarded.json": "V115_audit_unguarded.json",
    WORK / "lifecycle.json": "V115_lifecycle.json",
    WORK / "action.json": "V115_action.json",
    WORK / "comparison" / "V115_authored_live_montage.jpg": "V115_authored_live_montage.jpg",
    WORK / "comparison" / "V115_concept_comparison.jpg": "V115_concept_comparison.jpg",
    WORK / "comparison" / "V115_visual_review.json": "V115_visual_review.json",
    WORK / "visual" / "V115_visual_pose.json": "V115_visual_pose.json",
}
for path in (WORK / "visual").glob("*.jpg"):
    copies[path] = "V115_" + path.name.lower().replace("-", "_")
for source, name in copies.items():
    if not source.is_file():
        raise FileNotFoundError(source)
    shutil.copyfile(source, OUT / name)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

input_names = [
    "design/veyr-wardrobe-3d/rigged/V115.glb",
    "design/veyr-wardrobe-3d/src/v115.py",
    "design/veyr-wardrobe/plates/V115.md",
    "design/veyr-wardrobe/images/skeld-watch/V115.png",
    "design/veyr-wardrobe-3d/production/poses/V115.json",
    "design/veyr-wardrobe-3d/production/poses/V115.png",
    "design/veyr-wardrobe-3d/materials/profiles.json",
    "design/veyr-wardrobe-3d/response/live/wardrobe_live_layer.gd",
]
inputs = {}
for name in input_names:
    path = ROOT / name
    inputs[name] = {"bytes": path.stat().st_size, "sha256": sha(path)}
(OUT / "V115_source_proof.json").write_text(json.dumps({
    "id": "V115",
    "source_branch": "design/veyr-kit-1.5.1",
    "source_head": "a349a8bae863f961dd6313e99aa0a9bb261db8bf",
    "inputs": inputs,
    "tools": {"blender": "4.3.2", "godot": "4.8.stable.official.6b1d9928d"},
    "preservation": "All listed inputs were read only. No source model, rig, material, LOD, portrait, production status, registry, client, shared helper, Git branch, commit or remote was changed."
}, indent=2) + "\n")

lifecycle = json.loads((OUT / "V115_lifecycle.json").read_text())
(OUT / "V115_rejected_candidates.json").write_text(json.dumps({
    "id": "V115",
    "candidate_space": "Each owned ear tip, local X/Y/Z, -90 through +90 degrees in 15-degree increments excluding zero, at the retained drive pose.",
    "tested": lifecycle["forced_guard_cases"],
    "rejected": lifecycle["forced_guard_rejections"],
    "candidates": lifecycle["rejected_candidates"],
    "note": "These are deliberately retained fail-closed negative controls. The accepted runtime limit remains 0.35 degrees per distal ear tip; no rejected pose was kept."
}, indent=2) + "\n")

(OUT / "V115_commands.txt").write_text("""# Working directory: repository root at a349a8bae863f961dd6313e99aa0a9bb261db8bf
# Exact command templates used for the retained V115 package.

/usr/local/bin/godot --headless --path . --script design/veyr-wardrobe-3d/response/live/V115_weather_stress.gd -- design/veyr-wardrobe-3d/rigged/V115.glb /tmp/V115-run48/SCENARIO SCENARIO
/usr/bin/blender -b --python design/veyr-wardrobe-3d/response/live/V115_audit_weather.py -- /tmp/V115-run48/SCENARIO.json /tmp/V115-run48/audit-SCENARIO.json
/usr/local/bin/godot --headless --path . --script design/veyr-wardrobe-3d/response/live/V115_test_lifecycle.gd -- design/veyr-wardrobe-3d/rigged/V115.glb design/veyr-wardrobe-3d/response/live/V115-evidence/V115_lifecycle.json
/usr/bin/blender -b --python design/veyr-wardrobe-3d/response/live/V115_measure_action.py -- /tmp/V115-run48/gust.json design/veyr-wardrobe-3d/production/poses/V115.json design/veyr-wardrobe-3d/response/live/V115-evidence/V115_action.json
/usr/bin/blender -b --python design/veyr-wardrobe-3d/response/live/V115_visual.py -- /tmp/V115-run48/gust.json /tmp/V115-run48/visual
python3 design/veyr-wardrobe-3d/response/live/V115_make_comparison.py /tmp/V115-run48/visual design/veyr-wardrobe/images/skeld-watch/V115.png /tmp/V115-run48/comparison
python3 design/veyr-wardrobe-3d/response/live/V115_verify.py
""")
print(f"packaged {len(copies)} copied artifacts in {OUT}")
