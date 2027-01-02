#!/usr/bin/env python3
"""Fail-closed aggregate verifier for the isolated V118 response trial."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


EXPECTED_HEAD = "620658874be15ef68cf60dece19c9588baa07e0f"
EXPECTED_GLB = "ed6798914af44dd7c76b5416a92cc39a6c564e494a007b065a79313ac91edfcd"
EXPECTED_CONCEPT = "be05830df50c96229650fa5ac22044596806e3f06cacb64b34140b8b2ad8edd3"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V118_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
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

    glb = root / "design/veyr-wardrobe-3d/rigged/V118.glb"
    concept = root / "design/veyr-wardrobe/images/skeld-watch/V118.png"
    ownership = json.loads((evidence / "V118_ownership.json").read_text())
    action = json.loads((evidence / "V118_action.json").read_text())
    lifecycle = json.loads((evidence / "V118_lifecycle.json").read_text())
    visual = json.loads((evidence / "V118_visual.json").read_text())

    check(sha256(glb) == EXPECTED_GLB, "exact rigged GLB hash mismatch")
    check(sha256(concept) == EXPECTED_CONCEPT, "exact concept hash mismatch")
    check(ownership["source_head"] == EXPECTED_HEAD, "ownership source HEAD mismatch")
    check(ownership["glb_sha256"] == EXPECTED_GLB, "ownership GLB hash mismatch")
    check(ownership["concept_sha256"] == EXPECTED_CONCEPT, "ownership concept hash mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit did not execute cleanly")
    check(ownership["joint_count"] == 46, "joint count changed")
    check(ownership["geometry_influencing_joint_count"] == 36, "geometry joint count changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint candidate")
    check(len(ownership["zero_weight_joints"]) == 10, "zero-weight joint count changed")
    check(ownership["decision"] == "no live ownership accepted", "ownership must fail closed")

    check(action["source_head"] == EXPECTED_HEAD, "action source HEAD mismatch")
    check(action["glb_sha256"] == EXPECTED_GLB, "action GLB hash mismatch")
    check(action["clip"] == "action_V118_zip_turn", "wrong plate action")
    check(action["sample_rate_hz"] == 60 and action["sample_count"] == 103, "action sampling changed")
    check(action["named_section_count"] == 40, "named section count changed")
    check(action["moving_vs_all_pair_count"] == 117, "pair count changed")
    check(action["pair_pose_bvh_checks"] == 12051, "pair-pose BVH check count changed")
    check(action["triangle_count"] == 15564, "triangle count changed")
    check(action["critical_intersection_frame_total"] == 0, "point, boot, zip or arm critical contact found")
    check(action["new_contact_pair_count"] == 0, "fail-closed response introduced a contact")
    check(action["zip_tooth_count"] == 43, "zip tooth count changed")
    check(action["zip_max_pitch_delta_from_start_mm"] < 0.001, "zip spacing drift exceeded 0.001 mm")
    check(action["passed"] and not action["failures"], "action audit failed")

    check(lifecycle["sha256"] == EXPECTED_GLB, "Godot source hash mismatch")
    check(lifecycle["checks"] == 111074 and lifecycle["failures"] == 0, "Godot checks changed or failed")
    check(lifecycle["environmental_samples"] == 1500, "environmental sample count changed")
    check(lifecycle["crossfades_exercised"] == 25, "clip crossfade count changed")
    check(lifecycle["unsafe_control_animator_owned_ear_write_detected"], "unsafe negative control was not detected")
    check(lifecycle["live_owned_bones"] == 0, "Godot must not take animator-owned bones")
    check(lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "animator-owned pose was mutated")
    check(lifecycle["decision"] == "no live ownership accepted", "Godot decision must fail closed")

    check(visual["glb_sha256"] == EXPECTED_GLB and visual["same_source"], "visual source mismatch")
    check(not visual["live_pose"], "authored visual was mislabeled as live")
    check(visual["same_camera_authored_failclosed"], "authored/fail-closed camera mismatch")
    check(visual["identical_authored_failclosed_pixels"], "fail-closed no-op visual changed pixels")
    required_images = [
        "V118_concept_comparison.jpg",
        "V118_authored_motion_montage.jpg",
        "neutral-front.jpg",
        "neutral-quarter.jpg",
        "neutral-rear.jpg",
        "turn-front-authored.jpg",
        "turn-front-failclosed.jpg",
        "turn-quarter.jpg",
        "turn-point-boot-close.jpg",
        "turn-zip-close.jpg",
    ]
    for name in required_images:
        path = evidence / name
        check(path.is_file() and path.stat().st_size > 0, f"missing or empty visual: {name}")

    validate_log = (evidence / "V118_validate_rig.log").read_text()
    check("PASS V118" in validate_log and "1 passed, 0 failed" in validate_log, "validate_rig did not pass")
    result = {
        "id": "V118",
        "source_head": EXPECTED_HEAD,
        "glb_sha256": EXPECTED_GLB,
        "concept_sha256": EXPECTED_CONCEPT,
        "checks": checks,
        "failures": failures,
        "passed": not failures,
        "decision": "no live ownership accepted",
        "count_advanced": False,
        "scope": "Reproducible model-specific negative ownership result with exact action geometry and Godot 4.8 no-op lifecycle; not live-response, hardware, continuous-collision, distance, portrait, registry, crowd, global, or performance acceptance.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
