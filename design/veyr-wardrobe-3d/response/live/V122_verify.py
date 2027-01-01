#!/usr/bin/env python3
"""Fail-closed aggregate verifier for the isolated V122 response trial."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"
GLB = "2d23e0691426b4ef7b314fd439b2f82be5ee7cba69eff1b49bdcb863da9e2d08"
CONCEPT = "cef1e8e9f5dbc14f93c871edb828991bb3a02a68dd1d140eb932962c16c1fde1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V122_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
    root, evidence, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
    failures: list[str] = []
    checks = 0

    def check(value: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not value:
            failures.append(message)

    ownership = json.loads((evidence / "V122_ownership.json").read_text())
    action = json.loads((evidence / "V122_action.json").read_text())
    lifecycle = json.loads((evidence / "V122_lifecycle.json").read_text())
    visual = json.loads((evidence / "V122_visual_review.json").read_text())
    check(sha(root / "design/veyr-wardrobe-3d/rigged/V122.glb") == GLB, "exact GLB hash mismatch")
    check(sha(root / "design/veyr-wardrobe/images/skeld-watch/V122.png") == CONCEPT, "concept hash mismatch")
    check(ownership["source_head"] == HEAD and ownership["glb_sha256"] == GLB, "ownership source mismatch")
    check(ownership["concept_sha256"] == CONCEPT, "ownership concept mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit failed")
    check(ownership["joint_count"] == 57 and ownership["geometry_influencing_joint_count"] == 45, "joint inventory changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint")
    check(len(ownership["zero_weight_joints"]) == 12, "zero-weight joint count changed")
    candidate = ownership["candidate_leaf_outer0_L"]
    check(candidate["weighted_vertex_influences"] == 15 and len(candidate["keyed_clips"]) == 5, "leaf_outer0.L evidence changed")
    check(action["source_head"] == HEAD and action["glb_sha256"] == GLB, "action source mismatch")
    check(action["clip"] == "action_V122_step" and action["sample_rate_hz"] == 60 and action["sample_count"] == 129, "action sampling changed")
    check(action["named_section_count"] == 46 and action["evaluated_triangle_count"] == 15746, "action geometry changed")
    check(action["moving_vs_all_unique_pair_count"] == 369 and action["pair_pose_bvh_checks"] == 47601, "BVH coverage changed")
    check(action["critical_intersection_frame_total"] == 0, "vial/suspension intersected coat panels or knees")
    check(action["passed"] and not action["failures"], "action audit failed")
    check(lifecycle["sha256"] == GLB and lifecycle["failures"] == 0, "Godot lifecycle failed")
    check(lifecycle["checks"] == 121851 and lifecycle["environmental_samples"] == 1200, "Godot coverage changed")
    check(lifecycle["crossfade_samples"] == 125 and len(lifecycle["crossfades"]) == 5, "crossfade coverage changed")
    check(lifecycle["live_owned_bones"] == 0 and lifecycle["unsafe_animator_owned_takeover_candidates_rejected"] == 45, "ownership guard changed")
    check(lifecycle["candidate_leaf_outer0_L_rejected"] and lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "candidate guard failed")
    check(visual["same_source_glb"] and not visual["live_pose"], "visual evidence mislabeled")
    for name in ("V122_concept_comparison.jpg", "V122_authored_motion_montage.jpg", "V122_validate_rig.log", "V122_godot_smoke.log"):
        path = evidence / name
        check(path.is_file() and path.stat().st_size > 0, "missing evidence: " + name)
    result = {
        "id": "V122", "source_head": HEAD, "glb_sha256": GLB, "concept_sha256": CONCEPT,
        "checks": checks, "failures": failures, "passed": not failures,
        "decision": "no live ownership accepted", "count_advanced": False,
        "scope": "Reproducible model-specific negative ownership result; not live-response, continuous-collision, hardware, distance, portrait, material registry, crowd, client, or global acceptance.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
