#!/usr/bin/env python3
"""Fail-closed aggregate verifier for the isolated V116 response trial."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


EXPECTED_HEAD = "a349a8bae863f961dd6313e99aa0a9bb261db8bf"
EXPECTED_GLB = "cfb8b49639f8970c2deffd26ef7773d96473c2e32b79526d17a28cd048c29d5c"
EXPECTED_CONCEPT = "a37fd286718f1ab7a95bee3256af6bf5bfb5bbe823b873a5eb7b9fcd7ff18a4a"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V116_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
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

    glb = root / "design/veyr-wardrobe-3d/rigged/V116.glb"
    concept = root / "design/veyr-wardrobe/images/skeld-watch/V116.png"
    ownership = json.loads((evidence / "V116_ownership.json").read_text())
    kneel = json.loads((evidence / "V116_kneel.json").read_text())
    lifecycle = json.loads((evidence / "V116_lifecycle.json").read_text())
    visual = json.loads((evidence / "V116_visual.json").read_text())

    check(sha256(glb) == EXPECTED_GLB, "exact rigged GLB hash mismatch")
    check(sha256(concept) == EXPECTED_CONCEPT, "exact concept hash mismatch")
    check(ownership["source_head"] == EXPECTED_HEAD, "ownership source HEAD mismatch")
    check(ownership["glb_sha256"] == EXPECTED_GLB, "ownership GLB hash mismatch")
    check(ownership["concept_sha256"] == EXPECTED_CONCEPT, "ownership concept hash mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit did not execute cleanly")
    check(ownership["joint_count"] == 57, "joint count changed")
    check(ownership["geometry_influencing_joint_count"] == 43, "geometry joint count changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint candidate")
    check(len(ownership["zero_weight_joints"]) == 14, "zero-weight joint count changed")
    check(ownership["decision"] == "no live ownership accepted", "ownership must fail closed")

    check(kneel["source_head"] == EXPECTED_HEAD, "kneel source HEAD mismatch")
    check(kneel["glb_sha256"] == EXPECTED_GLB, "kneel GLB hash mismatch")
    check(kneel["clip"] == "action_V116_kneel", "wrong plate action")
    check(kneel["sample_rate_hz"] == 60 and kneel["sample_count"] == 129, "kneel sampling changed")
    check(kneel["named_section_count"] == 46, "named section count changed")
    check(kneel["moving_vs_all_pair_count"] == 270, "pair count changed")
    check(kneel["pair_pose_checks"] == 34830, "pair-pose check count changed")
    check(kneel["critical_intersection_frame_total"] == 0, "bottom lamella collided with boot")
    check(kneel["passed"] and not kneel["failures"], "kneel audit failed")

    check(lifecycle["sha256"] == EXPECTED_GLB, "Godot source hash mismatch")
    check(lifecycle["checks"] == 105673 and lifecycle["failures"] == 0, "Godot checks changed or failed")
    check(lifecycle["environmental_samples"] == 1200, "environmental sample count changed")
    check(lifecycle["live_owned_bones"] == 0, "Godot must not take animator-owned bones")
    check(lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "animator-owned pose was mutated")
    check(lifecycle["decision"] == "no live ownership accepted", "Godot decision must fail closed")

    check(visual["glb_sha256"] == EXPECTED_GLB and visual["same_source"], "visual source mismatch")
    check(not visual["live_pose"], "authored visual was mislabeled as live")
    required_images = [
        "V116_concept_comparison.jpg",
        "V116_authored_motion_montage.jpg",
        "neutral-front.jpg",
        "neutral-quarter.jpg",
        "neutral-rear.jpg",
        "kneel-front.jpg",
        "kneel-quarter.jpg",
        "kneel-lamella-close.jpg",
    ]
    for name in required_images:
        path = evidence / name
        check(path.is_file() and path.stat().st_size > 0, f"missing or empty visual: {name}")

    result = {
        "id": "V116",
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
