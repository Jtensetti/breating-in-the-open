#!/usr/bin/env python3
"""Fail-closed aggregate verifier for the isolated V119 response trial."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


EXPECTED_HEAD = "620658874be15ef68cf60dece19c9588baa07e0f"
EXPECTED_GLB = "93ba4e767a4924a0a116f919ce04b02cbcc9ae6e8a47985bd90a17e0b443ae50"
EXPECTED_CONCEPT = "2b3ee0bd0ed357f8633f6128622273be9fdb7332a22d3cee9fd9beebb29d5b9a"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V119_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
    root = Path(sys.argv[1]).resolve()
    evidence = Path(sys.argv[2]).resolve()
    output = Path(sys.argv[3]).resolve()
    failures: list[str] = []
    checks = 0

    def check(condition: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            failures.append(message)

    glb = root / "design/veyr-wardrobe-3d/rigged/V119.glb"
    concept = root / "design/veyr-wardrobe/images/skeld-watch/V119.png"
    ownership = json.loads((evidence / "V119_ownership.json").read_text())
    action = json.loads((evidence / "V119_action.json").read_text())
    lifecycle = json.loads((evidence / "V119_lifecycle.json").read_text())
    visual = json.loads((evidence / "V119_visual_review.json").read_text())

    check(sha256(glb) == EXPECTED_GLB, "exact rigged GLB hash mismatch")
    check(sha256(concept) == EXPECTED_CONCEPT, "exact concept hash mismatch")
    check(ownership["source_head"] == EXPECTED_HEAD, "ownership source HEAD mismatch")
    check(ownership["glb_sha256"] == EXPECTED_GLB, "ownership GLB hash mismatch")
    check(ownership["concept_sha256"] == EXPECTED_CONCEPT, "ownership concept hash mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit did not execute cleanly")
    check(ownership["joint_count"] == 59, "joint count changed")
    check(ownership["geometry_influencing_joint_count"] == 49, "geometry joint count changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint candidate")
    check(len(ownership["zero_weight_joints"]) == 10, "zero-weight joint count changed")
    check(ownership["decision"] == "no live ownership accepted", "ownership must fail closed")

    check(action["source_head"] == EXPECTED_HEAD, "action source HEAD mismatch")
    check(action["glb_sha256"] == EXPECTED_GLB, "action GLB hash mismatch")
    check(action["clip"] == "action_V119_spread_to_tuck", "wrong plate action")
    check(action["sample_rate_hz"] == 60 and action["sample_count"] == 129, "action sampling changed")
    check(action["named_section_count"] == 30, "named section count changed")
    check(action["moving_vs_all_unique_pair_count"] == 225, "pair count changed")
    check(action["pair_pose_checks"] == 29025, "pair-pose check count changed")
    check(action["critical_intersection_frame_total"] == 0, "plait intersected wing root, hinge, or membrane")
    check(action["passed"] and not action["failures"], "action audit failed")

    check(lifecycle["sha256"] == EXPECTED_GLB, "Godot source hash mismatch")
    check(lifecycle["checks"] == 132464 and lifecycle["failures"] == 0, "Godot checks changed or failed")
    check(lifecycle["environmental_samples"] == 1200, "environmental sample count changed")
    check(lifecycle["crossfade_samples"] == 125 and len(lifecycle["crossfades"]) == 5, "crossfade exercise changed")
    check(lifecycle["live_owned_bones"] == 0, "Godot must not take animator-owned bones")
    check(lifecycle["unsafe_animator_owned_takeover_candidates_rejected"] == 49, "unsafe ownership negative control changed")
    check(lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "animator-owned pose was mutated")
    check(lifecycle["decision"] == "no live ownership accepted", "Godot decision must fail closed")

    check(visual["same_source_glb"], "visual source mismatch")
    check(not visual["live_pose"], "authored visual was mislabeled as live")
    required_images = [
        "V119_concept_comparison.jpg",
        "V119_authored_motion_montage.jpg",
    ]
    for name in required_images:
        path = evidence / name
        check(path.is_file() and path.stat().st_size > 0, f"missing or empty visual: {name}")

    result = {
        "id": "V119",
        "source_head": EXPECTED_HEAD,
        "glb_sha256": EXPECTED_GLB,
        "concept_sha256": EXPECTED_CONCEPT,
        "checks": checks,
        "failures": failures,
        "passed": not failures,
        "decision": "no live ownership accepted",
        "count_advanced": False,
        "scope": "Reproducible aggregate verification of a model-specific negative ownership result; not live-response, hardware, continuous-collision, distance, portrait, registry, crowd, or global acceptance.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
