#!/usr/bin/env python3
"""Aggregate verifier for the isolated fail-closed V121 audit package."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


HEAD = "4f632245ca5c8b34b76c283f2a8523125fcec7a1"
GLB = "f9f1c9f839a1cc9fcae50c0e43916c383847135e501c69ac4e0ba272371d5d37"
CONCEPT = "969015bc48962fb3251aab1745bf38a45611268635d33d600ba3b4e9b3344621"


def sha(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit("usage: V121_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
    root, evidence, output = map(lambda value: Path(value).resolve(), sys.argv[1:])
    failures: list[str] = []
    checks = 0

    def check(value: bool, message: str) -> None:
        nonlocal checks
        checks += 1
        if not value:
            failures.append(message)

    glb = root / "design/veyr-wardrobe-3d/rigged/V121.glb"
    concept = root / "design/veyr-wardrobe/images/skeld-watch/V121.png"
    ownership = json.loads((evidence / "V121_ownership.json").read_text())
    action = json.loads((evidence / "V121_action.json").read_text())
    lifecycle = json.loads((evidence / "V121_lifecycle.json").read_text())
    visual = json.loads((evidence / "V121_visual_review.json").read_text())

    actual_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    check(actual_head == HEAD, "worktree HEAD changed")
    check(sha(glb) == GLB, "exact rigged GLB hash mismatch")
    check(sha(concept) == CONCEPT, "exact concept hash mismatch")

    check(ownership["source_head"] == HEAD, "ownership source HEAD mismatch")
    check(ownership["glb_sha256"] == GLB, "ownership GLB hash mismatch")
    check(ownership["concept_sha256"] == CONCEPT, "ownership concept hash mismatch")
    check(ownership["passed"] and not ownership["failures"], "ownership audit did not execute cleanly")
    check(ownership["joint_count"] == 34, "joint count changed")
    check(ownership["geometry_influencing_joint_count"] == 22, "geometry joint count changed")
    check(ownership["safe_unkeyed_geometry_joints"] == [], "unexpected live-owned joint")
    check(ownership["zero_weight_joints"] == ["root", "Seat", "Gaze", "shoulder.L", "GripL", "shoulder.R", "GripR", "PocketMouth", "Sole.L", "toe.L", "Sole.R", "toe.R"], "zero-weight set changed")
    check(ownership["decision"] == "no live ownership accepted", "ownership must fail closed")
    rows = {row["name"]: row for row in ownership["joints"]}
    check(rows["lead"]["geometry_influencing"], "lead no longer visibly weighted")
    check(rows["lead"]["weighted_vertex_influences"] == 116, "lead influence count changed")
    check(rows["lead"]["weighted_meshes"] == ["Lead coil"], "lead mesh ownership changed")
    check(set(rows["lead"]["keyed_clips"]) == set(ownership["clips"]), "lead is not animator-owned in all clips")
    check(all(set(row["keyed_clips"]) == set(ownership["clips"]) for row in ownership["joints"]), "not all joints are keyed in all clips")

    check(action["source_head"] == HEAD and action["glb_sha256"] == GLB, "action source binding mismatch")
    check(action["clip"] == "action_V121_switch_lead", "wrong plate action")
    check(action["sample_rate_hz"] == 60 and action["sample_count"] == 103, "action sampling changed")
    check(action["named_section_count"] == 32 and action["triangle_count"] == 16993, "action geometry inventory changed")
    check(action["moving_vs_all_unique_pair_count"] == 265, "moving pair count changed")
    check(action["pair_pose_bvh_checks"] == 27295, "pair-pose BVH check count changed")
    check(action["authored_contact_pair_count"] == 20, "authored contact inventory changed")
    check(action["authored_contact_frames"].get("Left digits / Left open upper pocket") == 2, "pocket reach contact changed")
    check(action["critical_intersection_frame_total"] == 0, "mechanical arm intersects cable")
    for pair in ["Elbow pivot / Lead coil", "Left forearm / Lead coil", "Left digits / Lead coil", "Left palm / Lead coil"]:
        check(action["critical_clearance"][pair]["intersection_frames"] == 0, f"cable intersection: {pair}")
    check(action["critical_clearance"]["Left digits / Left open upper pocket"]["intersection_frames"] == 2, "intended digit/pocket contact changed")
    check(action["critical_clearance"]["Sight strip / Cowl"]["minimum_surface_gap_mm"] > 90.0, "cowl blocks sight strip")
    check(29.9 < action["gaze_direction_excursion_degrees"][1] < 30.1, "gaze tracking excursion changed")
    check(action["gaze_max_sample_step_degrees"] < 0.45, "gaze tracking has a sampled discontinuity")
    check(action["gaze_marker_position_span_mm"] > 60.0, "gaze marker did not track the passing target")
    check(action["negative_control"]["detected"] and action["negative_control"]["intersection_trials"] > 0, "BVH sensitivity control failed")
    check(action["passed"] and not action["failures"], "action audit failed")

    check(lifecycle["sha256"] == GLB, "Godot source hash mismatch")
    check(lifecycle["checks"] == 74684 and lifecycle["failures"] == 0, "Godot assertions changed or failed")
    check(lifecycle["environmental_samples"] == 1500, "environmental sample count changed")
    check(lifecycle["crossfade_samples"] == 125 and len(lifecycle["crossfades"]) == 5, "crossfade coverage changed")
    check(lifecycle["unsafe_control_animator_owned_lead_write_detected"], "unsafe lead-write control was not detected")
    check(lifecycle["live_owned_bones"] == 0, "Godot took animator-owned bones")
    check(lifecycle["max_animator_owned_pose_mutation_m"] == 0.0, "animator-owned pose was mutated")
    check(lifecycle["decision"] == "no live ownership accepted", "Godot decision must fail closed")

    check(visual["inputs"]["concept"]["sha256"] == CONCEPT, "visual concept source mismatch")
    check(not visual["live_pose"] and visual["same_source_glb"], "visual mislabeled authored motion as live")
    for name in ["V121_concept_comparison.jpg", "V121_authored_failclosed_montage.jpg"]:
        check((evidence / name).is_file() and (evidence / name).stat().st_size > 0, f"missing visual {name}")

    validate_log = (evidence / "V121_validate_rig.log").read_text()
    smoke_log = (evidence / "V121_rig_smoke.log").read_text()
    godot_log = (evidence / "V121_godot.log").read_text()
    check("PASS V121" in validate_log and "1 passed, 0 failed" in validate_log, "validate_rig did not pass")
    check("34 bones" in smoke_log and "32 meshes" in smoke_log and "Failures: 0" in smoke_log, "isolated Godot rig smoke did not pass")
    check("Godot Engine v4.8" in smoke_log and "Godot Engine v4.8" in godot_log, "tests did not use Godot 4.8")
    check((root / "design/veyr-wardrobe-3d/response/live/V121_no_safe_live_chain.md").is_file(), "missing English report")

    for path in evidence.rglob("*"):
        if path.is_file():
            check(path.name.startswith("V121"), f"non-V121 evidence file: {path.name}")

    result = {
        "id": "V121",
        "source_head": HEAD,
        "glb_sha256": GLB,
        "concept_sha256": CONCEPT,
        "checks": checks,
        "failures": failures,
        "passed": not failures,
        "decision": "no live ownership accepted",
        "count_advanced": False,
        "scope": "Reproducible model-specific negative ownership result with exact authored action geometry and Godot 4.8 fail-closed lifecycle; not live-response, continuous-collision, hardware, crowd, global, distance, portrait, or registry acceptance.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
