#!/usr/bin/env python3
"""Audit whether V119 has a legitimate unkeyed secondary-motion chain.

This reads the exact GLB bytes. It does not import, rewrite, or repair the asset.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "design/veyr-wardrobe-3d/src"))
from validate_rig import Glb  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V119_ownership_audit.py V119.glb V119.png output.json")
    glb_path, concept_path, output_path = map(Path, sys.argv[1:])
    glb = Glb(glb_path)
    nodes = glb.get("nodes")
    meshes = glb.get("meshes")
    skins = glb.get("skins")

    influence_count: dict[str, int] = defaultdict(int)
    influenced_meshes: dict[str, set[str]] = defaultdict(set)
    for node in nodes:
        if "mesh" not in node or "skin" not in node:
            continue
        mesh_name = node.get("name", f"mesh-{node['mesh']}")
        joints = skins[node["skin"]]["joints"]
        for primitive in meshes[node["mesh"]]["primitives"]:
            attrs = primitive["attributes"]
            joint_rows = glb.accessor(attrs["JOINTS_0"])
            weight_rows = glb.accessor(attrs["WEIGHTS_0"])
            for joint_row, weight_row in zip(joint_rows, weight_rows):
                for local_joint, weight in zip(joint_row, weight_row):
                    if weight <= 1e-6:
                        continue
                    name = nodes[joints[int(local_joint)]].get("name", str(joints[int(local_joint)]))
                    influence_count[name] += 1
                    influenced_meshes[name].add(mesh_name)

    keyed_clips: dict[str, set[str]] = defaultdict(set)
    clip_names = []
    for index, animation in enumerate(glb.get("animations")):
        clip = animation.get("name", f"animation-{index}")
        clip_names.append(clip)
        for channel in animation["channels"]:
            name = nodes[channel["target"]["node"]].get("name")
            if name:
                keyed_clips[name].add(clip)

    joint_names = []
    for skin in skins:
        for index in skin["joints"]:
            name = nodes[index].get("name", str(index))
            if name not in joint_names:
                joint_names.append(name)

    records = []
    for name in joint_names:
        records.append(
            {
                "name": name,
                "weighted_vertex_influences": influence_count.get(name, 0),
                "weighted_meshes": sorted(influenced_meshes.get(name, set())),
                "keyed_clips": sorted(keyed_clips.get(name, set())),
                "geometry_influencing": influence_count.get(name, 0) > 0,
                "unkeyed": not keyed_clips.get(name),
            }
        )

    safe = [r["name"] for r in records if r["geometry_influencing"] and r["unkeyed"]]
    unweighted = [r["name"] for r in records if not r["geometry_influencing"]]
    expected_unweighted = {"Seat", "ear.L", "ear.R", "GripL", "shoulder.L", "GripR", "shoulder.R", "Sole.L", "Sole.R", "root"}
    failures = []
    if safe:
        failures.append(f"unexpected geometry-influencing unkeyed joints: {safe}")
    if not expected_unweighted.issubset(unweighted):
        failures.append(f"expected zero-weight joints missing: {sorted(expected_unweighted - set(unweighted))}")
    if any(r["unkeyed"] for r in records):
        failures.append("expected the exact export to key all 59 skin joints in every clip")
    if any(len(r["keyed_clips"]) != 5 for r in records):
        failures.append("expected every skin joint to be keyed in all five clips")
    if len(clip_names) != 5:
        failures.append(f"expected five clips, found {len(clip_names)}")

    result = {
        "id": "V119",
        "source_head": "620658874be15ef68cf60dece19c9588baa07e0f",
        "glb_sha256": sha256(glb_path),
        "concept_sha256": sha256(concept_path),
        "joint_count": len(joint_names),
        "geometry_influencing_joint_count": sum(r["geometry_influencing"] for r in records),
        "clips": clip_names,
        "safe_unkeyed_geometry_joints": safe,
        "zero_weight_joints": unweighted,
        "decision": "no live ownership accepted",
        "required_repair": "Author and weight a dedicated visible plait, antenna, or ornament chain; leave it unkeyed in all five clips; preserve all wing hinges and pouch controls; re-export and rerun the plate-specific action, BVH, lifecycle, portrait, distance, and registry checks.",
        "joints": records,
        "checks": 6 + len(records),
        "failures": failures,
        "passed": not failures,
        "scope": "Exact static GLB ownership audit; no model mutation, deformation pass, live-response acceptance, or performance claim.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("id", "joint_count", "geometry_influencing_joint_count", "safe_unkeyed_geometry_joints", "zero_weight_joints", "checks", "failures", "passed")}, separators=(",", ":")))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
