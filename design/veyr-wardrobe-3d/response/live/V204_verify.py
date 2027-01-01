"""Fail-closed verification for the measured-partial V204 velvet response."""
from pathlib import Path
import hashlib, json, subprocess
BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[3]; EV=BASE/"V204-evidence"
HEAD="6dbb8604877c4fd765c9135c92ee38d5dc2dfcfa"; SHA="1037b8738b601c1aebe640803ca57303a0f11a2d49bb7a8c1558aac2c93439ba"; CONCEPT="29e94b62b9dbee043d7be1335b6ad68df78da46540b5f0ccac9c2d4d5f764aff"
def load(n): return json.loads((EV/n).read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def intro(d): return sum(x["introduced"] for x in d["pairs"].values())
def peak(d): return max(x["peak_mm"] for x in d["moving_sections"].values())
def main():
 current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(); assert subprocess.run(["git","merge-base","--is-ancestor",HEAD,current],cwd=ROOT).returncode==0
 assert digest(ROOT/"design/veyr-wardrobe-3d/rigged/V204.glb")==SHA and digest(ROOT/"design/veyr-wardrobe/images/stormkin/V204.png")==CONCEPT
 a={s:load(f"V204_audit_{s}.json") for s in ("gust","reverse","still","collision_x")}; frames={"action_V204_stride":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360}
 for d in a.values():
  assert d["id"]=="V204" and d["sha256"]==SHA and d["poses"]==809 and d["clip_frames"]==frames and d["moving_named_sections"]==7 and d["all_named_sections"]==44 and d["section_pairs"]==280 and d["pair_pose_count"]==226520 and d["unsafe_base"]==0
 assert [intro(a[s]) for s in ("gust","reverse","still")]==[63,634,7]
 normal_pairs=set()
 for s in ("gust","reverse","still"): normal_pairs|={k for k,v in a[s]["pairs"].items() if v["introduced"]}
 assert normal_pairs=={"Left velvet / Right velvet","Right border / Setting sun"}
 assert not any(any(t in k.lower() for t in ("boot","leg","buckle")) and v["introduced"] for s in ("gust","reverse","still") for k,v in a[s]["pairs"].items())
 neg=a["collision_x"]; assert intro(neg)==17660 and neg["pairs"]["Left velvet / Left leg"]["introduced"]==809 and neg["pairs"]["Right velvet / Right leg"]["introduced"]==809
 life=load("V204_lifecycle.json"); assert life["failures"]==0 and life["checks"]==26305 and life["live_owned_bones"]==8 and life["collision_x_90_guard_rejected"]
 probes=json.loads((BASE/"V204_weather_probes.json").read_text()); assert probes["sha"]==SHA and len(probes["probes"])==144
 action=load("V204_action.json"); assert action["frames_60hz"]==129 and action["max_protected_vertex_delta_mm"]==0 and action["protected_meshes_exact"]==37
 visual=load("V204_visual_review.json"); assert visual["concept_sha256"]==CONCEPT
 report={"id":"V204","verified":False,"decision":"PARTIAL_FRONT_OVERLAP_CONTACT","source_head":HEAD,"close_glb_sha256":SHA,"owned_bones":8,"normal":{"poses_each":809,"named_pairs_each":280,"pair_pose_checks_each":226520,"gust_peak_mm":peak(a["gust"]),"reverse_peak_mm":peak(a["reverse"]),"still_peak_mm":peak(a["still"]),"introduced_pair_poses":{"gust":63,"reverse":634,"still":7},"contact_pairs":sorted(normal_pairs),"boot_leg_buckle_introduced_contacts":0},"negative_control":{"degrees":90,"axis":"local X on all eight owned coat joints","introduced_pair_poses":17660,"left_leg_pair_poses":809,"right_leg_pair_poses":809,"same_runtime_guard_rejected":True},"lifecycle_checks":life["checks"],"next_fix":"Fit an exact runtime triangle guard or alter the front-opening weights so signed reverse wind cannot deepen the intentional front overlap.","limits":"Discrete exact-mesh 60 Hz Blender BVH plus fitted Godot point/angle guards; no continuous cloth, GPU, LOD, crowd or hardware claim."}
 (EV/"V204_verification.json").write_text(json.dumps(report,indent=2)+"\n"); print(json.dumps(report,indent=2))
if __name__=="__main__": main()
