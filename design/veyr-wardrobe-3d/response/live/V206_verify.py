"""Fail-closed verification for the isolated V206 crest/panel/drop package."""
from pathlib import Path
import hashlib,json,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];EV=BASE/"V206-evidence"
SHA="82ebecce7bd648a6bd1d1ac17a3dc852f9864e97053b6cf67ab14a2312626e88";HEAD="6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa"
def load(n):return json.loads((EV/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def introduced(d):return sum(x["introduced"] for x in d["pairs"].values())
def peak(d):return max(x["peak_mm"] for x in d["moving_sections"].values())
def main():
 current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 assert subprocess.run(["git","merge-base","--is-ancestor",HEAD,current],cwd=ROOT).returncode==0
 assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V206.glb")==SHA
 assert digest(ROOT/"design/veyr-wardrobe/images/stormkin/V206.png")=="3cea65fe52cec7dc74bbca79fdd7485cd3eb2af1fd294cf6188cf6d5d94787ea"
 frames={"action_V206_rider_turn":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
 names={"gust":"V206_audit_gust.json","reverse":"V206_audit_reverse.json","still":"V206_audit_still.json","unguarded":"V206_audit_unguarded.json","control16":"V206_audit_control16.json","control8":"V206_audit_control8.json","collision_x90":"V206_audit_collision_x90.json"}; audits={k:load(v) for k,v in names.items()}
 for key,d in audits.items():
  assert d["id"]=="V206" and d["sha256"]==SHA and d["poses"]==809 and d["moving_named_sections"]==8 and d["all_named_sections"]==43
  assert d["section_pairs"]==308 and d["pair_pose_count"]==249172 and d["clip_frames"]==frames and d["unsafe_base"]==0
 for key in ("gust","reverse","still","control16","control8"):assert introduced(audits[key])==0
 assert introduced(audits["unguarded"])==1 and audits["unguarded"]["pairs"]["Left ruby drop / Nape feathers"]["introduced"]==1
 negative=audits["collision_x90"];assert introduced(negative)==10631
 pairs={k:v["introduced"] for k,v in negative["pairs"].items() if v["introduced"]}
 assert pairs["Turquoise crown / Bill"]==809 and pairs["Left riding skirt / Night jacket"]==809 and pairs["Right riding skirt / Night jacket"]==809
 assert peak(audits["gust"])>36 and peak(audits["reverse"])>36 and peak(audits["still"])<.001 and audits["unguarded"]["backoffs"]==0
 action=load("V206_action.json");life=load("V206_lifecycle.json");assert action["frames_60hz"]==129 and action["ownership"]["max_protected_transform_component_delta"]==0
 assert action["source_30hz"]["last_frame"]==64 and action["source_30hz"]["seconds"]==2.133
 assert life["failures"]==0 and life["checks"]==30217 and life["collision_x_90_guard_rejected"] and life["forced_guard_cases"]==252 and life["forced_rotation_probe_rejections"]==251 and life["thaw_max_relative_change_deg"]>0
 probes=json.loads((BASE/"V206_weather_probes.json").read_text());targets={p[1] for p in probes["probes"]};required={"Crescent","Bill","Brow and gaze","Throat and head","Joined legs and scaled ankles","Night jacket","Left coverts","Right coverts","Tail fan 0"};assert probes["sha"]==SHA and len(probes["probes"])==215 and required<=targets
 visual=load("V206_visual_review.json");assert visual["concept_sha256"]=="3cea65fe52cec7dc74bbca79fdd7485cd3eb2af1fd294cf6188cf6d5d94787ea"
 report={"id":"V206","verified":True,"decision":"ACCEPT_BOUNDED_CREST_PANEL_DROP_RESPONSE","source_head":HEAD,"close_glb_sha256":SHA,"retained_limits_degrees":{"crest":3,"panels":7,"ruby_drops":12},"guard_degrees_per_owned_joint":8,"guard_probe_count":215,"guard_targets":sorted(required),"positive_scenarios":{"gust_peak_mm":peak(audits["gust"]),"reverse_peak_mm":peak(audits["reverse"]),"still_peak_mm":peak(audits["still"]),"poses_each":809,"named_pairs_each":308,"pair_pose_checks_each":249172,"introduced_contacts":0,"guard_backoffs":{"gust":audits["gust"]["backoffs"],"reverse":audits["reverse"]["backoffs"]}},"failed_unguarded_control":{"introduced_pair_poses":1,"pair":"Left ruby drop / Nape feathers"},"clean_supported_ladder":[{"control_scale":0.32,"peak_mm":peak(audits["control8"])},{"control_scale":0.64,"peak_mm":peak(audits["control16"])}],"negative_control":{"degrees":90,"axis":"local X on all seven owned crest/panel/hem/drop joints","introduced_pair_poses":10631,"pairs":pairs,"peak_mm":peak(negative),"same_runtime_guard_rejected":True},"rider_turn_action":{"frames_60hz":129,"protected_transform_delta":0,"source_seconds":2.133,"source_last_frame_30hz":64},"lifecycle":{"checks":life["checks"],"failures":0,"dry_degrees":life["dry_sum_degrees"],"wet_degrees":life["wet_sum_degrees"],"frozen_drift_degrees":life["freeze_max_relative_drift_deg"],"thaw_change_degrees":life["thaw_max_relative_change_deg"]},"mapping_note":"fan4.L is the left wrist primary, not the high crest. The high crest is bone crest, weighting the upper turquoise crown and all crescent vertices; wings and tail remain animator-owned.","limits":"Exact discrete 60 Hz Blender BVH and fitted runtime point guards; no continuous collision, Godot GPU, client, LOD, crowd or hardware claim."}
 (EV/"V206_verification.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
