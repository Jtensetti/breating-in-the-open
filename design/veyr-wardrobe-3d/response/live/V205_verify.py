"""Fail-closed verification for the isolated V205 striped-plume package."""
from pathlib import Path
import hashlib,json,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];EV=BASE/"V205-evidence"
SHA="432e63951b8042f702e05b141c74373dae1c0eb6512f9b3b7944c4b21a2aa424";HEAD="6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa"
def load(n):return json.loads((EV/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def introduced(d):return sum(x["introduced"] for x in d["pairs"].values())
def peak(d):return max(x["peak_mm"] for x in d["moving_sections"].values())
def main():
 current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 assert subprocess.run(["git","merge-base","--is-ancestor",HEAD,current],cwd=ROOT).returncode==0
 assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V205.glb")==SHA
 assert digest(ROOT/"design/veyr-wardrobe/images/stormkin/V205.png")=="9e9977296f9055a5aae8e30f060444522564e98bb0e4c49ccb6823087260c8eb"
 frames={"action_V205_cast":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
 names={"gust":"V205_audit_gust.json","reverse":"V205_audit_reverse.json","still":"V205_audit_still.json","unguarded":"V205_audit_unguarded.json","control25":"V205_audit_control25.json","control16":"V205_audit_control16.json","control8":"V205_audit_control8.json","collision_x90":"V205_audit_collision_x90.json"}; audits={k:load(v) for k,v in names.items()}
 for key,d in audits.items():
  assert d["id"]=="V205" and d["sha256"]==SHA and d["poses"]==809 and d["moving_named_sections"]==1 and d["all_named_sections"]==38
  assert d["section_pairs"]==37 and d["pair_pose_count"]==29933 and d["clip_frames"]==frames and d["unsafe_base"]==0
 for key in ("gust","reverse","still","unguarded","control25","control16","control8"):assert introduced(audits[key])==0
 negative=audits["collision_x90"];assert introduced(negative)==2497
 pairs={k:v["introduced"] for k,v in negative["pairs"].items() if v["introduced"]}
 assert pairs=={"Left feather fan / Cheeks and nose bridge":809,"Left feather fan / Combed hair":806,"Left feather fan / Left temple wave":809,"Left feather fan / Right temple wave":73}
 assert peak(audits["gust"])>33 and peak(audits["reverse"])>24 and peak(audits["still"])<.001 and audits["unguarded"]["backoffs"]==0
 action=load("V205_action.json");life=load("V205_lifecycle.json");assert action["frames_60hz"]==129 and action["ownership"]["max_protected_transform_component_delta"]==0
 assert action["work_check"]["ranges"]["rope_horn_gap_m"]==[0.083752,0.728276] and action["work_check"]["ranges"]["rope_feather_gap_m"]==[0.215537,0.960696] and action["work_check"]["spin_deg"]==360.0
 assert life["failures"]==0 and life["checks"]==27164 and life["collision_x_90_guard_rejected"] and life["retained_limit_degrees"]==25 and life["forced_guard_cases"]==72 and life["forced_rotation_probe_rejections"]==28 and life["thaw_max_relative_change_deg"]>0
 probes=json.loads((BASE/"V205_weather_probes.json").read_text());targets={p[1] for p in probes["probes"]};required={"Left horn","Right horn","Combed hair","Copper fall","Left feather ferrule","Left tapered ear","High collar","Left sleeve","Left sleeve roses","Right hand","Lariat"};assert probes["sha"]==SHA and len(probes["probes"])==22 and required<=targets
 visual=load("V205_visual_review.json");assert visual["concept_sha256"]=="9e9977296f9055a5aae8e30f060444522564e98bb0e4c49ccb6823087260c8eb"
 report={"id":"V205","verified":True,"decision":"ACCEPT_BOUNDED_STRIPED_PLUME_RESPONSE","source_head":HEAD,"close_glb_sha256":SHA,"retained_limit_degrees":25,"guard_degrees_per_owned_joint":11,"guard_probe_count":22,"guard_targets":sorted(required),"positive_scenarios":{"gust_peak_mm":peak(audits["gust"]),"reverse_peak_mm":peak(audits["reverse"]),"still_peak_mm":peak(audits["still"]),"poses_each":809,"named_pairs_each":37,"pair_pose_checks_each":29933,"introduced_contacts":0,"guard_backoffs":{"gust":audits["gust"]["backoffs"],"reverse":audits["reverse"]["backoffs"]}},"clean_supported_ladder":[{"degrees":8,"peak_mm":peak(audits["control8"])},{"degrees":16,"peak_mm":peak(audits["control16"])},{"degrees":25,"peak_mm":peak(audits["control25"])}],"negative_control":{"degrees":90,"axis":"local X on shaft and barbs","introduced_pair_poses":2497,"pairs":pairs,"peak_mm":peak(negative),"same_runtime_guard_rejected":True},"cast_action":{"frames_60hz":129,"protected_transform_delta":0,"rope_horn_gap_m":[0.083752,0.728276],"rope_feather_gap_m":[0.215537,0.960696],"loop_spin_degrees":360.0},"lifecycle":{"checks":life["checks"],"failures":0,"dry_degrees":life["dry_sum_degrees"],"wet_degrees":life["wet_sum_degrees"],"frozen_drift_degrees":life["freeze_max_relative_drift_deg"],"thaw_change_degrees":life["thaw_max_relative_change_deg"]},"limits":"Exact discrete 60 Hz Blender BVH and fitted runtime point guards; no continuous collision, Godot GPU, client, LOD, crowd or hardware claim."}
 (EV/"V205_verification.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
