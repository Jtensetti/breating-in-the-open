"""Fail-closed verification for the isolated V114 package."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
EV = BASE / "V114-evidence"


def load(name):
    return json.loads((EV / name).read_text())


def main():
    audits = {s: load(f"V114_audit_{s}.json") for s in ("gust", "reverse", "still", "unguarded")}
    for scenario, d in audits.items():
        assert d["id"] == "V114" and d["scenario"] == scenario
        assert d["sha256"] == "dbeb271880e96c82a26ee61a39ea4b2ac713aca944eb7e2c3ae4120e4d02d80d"
        assert d["poses"] == 809 and d["section_pairs"] == 43 and d["pair_pose_count"] == 34787
        introduced = sum(v["introduced"] for v in d["pairs"].values())
        if scenario == "unguarded":
            assert introduced == 2
        else:
            assert introduced == 0
        assert d["unsafe_base"] == 0
        assert d["clip_frames"] == {"action_V114_lower_wings":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
    action = load("V114_action.json"); lifecycle = load("V114_lifecycle.json")
    assert action["capture_frames_60hz"] == 129
    assert action["ownership"]["max_action_owned_vertex_delta_mm"] == 0.0
    assert all(v["authored_intersection_frames"] == v["live_intersection_frames"] for v in action["clearance"].values())
    assert lifecycle["failures"] == 0
    assert lifecycle["stale_hash_rejected"] and lifecycle["hitch_rejected"]
    assert lifecycle["restore_and_strict_ownership_checked"] and lifecycle["wet_freeze_thaw_checked"]
    report = {
        "id":"V114", "verified":True,
        "audit_scenarios":4, "poses_per_scenario":809, "section_pairs_per_scenario":43,
        "pair_pose_checks_per_scenario":34787, "guarded_introduced_pair_pose_count":0,
        "unguarded_negative_control_introduced_pair_pose_count":2,
        "action_frames":129, "action_owned_max_delta_mm":0.0,
        "lifecycle_checks":lifecycle["checks"], "lifecycle_failures":lifecycle["failures"],
        "limits":"Discrete 60 Hz sampled topology/BVH only; no continuous collision or hardware claim."
    }
    (EV / "V114_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__": main()
