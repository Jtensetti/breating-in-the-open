"""Fail-closed verification for the isolated V124 package."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parent
EV=BASE/"V124-evidence"
SHA="58f6cee72272f9d9d324ac72ef9a3b71b89b57aef32989fd8fce6ea0f8d20175"
def load(name):return json.loads((EV/name).read_text())
def main():
    audits={s:load(f"V124_audit_{s}.json") for s in ("gust","reverse","still","unguarded")}
    expected={"action_V124_stroll":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
    for scenario,d in audits.items():
        assert d["id"]=="V124" and d["scenario"]==scenario and d["sha256"]==SHA
        assert d["poses"]==809 and d["section_pairs"]==35 and d["pair_pose_count"]==28315
        assert d["clip_frames"]==expected and d["unsafe_base"]==0 and d["backoffs"]==0
        assert sum(v["introduced"] for v in d["pairs"].values())==0
    assert max(audits["gust"]["moving_sections"]["Chin tuft"]["peak_mm"],audits["reverse"]["moving_sections"]["Chin tuft"]["peak_mm"])>8.3
    assert audits["still"]["moving_sections"]["Chin tuft"]["peak_mm"]<0.001
    over=load("V124_audit_overdrive.json")
    changed=sum(v["changed_triangle_pairs"] for v in over["pairs"].values())
    assert over["sha256"]==SHA and over["scenario"]=="overdrive" and changed==705
    assert over["moving_sections"]["Chin tuft"]["peak_mm"]>41.0
    ladder=load("V124_amplitude_ladder.json")
    assert ladder["accepted_limit_degrees"]==5.0
    assert [r["limit_degrees"] for r in ladder["tests"]]==[0.18,0.3,1.0,3.0,5.0,7.5,10.0]
    by_limit={r["limit_degrees"]:r for r in ladder["tests"]}
    assert by_limit[5.0]["guard_backoffs"]==0
    assert by_limit[7.5]["guard_backoffs"]==3 and by_limit[10.0]["guard_backoffs"]==9
    assert ladder["negative_control"]["audit_expected_exit"]==1 and ladder["negative_control"]["changed_intersecting_triangle_pair_poses"]==705
    action=load("V124_action.json");life=load("V124_lifecycle.json")
    assert action["capture_frames_60hz"]==129 and action["ownership"]["max_protected_vertex_delta_mm"]==0.0
    assert action["beard_peak_vertex_delta_mm"]>8.3 and action["beard_frames_over_0_1mm"]>0
    assert all(v["new_intersection_frames"]==0 for v in action["explicit_collision_pairs"].values())
    assert "loaded tool cases" in action["ownership"]["animator"]
    assert life["failures"]==0 and life["checks"]==23073 and life["forced_guard_rejections"]>0
    assert life["live_owned_bones"]==1 and life["animator_owned_action_bones_checked"]==20
    assert life["stale_hash_rejected"] and life["hitch_rejected"] and life["restore_and_strict_ownership_checked"] and life["wet_freeze_thaw_checked"]
    probes=json.loads((BASE/"V124_weather_probes.json").read_text())
    assert probes["sha"]==SHA and len(probes["probes"])==38
    required=set(probes["required_pairs"])
    assert {"Chin tuft / Jacket body","Chin tuft / Left lapel","Chin tuft / Right lapel",
            "Left sleeve / Left tool case","Right sleeve / Right tool case"}<=required
    for name in ("V124_authored_live_montage.jpg","V124_concept_comparison.jpg",
                 "V124_beard_close_authored.jpg","V124_beard_close_live.jpg",
                 "V124_left_sleeve_case_close_authored.jpg","V124_left_sleeve_case_close_live.jpg",
                 "V124_right_sleeve_case_close_authored.jpg","V124_right_sleeve_case_close_live.jpg"):
        assert (EV/name).stat().st_size>10000
    report={"id":"V124","verified":True,"close_glb_sha256":SHA,
            "accepted_limit_degrees":5.0,"peak_beard_delta_mm":max(audits["gust"]["moving_sections"]["Chin tuft"]["peak_mm"],audits["reverse"]["moving_sections"]["Chin tuft"]["peak_mm"]),
            "audit_scenarios":4,"poses_per_scenario":809,"section_pairs_per_scenario":35,
            "pair_pose_checks_per_scenario":28315,"introduced_named_pair_pose_count":0,
            "guard_backoffs":0,"unsafe_baselines":0,"action_frames":129,
            "protected_vertex_delta_mm":0.0,"lifecycle_checks":life["checks"],"lifecycle_failures":0,
            "forced_guard_rejections":life["forced_guard_rejections"],
            "overdrive_expected_exit":1,"overdrive_changed_intersecting_triangle_pair_poses":changed,
            "limits":"Discrete exact-topology 60 Hz Blender BVH and offline visual proxies; no continuous collision, shader, audio, or hardware-performance claim."}
    (EV/"V124_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()

