"""Fail-closed verification for the isolated V125 sleeve-response package."""
from pathlib import Path
import hashlib, json, subprocess

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
EV = BASE / "V125-evidence"
SHA = "911c5b79b2016d0c7ac14c3a8f80f870bf38cc6d1eba7e4201b39b591c938456"

def load(name): return json.loads((EV / name).read_text())
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def introduced(data): return sum(pair["introduced"] for pair in data["pairs"].values())
def peak(data): return max(row["peak_mm"] for row in data["moving_sections"].values())

def main():
    assert subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, text=True).strip() == "ab1c10284d62625e7b0269adbfca33ebc8e1c482"
    assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V125.glb") == SHA
    assert digest(ROOT/"design/veyr-wardrobe/images/skeld-watch/V125.png") == "03275ef077244d78e1fdc3f5a048c4d948170b5c8e87a98c052d1c3548df8a63"
    assert digest(ROOT/"design/veyr-wardrobe-3d/src/v125.py") == "daae579e9d861254ad7aa508e75d4a33c3a644df7591bfe5e791a5ba3d0c0fe4"
    expected_frames={"action_V125_launch":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
    audits={s:load(f"V125_audit_{s}.json") for s in ("gust","reverse","still","unguarded","overdrive","control12_5","control6","control3","control1_5","control0_75")}
    for scenario,data in audits.items():
        assert data["id"]=="V125" and data["scenario"]==scenario and data["sha256"]==SHA
        assert data["poses"]==809 and data["moving_named_sections"]==1 and data["all_named_sections"]==32
        assert data["section_pairs"]==31 and data["pair_pose_count"]==25079
        assert data["clip_frames"]==expected_frames and data["unsafe_base"]==0
    for scenario in ("gust","reverse","still","unguarded","control12_5","control6","control3","control1_5","control0_75"):
        assert introduced(audits[scenario])==0
    assert introduced(audits["overdrive"])==98
    assert set(k for k,v in audits["overdrive"]["pairs"].items() if v["introduced"])=={"Left sleeve / Left inner arm"}
    assert peak(audits["gust"])>18.0 and peak(audits["reverse"])>18.0 and peak(audits["still"])<0.001
    controls={25.0:"overdrive",12.5:"control12_5",6.0:"control6",3.0:"control3",1.5:"control1_5",0.75:"control0_75"}
    progressive=[{"degrees":deg,"introduced_pair_poses":introduced(audits[name]),"peak_mm":peak(audits[name]),"decision":"FAIL" if deg==25.0 else "PASS"} for deg,name in controls.items()]
    action=load("V125_action.json"); lifecycle=load("V125_lifecycle.json")
    assert action["frames_60hz"]==129 and action["ownership"]["max_protected_transform_component_delta"]==0.0
    assert action["first_two_strides"][0]["compression_m"]==0.040318 and action["first_two_strides"][1]["compression_m"]==0.02548
    assert lifecycle["failures"]==0 and lifecycle["checks"]==28949
    assert lifecycle["collision_overdrive_guard_rejections"]>0 and lifecycle["retained_limit_degrees"]==12.5
    assert lifecycle["bvh_fitted_guard_degrees"]==10.0 and lifecycle["freeze_max_relative_drift_deg"]==0.0
    assert lifecycle["wet_sum_degrees"]<lifecycle["dry_sum_degrees"] and lifecycle["thaw_max_relative_change_deg"]>0
    probes=json.loads((BASE/"V125_weather_probes.json").read_text()); targets={row[1] for row in probes["probes"]}
    required={"Fitted torso","Left inner arm","Left horn","Right horn","Raised collar","Left racing panel","Right racing panel"}
    assert probes["sha"]==SHA and len(probes["probes"])==37 and required<=targets
    visual=load("V125_visual_review.json"); assert visual["concept_sha256"]=="03275ef077244d78e1fdc3f5a048c4d948170b5c8e87a98c052d1c3548df8a63"
    report={
        "id":"V125","verified":True,"decision":"ACCEPT_BOUNDED_SLEEVE_RESPONSE",
        "source_head":"ab1c10284d62625e7b0269adbfca33ebc8e1c482","close_glb_sha256":SHA,
        "retained_limit_degrees":12.5,"bvh_fitted_guard_degrees":10.0,
        "guard_probe_count":37,"explicit_guard_targets":sorted(required),
        "positive_scenarios":{"gust_peak_mm":peak(audits["gust"]),"reverse_peak_mm":peak(audits["reverse"]),"still_peak_mm":peak(audits["still"]),"poses_each":809,"named_pairs_each":31,"pair_pose_checks_each":25079,"introduced_contacts":0},
        "progressive_controls":progressive,
        "negative_control":{"degrees":25.0,"introduced_pair_poses":98,"pair":"Left sleeve / Left inner arm","peak_mm":peak(audits["overdrive"]),"runtime_guard_rejections":lifecycle["collision_overdrive_guard_rejections"]},
        "launch_mechanics":{"frames_60hz":129,"protected_transform_delta":0.0,"first_two_strides":action["first_two_strides"]},
        "lifecycle":{"checks":lifecycle["checks"],"failures":0,"dry_degrees":lifecycle["dry_sum_degrees"],"wet_degrees":lifecycle["wet_sum_degrees"],"frozen_drift_degrees":lifecycle["freeze_max_relative_drift_deg"],"thaw_change_degrees":lifecycle["thaw_max_relative_change_deg"]},
        "limits":"Discrete exact-topology 60 Hz Blender 4.3.2 BVH plus fitted runtime proxies; no continuous collision, physical cloth/spring load, Godot GPU, alpha-sort, client, LOD, crowd or hardware claim."
    }
    (EV/"V125_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
