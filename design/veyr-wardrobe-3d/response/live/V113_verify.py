"""Fail-closed verification for the isolated V113 package."""
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
EV = BASE / "V113-evidence"


def load(name):
    return json.loads((EV / name).read_text())


def main():
    audits = {s: load(f"V113_audit_{s}.json") for s in ("gust", "reverse", "still", "unguarded")}
    for scenario, d in audits.items():
        assert d["id"] == "V113" and d["scenario"] == scenario
        assert d["sha256"] == "321d8bb7c3402d9fe0f375b06df11f49831b3b00e738ca2f1bb189c059314e9d"
        assert d["poses"] == 809 and d["section_pairs"] == 39 and d["pair_pose_count"] == 31551
        assert sum(v["introduced"] for v in d["pairs"].values()) == 0
        assert d["unsafe_base"] == 0
        assert d["clip_frames"] == {"action_V113_rail_lift":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
    action = load("V113_action.json"); lifecycle = load("V113_lifecycle.json")
    assert action["capture_frames_60hz"] == 129
    assert action["ownership"]["max_action_owned_vertex_delta_mm"] == 0.0
    assert all(v["authored_intersection_frames"] == 0 and v["live_intersection_frames"] == 0
               for v in action["cuff_to_battery_pocket"]["bvh_intersections"].values())
    assert lifecycle["failures"] == 0 and lifecycle["checks"] == 22111
    assert lifecycle["stale_hash_rejected"] and lifecycle["hitch_rejected"]
    assert lifecycle["restore_and_strict_ownership_checked"] and lifecycle["wet_freeze_thaw_checked"]
    report = {
        "id":"V113", "verified":True,
        "audit_scenarios":4, "poses_per_scenario":809, "section_pairs_per_scenario":39,
        "pair_pose_checks_per_scenario":31551, "introduced_pair_pose_count":0,
        "action_frames":129, "action_owned_max_delta_mm":0.0,
        "lifecycle_checks":lifecycle["checks"], "lifecycle_failures":lifecycle["failures"],
        "limits":"Discrete 60 Hz sampled topology/BVH only; no continuous collision or hardware claim."
    }
    (EV / "V113_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__": main()
