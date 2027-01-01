#!/usr/bin/env python3
"""Audit V121 skin ownership directly from the exact GLB bytes."""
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
        raise SystemExit("usage: V121_ownership_audit.py V121.glb V121.png output.json")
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
            for joint_row, weight_row in zip(
                glb.accessor(primitive["attributes"]["JOINTS_0"]),
                glb.accessor(primitive["attributes"]["WEIGHTS_0"]),
            ):
                for local_joint, weight in zip(joint_row, weight_row):
                    if weight <= 1e-6:
                        continue
                    name = nodes[joints[int(local_joint)]].get("name", str(joints[int(local_joint)]))
                    influences[name] += 1
                    influenced_meshes[name].add(mesh_name)

    keyed: dict[str, set[str]] = defaultdict(set)
    clip_names: list[str] = []
    for index, animation in enumerate(glb.get("animations")):
        clip = animation.get("name", f"animation-{index}")
        clip_names.append(clip)
        for channel in animation["channels"]:
            name = nodes[channel["target"]["node"]].get("name")
            if name:
                keyed[name].add(clip)

    joint_names: list[str] = []
    for skin in skins:
        for node_index in skin["joints"]:
            name = nodes[node_index].get("name", str(node_index))
            if name not in joint_names:
                joint_names.append(name)
    records = [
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
    safe = [row["name"] for row in records if row["geometry_influencing"] and row["unkeyed"]]
    zero = [row["name"] for row in records if not row["geometry_influencing"]]
    expected_zero = {
        "root", "Seat", "Gaze", "shoulder.L", "GripL", "shoulder.R", "GripR",
        "PocketMouth", "Sole.L", "toe.L", "Sole.R", "toe.R",
    }
    failures: list[str] = []
    if len(joint_names) != 34:
        failures.append(f"expected 34 skin joints, found {len(joint_names)}")
    if len([r for r in records if r["geometry_influencing"]]) != 22:
        failures.append("expected 22 geometry-influencing joints")
    if safe:
        failures.append(f"unexpected visible unkeyed joints: {safe}")
    if set(zero) != expected_zero:
        failures.append(f"zero-weight joint set changed: {zero}")
    if any(len(row["keyed_clips"]) != 5 for row in records):
        failures.append("every skin joint must be keyed in all five exact-source clips")
    if set(clip_names) != {"action_V121_switch_lead", "idle-loop", "run-loop", "turn", "walk-loop"}:
        failures.append(f"unexpected clip inventory: {clip_names}")

    result = {
        "id": "V121",
        "source_head": HEAD,
        "glb_sha256": sha256(glb_path),
        "concept_sha256": sha256(concept_path),
        "joint_count": len(joint_names),
        "geometry_influencing_joint_count": sum(r["geometry_influencing"] for r in records),
        "clips": clip_names,
        "safe_unkeyed_geometry_joints": safe,
        "zero_weight_joints": zero,
        "decision": "no live ownership accepted",
        "required_repair": "Author and visibly weight a dedicated unkeyed cable, cowl edge, or pocket ornament chain; preserve mask, mechanical arm and lead-switch action; re-export and rerun all exact-source checks.",
        "joints": records,
        "checks": 6 + len(records),
        "failures": failures,
        "passed": not failures,
        "scope": "Exact static GLB ownership audit; no model mutation, live-response acceptance, continuous collision, or performance claim.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("joint_count", "geometry_influencing_joint_count", "safe_unkeyed_geometry_joints", "zero_weight_joints", "checks", "failures", "passed")}, separators=(",", ":")))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
