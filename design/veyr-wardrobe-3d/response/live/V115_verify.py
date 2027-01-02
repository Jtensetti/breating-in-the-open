"""Fail-closed verification for the isolated V115 response package."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
EV = BASE / "V115-evidence"
SHA = "4a399f44fa1f6cf222160840c37ecdddc31ee7aa19707fcad54f0b7dcae33650"

def load(name):
    return json.loads((EV / name).read_text())

def main():
    audits = {s: load(f"V115_audit_{s}.json")
              for s in ("gust", "reverse", "still", "unguarded")}
    for scenario, data in audits.items():
        assert data["id"] == "V115" and data["scenario"] == scenario
        assert data["sha256"] == SHA
        assert data["poses"] == 809 and data["section_pairs"] == 49
        assert data["pair_pose_count"] == 39641
        assert data["moving_named_sections"] == 2 and data["all_named_sections"] == 26
        assert sum(pair["introduced"] for pair in data["pairs"].values()) == 0
        assert data["unsafe_base"] == 0
        assert data["clip_frames"] == {
            "action_V115_drive":129, "idle-loop":145, "run-loop":41,
            "turn":73, "walk-loop":61, "crossfade":360}
    action = load("V115_action.json")
    lifecycle = load("V115_lifecycle.json")
    rejected = load("V115_rejected_candidates.json")
    assert action["frames_60hz"] == 129
    assert action["ownership"]["max_protected_vertex_delta_mm"] == 0.0
    assert action["brush_jacket_intersection_frames"] == {"authored":0, "live":0}
    assert lifecycle["failures"] == 0 and lifecycle["checks"] == 28470
    assert lifecycle["stale_hash_rejected"] and lifecycle["hitch_rejected"]
    assert lifecycle["restore_and_strict_ownership_checked"]
    assert lifecycle["wet_freeze_thaw_checked"]
    assert rejected["tested"] == 72 and rejected["rejected"] == 9
    assert len(rejected["candidates"]) == 9
    assert load("V115_visual_review.json")["concept_sha256"] == "76e06993880d02eeb9e19612fe7237b67e86a89e2cf5a184e2f86713d7ce78ef"
    report = {
        "id":"V115", "verified":True,
        "audit_scenarios":4, "poses_per_scenario":809,
        "moving_named_sections":2, "all_named_sections":26,
        "section_pairs_per_scenario":49,
        "pair_pose_checks_per_scenario":39641,
        "introduced_named_section_pair_pose_count":0,
        "authored_contact_pairs_retained":[
            "Left cupped ear / Guard hair and throat",
            "Left cupped ear / Ice goggles",
            "Right cupped ear / Guard hair and throat",
            "Right cupped ear / Ice goggles"
        ],
        "action_frames":129, "protected_max_delta_mm":0.0,
        "lifecycle_checks":lifecycle["checks"],
        "lifecycle_failures":lifecycle["failures"],
        "forced_guard_candidates":72, "forced_guard_rejections":9,
        "limits":"Discrete 60 Hz sampled topology/BVH and selected fitted probes only; existing authored contacts remain; no continuous collision, headrest, hardware, client, crowd, global or physical-cloth claim."
    }
    (EV / "V115_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
