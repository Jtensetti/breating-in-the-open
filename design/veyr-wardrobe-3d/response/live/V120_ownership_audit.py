#!/usr/bin/env python3
"""Exact-byte ownership audit for V120. Read-only; no source mutation."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "design/veyr-wardrobe-3d/src"))
from validate_rig import Glb  # noqa: E402

HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V120_ownership_audit.py V120.glb V120.png output.json")
    glb_path, concept_path, output_path = map(Path, sys.argv[1:])
    glb = Glb(glb_path)
    nodes, meshes, skins = glb.get("nodes"), glb.get("meshes"), glb.get("skins")
    influences: dict[str, int] = defaultdict(int)
    influenced_meshes: dict[str, set[str]] = defaultdict(set)
    for node in nodes:
        if "mesh" not in node or "skin" not in node:
            continue
        mesh_name = node.get("name", meshes[node["mesh"]].get("name", f"mesh-{node['mesh']}"))
        joints = skins[node["skin"]]["joints"]
        for primitive in meshes[node["mesh"]]["primitives"]:
            for joint_row, weight_row in zip(glb.accessor(primitive["attributes"]["JOINTS_0"]), glb.accessor(primitive["attributes"]["WEIGHTS_0"])):
                for local_joint, weight in zip(joint_row, weight_row):
                    if weight > 1e-6:
                        name = nodes[joints[int(local_joint)]].get("name", str(joints[int(local_joint)]))
                        influences[name] += 1
                        influenced_meshes[name].add(mesh_name)

    keyed: dict[str, set[str]] = defaultdict(set)
    clips = []
    for index, animation in enumerate(glb.get("animations")):
        clip = animation.get("name", f"animation-{index}")
        clips.append(clip)
        for channel in animation["channels"]:
            name = nodes[channel["target"]["node"]].get("name")
            if name:
                keyed[name].add(clip)

    joint_names = []
    for skin in skins:
        for node_index in skin["joints"]:
            name = nodes[node_index].get("name", str(node_index))
            if name not in joint_names:
                joint_names.append(name)
    records = [{
        "name": name,
        "weighted_vertex_influences": influences.get(name, 0),
        "weighted_meshes": sorted(influenced_meshes.get(name, set())),
        "keyed_clips": sorted(keyed.get(name, set())),
        "geometry_influencing": influences.get(name, 0) > 0,
        "unkeyed": not keyed.get(name),
    } for name in joint_names]
    safe = [row["name"] for row in records if row["geometry_influencing"] and row["unkeyed"]]
    zero = [row["name"] for row in records if not row["geometry_influencing"]]
    focus = [row for row in records if row["name"] in {"point0.L", "point1.L", "point2.L", "point0.R", "point1.R", "point2.R"}]
    failures = []
    if len(joint_names) != 47: failures.append(f"expected 47 skin joints, found {len(joint_names)}")
    if sum(row["geometry_influencing"] for row in records) != 35: failures.append("expected 35 geometry-influencing joints")
    if clips != ["action_V120_crosswind", "idle-loop", "run-loop", "turn", "walk-loop"]: failures.append(f"unexpected clips: {clips}")
    if safe: failures.append(f"unexpected visible unkeyed joints: {safe}")
    if any(len(row["keyed_clips"]) != 5 for row in records): failures.append("not every skin joint is keyed in all five clips")
    point0 = next((row for row in focus if row["name"] == "point0.L"), None)
    if not point0 or point0["weighted_vertex_influences"] <= 0 or len(point0["keyed_clips"]) != 5:
        failures.append("point0.L does not reproduce the expected visibly weighted animator ownership")
    result = {
        "id": "V120", "source_head": HEAD,
        "glb_sha256": sha256(glb_path), "concept_sha256": sha256(concept_path),
        "joint_count": len(joint_names),
        "geometry_influencing_joint_count": sum(row["geometry_influencing"] for row in records),
        "clips": clips, "safe_unkeyed_geometry_joints": safe, "zero_weight_joints": zero,
        "focus_point_joints": focus, "decision": "no live ownership accepted",
        "required_repair": "Export a dedicated visibly weighted outer-point chain that is unkeyed in every gameplay clip, or separate additive tracks from animator-owned base motion; then rerun the plate action, exact BVH, Godot lifecycle, LOD, portrait, and material checks.",
        "checks": 6 + len(records), "failures": failures, "passed": not failures,
        "scope": "Exact static GLB ownership audit; no model mutation, installed response, live collision, cloth, or performance claim.",
        "joints": records,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("joint_count", "geometry_influencing_joint_count", "safe_unkeyed_geometry_joints", "zero_weight_joints", "checks", "failures", "passed")}, separators=(",", ":")))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
