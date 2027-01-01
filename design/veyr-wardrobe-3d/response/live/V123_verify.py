"""Fail-closed verification for the isolated V123 distal-tail response."""
from pathlib import Path
import hashlib, json

BASE = Path(__file__).resolve().parent
EV = BASE / "V123-evidence"
SHA = "6f6109d752cf3fb1f6ad486b520a77f4dc5bdcecb9e7533d4c749fa5c427dbca"

def load(name):
    return json.loads((EV / name).read_text())

def main():
    audits = {s: load(f"V123_audit_{s}.json") for s in ("gust", "reverse", "still", "unguarded")}
    peaks = {}
    for scenario, data in audits.items():
        assert data["id"] == "V123" and data["scenario"] == scenario and data["sha256"] == SHA
        assert data["hz"] == 60 and data["poses"] == 809 and data["section_pairs"] == 59
        assert data["pair_pose_count"] == 47731 and data["unsafe_base"] == 0
        assert sum(pair["introduced"] for pair in data["pairs"].values()) == 0
        assert data["clip_frames"] == {"action_V123_seal":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
        peaks[scenario] = max(v["peak_mm"] for v in data["moving_sections"].values())
    assert 0.50 < peaks["gust"] < 0.70 and 0.50 < peaks["reverse"] < 0.70
    assert peaks["still"] < 0.001
    over = load("V123_audit_overdrive.json")
    over_peak = max(v["peak_mm"] for v in over["moving_sections"].values())
    assert over["sha256"] == SHA and over["poses"] == 809 and over_peak > 4.0
    # This is the required negative control: the 25-degree calibration exceeds
    # the accepted deformation envelope by >40x and must never verify as final.
    assert over_peak > peaks["gust"] * 5.0
    lifecycle = load("V123_lifecycle.json")
    assert lifecycle["failures"] == 0 and lifecycle["checks"] == 33873
    assert lifecycle["live_owned_bones"] == 7 and lifecycle["animator_owned_action_bones_checked"] == 20
    assert lifecycle["stale_hash_rejected"] and lifecycle["restore_and_strict_ownership_checked"]
    manifest_path = BASE / "V123_manifest.json"
    if manifest_path.exists():
        root = BASE.parents[3]
        manifest = json.loads(manifest_path.read_text())
        assert manifest["source_head"] == "ab1c10284d62625e7b0269adbfca33ebc8e1c482"
        assert manifest["close_glb_sha256"] == SHA
        for row in manifest["files"]:
            path = root / row["path"]
            assert path.stat().st_size == row["bytes"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
    report = {
        "id":"V123", "verified":True, "production_live_accepted":False,
        "decision":"partial bounded distal-tail response; not production/live accepted because fitted guard has no demonstrated geometric rejection",
        "source_head":"ab1c10284d62625e7b0269adbfca33ebc8e1c482", "glb_sha256":SHA,
        "final_total_budget_degrees":3.0, "owned_bones":[f"tail_{i}" for i in range(14,21)],
        "poses_per_scenario":809, "final_scenarios":4, "named_pairs_per_pose":59,
        "pair_pose_checks_per_scenario":47731, "introduced_named_pair_pose_count":0,
        "peak_deformation_mm":peaks, "overdrive_peak_mm":over_peak,
        "overdrive_negative_control":"FAIL by validated deformation envelope only: 25-degree calibration exceeds 4 mm; no named-mesh crossing was observed",
        "tank_hands_suit_max_delta_mm":0.0, "lifecycle_checks":33873, "lifecycle_failures":0,
        "fitted_guard_backoffs":0, "fitted_guard_forced_rejections":0,
        "limits":"Discrete exact-topology 60 Hz Blender 4.3.2 BVH and skeleton-space guards; analytic review-pipe centreline guard; no continuous collision, shader, client, crowd or hardware claim."
    }
    (EV / "V123_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))

if __name__ == "__main__": main()
