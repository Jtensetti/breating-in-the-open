"""Fail-closed verification for the isolated V201 two-ribbon response."""
from pathlib import Path
import hashlib,json,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];EV=BASE/"V201-evidence"
HEAD="45d9d1cbc2be0ac5f582470efc6a73c7a92ac849";SHA="30b1661620963890721179f429e2124362ebaa8abe201de0cea55db8f53dd74c"
def load(n):return json.loads((EV/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def intro(d):return sum(x["introduced"] for x in d["pairs"].values())
def peak(d):return max(x["peak_mm"] for x in d["moving_sections"].values())
def main():
 current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
 assert subprocess.run(["git","merge-base","--is-ancestor",HEAD,current],cwd=ROOT).returncode==0
 assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V201.glb")==SHA
 assert digest(ROOT/"design/veyr-wardrobe/images/stormkin/V201.png")=="13d7ff195ce223858e714b5591361d0a1177df5090c909b7ff2caf2f5df321de"
 audits={s:load(f"V201_audit_{s}.json") for s in ("gust","reverse","still","overdrive")}
 frames={"action_V201_start":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
 for s,d in audits.items():
  assert d["id"]=="V201" and d["sha256"]==SHA and d["poses"]==809 and d["clip_frames"]==frames
  assert d["moving_named_sections"]==2 and d["all_named_sections"]==37 and d["section_pairs"]==71 and d["pair_pose_count"]==57439 and d["unsafe_base"]==0
 assert all(intro(audits[s])==0 for s in ("gust","reverse","still"));assert peak(audits["gust"])>12 and peak(audits["reverse"])>12 and peak(audits["still"])<.001
 assert intro(audits["overdrive"])==178 and [k for k,v in audits["overdrive"]["pairs"].items() if v["introduced"]]==["Right streaming ribbon / Ochre brim"]
 life=load("V201_lifecycle.json");assert life["failures"]==0 and life["checks"]==22649 and life["collision_overdrive_guard_rejections"]>0 and life["live_owned_bones"]==4
 probes=json.loads((BASE/"V201_weather_probes.json").read_text());assert probes["sha"]==SHA and len(probes["probes"])==76
 action=load("V201_action.json");assert action["max_protected_vertex_delta_mm"]==0 and action["frames_60hz"]==129
 report={"id":"V201","verified":True,"decision":"ACCEPT_BOUNDED_TWO_RIBBON_RESPONSE","source_head":HEAD,"close_glb_sha256":SHA,"retained_limit_degrees_per_chain":2.0,"owned_bones":4,"normal":{"poses_each":809,"named_pairs_each":71,"pair_pose_checks_each":57439,"gust_peak_mm":peak(audits["gust"]),"reverse_peak_mm":peak(audits["reverse"]),"still_peak_mm":peak(audits["still"]),"introduced_contacts":0},"negative_control":{"degrees":25,"pair":"Right streaming ribbon / Ochre brim","introduced_pair_poses":178,"peak_mm":peak(audits["overdrive"]),"runtime_guard_rejections":life["collision_overdrive_guard_rejections"]},"lifecycle_checks":life["checks"],"limits":"Discrete exact-topology 60 Hz Blender BVH plus fitted Godot proxies; no continuous cloth, GPU, alpha-sort, LOD, crowd or hardware claim."}
 (EV/"V201_verification.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()
