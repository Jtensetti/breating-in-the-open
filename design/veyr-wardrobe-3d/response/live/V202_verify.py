"""Fail-closed verification for the isolated V202 pearl-response package."""
from pathlib import Path
import hashlib,json,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];EV=BASE/"V202-evidence"
SHA="dcf0f2db81cdce50846a1efa97d489b9aaa6058130ac204dafa1c7cf96608346";HEAD="45d9d1cbc2be0ac5f582470efc6a73c7a92ac849"
def load(n):return json.loads((EV/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def introduced(d):return sum(x["introduced"] for x in d["pairs"].values())
def peak(d):return max(x["peak_mm"] for x in d["moving_sections"].values())
def main():
 current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 assert subprocess.run(["git","merge-base","--is-ancestor",HEAD,current],cwd=ROOT).returncode==0
 assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V202.glb")==SHA
 assert digest(ROOT/"design/veyr-wardrobe/images/stormkin/V202.png")=="904ccf320ba43872c2a194a5ddc718c0301d4d47e059e15daf07843581fece76"
 frames={"action_V202_wedding_curl":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
 names={"gust":"V202_audit_gust.json","reverse":"V202_audit_reverse.json","still":"V202_audit_still.json","unguarded":"V202_audit_unguarded.json","control25":"V202_audit_control25.json","control16":"V202_audit_control16.json","control8":"V202_audit_control8.json","collision_x90":"V202_audit_collision_x90.json"}; audits={k:load(v) for k,v in names.items()}
 for key,d in audits.items():
  assert d["id"]=="V202" and d["sha256"]==SHA and d["poses"]==809 and d["moving_named_sections"]==2 and d["all_named_sections"]==36
  assert d["section_pairs"]==69 and d["pair_pose_count"]==55821 and d["clip_frames"]==frames and d["unsafe_base"]==0
 for key in ("gust","reverse","still","unguarded","control25","control16","control8"):assert introduced(audits[key])==0
 negative=audits["collision_x90"];assert introduced(negative)==3064
 pairs={k:v["introduced"] for k,v in negative["pairs"].items() if v["introduced"]}
 assert pairs=={"Left pearls / Bridal cap":809,"Left pearls / Cheek scales":638,"Right pearls / Bridal cap":809,"Right pearls / Cheek scales":808}
 assert peak(audits["gust"])>28 and peak(audits["reverse"])>33 and peak(audits["still"])<.001 and audits["unguarded"]["backoffs"]==0
 action=load("V202_action.json");life=load("V202_lifecycle.json");assert action["frames_60hz"]==129 and action["ownership"]["max_protected_transform_component_delta"]==0
 assert action["work_check"]["ranges"]["spiral_drift_m"]==[0,0] and action["work_check"]["ranges"]["tail_roll_deg"]==[0,359.999986]
 assert life["failures"]==0 and life["checks"]==32649 and life["collision_x_90_guard_rejected"] and life["retained_limit_degrees"]==25 and life["forced_guard_cases"]==144 and life["forced_rotation_probe_rejections"]==136 and life["thaw_max_relative_change_deg"]>0
 probes=json.loads((BASE/"V202_weather_probes.json").read_text());targets={p[1] for p in probes["probes"]};required={"Bridal cap","Cheek scales","Left cap spiral","Right cap spiral","Left eye","Right eye","Skull","Standing collar"};assert probes["sha"]==SHA and len(probes["probes"])==63 and required<=targets
 visual=load("V202_visual_review.json");assert visual["concept_sha256"]=="904ccf320ba43872c2a194a5ddc718c0301d4d47e059e15daf07843581fece76"
 report={"id":"V202","verified":True,"decision":"ACCEPT_BOUNDED_PEARL_RESPONSE","source_head":HEAD,"close_glb_sha256":SHA,"retained_limit_degrees":25,"guard_degrees_per_owned_joint":11,"guard_probe_count":63,"guard_targets":sorted(required),"positive_scenarios":{"gust_peak_mm":peak(audits["gust"]),"reverse_peak_mm":peak(audits["reverse"]),"still_peak_mm":peak(audits["still"]),"poses_each":809,"named_pairs_each":69,"pair_pose_checks_each":55821,"introduced_contacts":0,"guard_backoffs":{"gust":audits["gust"]["backoffs"],"reverse":audits["reverse"]["backoffs"]}},"clean_supported_ladder":[{"degrees":8,"peak_mm":peak(audits["control8"])},{"degrees":16,"peak_mm":peak(audits["control16"])},{"degrees":25,"peak_mm":peak(audits["control25"])}],"negative_control":{"degrees":90,"axis":"local X on all four owned pearl joints","introduced_pair_poses":3064,"pairs":pairs,"peak_mm":peak(negative),"same_runtime_guard_rejected":True},"wedding_action":{"frames_60hz":129,"protected_transform_delta":0,"tail_roll_deg":[0,359.999986],"spiral_drift_m":[0,0]},"lifecycle":{"checks":life["checks"],"failures":0,"dry_degrees":life["dry_sum_degrees"],"wet_degrees":life["wet_sum_degrees"],"frozen_drift_degrees":life["freeze_max_relative_drift_deg"],"thaw_change_degrees":life["thaw_max_relative_change_deg"]},"limits":"Exact discrete 60 Hz Blender BVH and fitted runtime point guards; no continuous collision, Godot GPU, client, LOD, crowd or hardware claim."}
 (EV/"V202_verification.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
