#!/usr/bin/env python3
"""Audit whether the exact V117 GLB has a legitimate live-owned chain."""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "design/veyr-wardrobe-3d/src"))
from validate_rig import Glb  # noqa: E402

HEAD = "620658874be15ef68cf60dece19c9588baa07e0f"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V117_ownership_audit.py V117.glb V117.png output.json")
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
        for index in skin["joints"]:
            name = nodes[index].get("name", str(index))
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
    safe = [r["name"] for r in records if r["geometry_influencing"] and r["unkeyed"]]
    zero = [r["name"] for r in records if not r["geometry_influencing"]]
    expected_clips = {"action_V117_scan", "idle-loop", "run-loop", "turn", "walk-loop"}
    failures = []
    if safe:
        failures.append(f"unexpected geometry-influencing unkeyed joints: {safe}")
    if set(clips) != expected_clips:
        failures.append(f"clip roster changed: {clips}")
    if any(r["unkeyed"] for r in records):
        failures.append("expected all 56 skin joints to be keyed in every clip")
    if len(records) != 56 or sum(r["geometry_influencing"] for r in records) != 44:
        failures.append("joint or weighted-joint count changed")
    result = {
        "id": "V117",
        "source_head": HEAD,
        "glb_sha256": sha256(glb_path),
        "concept_sha256": sha256(concept_path),
        "joint_count": len(records),
        "geometry_influencing_joint_count": sum(r["geometry_influencing"] for r in records),
        "clips": clips,
        "safe_unkeyed_geometry_joints": safe,
        "zero_weight_joints": zero,
        "decision": "no live ownership accepted",
        "required_repair": "Author and visibly weight an unkeyed hair, leaf, or ornament chain; re-export and rerun action, BVH, Godot, distance, portrait, and material checks.",
        "joints": records,
        "checks": 4 + len(records),
        "failures": failures,
        "passed": not failures,
        "scope": "Exact static GLB ownership audit; no model mutation, live-response acceptance, or performance claim.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("joint_count", "geometry_influencing_joint_count", "safe_unkeyed_geometry_joints", "zero_weight_joints", "checks", "failures", "passed")}, separators=(",", ":")))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
