#!/usr/bin/env python3
"""Aggregate fail-closed verifier for the isolated V117 package."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HEAD = "620658874be15ef68cf60dece19c9588baa07e0f"
GLB = "dcd7ab47647b955d1d64ca6f0e1a5ab2e530e46abd08d3c53cfabf06581f3e81"
CONCEPT = "24665dd38548499d8e22ccf3520faa2ce82db8f113f32704713f78072ae8f513"


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V117_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
    root, evidence, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
    failures: list[str] = []
    checks = 0

    def check(value: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not value:
            failures.append(message)

    check(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() == HEAD, "repository HEAD mismatch")
    glb = root / "design/veyr-wardrobe-3d/rigged/V117.glb"
    concept = root / "design/veyr-wardrobe/images/skeld-watch/V117.png"
    check(sha256(glb) == GLB, "exact rigged GLB hash mismatch")
    check(sha256(concept) == CONCEPT, "exact concept hash mismatch")

    ownership = json.loads((evidence / "V117_ownership.json").read_text())
    scan = json.loads((evidence / "V117_scan.json").read_text())
    lifecycle = json.loads((evidence / "V117_lifecycle.json").read_text())
    visual = json.loads((evidence / "V117_visual.json").read_text())
    review = json.loads((evidence / "V117_visual_review.json").read_text())

    check(ownership["source_head"] == HEAD and ownership["glb_sha256"] == GLB and ownership["concept_sha256"] == CONCEPT, "ownership binding mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit failed")
    check(ownership["joint_count"] == 56 and ownership["geometry_influencing_joint_count"] == 44, "ownership counts changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint")
    check(len(ownership["zero_weight_joints"]) == 12, "zero-weight joint count changed")
    check(all(len(row["keyed_clips"]) == 5 for row in ownership["joints"]), "a skin joint is not keyed in all five clips")
    check(ownership["decision"] == "no live ownership accepted", "ownership must fail closed")

    check(scan["source_head"] == HEAD and scan["glb_sha256"] == GLB, "scan binding mismatch")
    check(scan["clip"] == "action_V117_scan" and scan["sample_rate_hz"] == 60 and scan["sample_count"] == 129, "scan sampling changed")
    check(scan["named_section_count"] == 41 and scan["named_pair_count"] == 495, "named-section audit scope changed")
    check(scan["named_pair_pose_checks"] == 63855 and scan["bark_section_pose_checks"] == 1419, "scan check counts changed")
    check(scan["authored_contact_pair_count"] == 47, "authored contact inventory changed")
    check(scan["bark_intersection_frame_total"] == 0, "documented bark fixture intersects critical geometry")
    check(scan["negative_control"]["detected"] and scan["negative_control"]["intersection_frame_total"] == 113, "unsafe shifted-bark control was not detected")
    tip_range = scan["ranges"]["antler_tip_to_head_hair_gap_m"]
    check(tip_range[0] > 0.0 and tip_range[1] >= tip_range[0], "antler-tip clearance is not positive and finite")
    check(scan["passed"] and not scan["failures"], "scan audit failed")

    check(lifecycle["sha256"] == GLB, "Godot source hash mismatch")
    check(lifecycle["checks"] == 237674 and lifecycle["failures"] == 0, "Godot checks changed or failed")
    check(lifecycle["environmental_samples"] == 2640 and lifecycle["crossfade_samples"] == 1440, "Godot environment/crossfade sample counts changed")
    check(lifecycle["live_owned_bones"] == 0 and lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "Godot mutated animator-owned geometry")
    check(lifecycle["decision"] == "no live ownership accepted", "Godot decision must fail closed")

    check(visual["glb_sha256"] == GLB and visual["same_source"] and not visual["live_pose"], "visual source or label mismatch")
    check(not review["live_pose"] and len(review["review"]) == 3, "visual review label or findings changed")
    for name in (
        "V117_concept_comparison.jpg", "V117_authored_motion_montage.jpg",
        "rest-front.jpg", "rest-quarter.jpg", "rest-rear.jpg",
        "scan-front.jpg", "scan-quarter.jpg", "scan-bracer-antler-close.jpg",
    ):
        path = evidence / name
        check(path.is_file() and 0 < path.stat().st_size < 1_000_000, f"missing, empty, or oversized visual: {name}")
    for name, token in (("V117_validate_rig.log", "1 passed, 0 failed"), ("V117_rig_smoke.log", "Checked 1 files. Failures: 0")):
        check(token in (evidence / name).read_text(), f"required tool log did not pass: {name}")

    result = {
        "id": "V117", "source_head": HEAD, "glb_sha256": GLB, "concept_sha256": CONCEPT,
        "checks": checks, "failures": failures, "passed": not failures,
        "decision": "no live ownership accepted", "count_advanced": False,
        "scope": "Reproducible exact-source negative ownership result; not live-response, hardware, continuous-collision, distance, portrait, registry, crowd, source-repair, or global acceptance.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
