#!/usr/bin/env python3
"""Audit whether the exact V122 export has a legitimate live-owned chain."""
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
        raise SystemExit("usage: V122_ownership_audit.py V122.glb V122.png output.json")
    glb_path, concept_path, output_path = map(Path, sys.argv[1:])
    glb = Glb(glb_path)
    nodes, meshes, skins = glb.get("nodes"), glb.get("meshes"), glb.get("skins")
    influences: dict[str, int] = defaultdict(int)
    influenced_meshes: dict[str, set[str]] = defaultdict(set)
    for node in nodes:
        if "mesh" not in node or "skin" not in node:
            continue
        mesh_name = node.get("name", f"mesh-{node['mesh']}")
        joints = skins[node["skin"]]["joints"]
        for primitive in meshes[node["mesh"]]["primitives"]:
            attrs = primitive["attributes"]
            for joint_row, weight_row in zip(glb.accessor(attrs["JOINTS_0"]), glb.accessor(attrs["WEIGHTS_0"])):
                for local_joint, weight in zip(joint_row, weight_row):
                    if weight <= 1e-6:
                        continue
                    name = nodes[joints[int(local_joint)]].get("name", str(joints[int(local_joint)]))
                    influences[name] += 1
                    influenced_meshes[name].add(mesh_name)

    keyed: dict[str, set[str]] = defaultdict(set)
    clips: list[str] = []
    for index, animation in enumerate(glb.get("animations")):
        clip = animation.get("name", f"animation-{index}")
        clips.append(clip)
        for channel in animation["channels"]:
            name = nodes[channel["target"]["node"]].get("name")
            if name:
                keyed[name].add(clip)

    joint_names: list[str] = []
    for skin in skins:
        for index in skin["joints"]:
            name = nodes[index].get("name", str(index))
            if name not in joint_names:
                joint_names.append(name)
    rows = [
        {
            "name": name,
            "weighted_vertex_influences": influences.get(name, 0),
            "weighted_meshes": sorted(influenced_meshes.get(name, set())),
            "keyed_clips": sorted(keyed.get(name, set())),
            "geometry_influencing": influences.get(name, 0) > 0,
            "unkeyed": not keyed.get(name),
        }
        for name in joint_names
    ]
    safe = [row["name"] for row in rows if row["geometry_influencing"] and row["unkeyed"]]
    zero = [row["name"] for row in rows if not row["geometry_influencing"]]
    failures: list[str] = []
    if len(joint_names) != 57:
        failures.append(f"expected 57 skin joints, found {len(joint_names)}")
    if sum(row["geometry_influencing"] for row in rows) != 45:
        failures.append("expected 45 geometry-influencing joints")
    if safe:
        failures.append(f"unexpected visible unkeyed joints: {safe}")
    if any(len(row["keyed_clips"]) != 5 for row in rows):
        failures.append("expected every skin joint to be keyed in all five clips")
    if clips != ["action_V122_step", "idle-loop", "run-loop", "turn", "walk-loop"]:
        failures.append(f"unexpected clips: {clips}")
    candidate = next((row for row in rows if row["name"] == "leaf_outer0.L"), None)
    if not candidate or not candidate["geometry_influencing"] or len(candidate["keyed_clips"]) != 5:
        failures.append("leaf_outer0.L candidate ownership evidence changed")

    result = {
        "id": "V122",
        "source_head": HEAD,
        "glb_sha256": sha256(glb_path),
        "concept_sha256": sha256(concept_path),
        "joint_count": len(joint_names),
        "geometry_influencing_joint_count": sum(row["geometry_influencing"] for row in rows),
        "clips": clips,
        "safe_unkeyed_geometry_joints": safe,
        "zero_weight_joints": zero,
        "candidate_leaf_outer0_L": candidate,
        "decision": "no live ownership accepted",
        "required_repair": "Author and visibly weight a dedicated vial, coat-panel, hair, leaf, or ornament chain; leave it unkeyed in all five clips; preserve the authored high-step action; then re-export and rerun action, BVH, Godot, distance, portrait, and registry checks.",
        "joints": rows,
        "checks": 6 + len(rows),
        "failures": failures,
        "passed": not failures,
        "scope": "Exact static GLB ownership audit; no model mutation, deformation pass, live-response acceptance, or performance claim.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("joint_count", "geometry_influencing_joint_count", "safe_unkeyed_geometry_joints", "zero_weight_joints", "checks", "failures", "passed")}, separators=(",", ":")))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
