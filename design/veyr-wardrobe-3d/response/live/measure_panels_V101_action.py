"""Measure V101's cartographer action from the exact paired Godot capture.

Discrete 60 Hz CPU-skinned geometry only: no continuous collision, fabric force,
GPU render or hardware performance claim.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

PANEL="Detachable map"
FOLD="Ivory crossing fold"
KNEE="Joined seat and folded trousers"
FINGERS=["Left index","Left middle","Left ring","Left little","Left thumb"]
NAMES=[PANEL,FOLD,KNEE,"Left measuring tool",*FINGERS]

def normal(points):
    q=points-points.mean(0)
    _,_,v=np.linalg.svd(q,full_matrices=False)
    n=v[-1]
    return n/np.linalg.norm(n)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    frames=[i for i,row in enumerate(samples) if row[0]=="action_V101_measure"]
    paired=np.ravel([[i*2,i*2+1] for i in frames])
    geo={n:worldskin(d["meshes"][n],ids,tf[paired]) for n in NAMES}
    authored={n:geo[n][0][::2] for n in NAMES}; live={n:geo[n][0][1::2] for n in NAMES}
    panel_centers=live[PANEL].mean(1)
    n0=normal(live[PANEL][0]); hinge=[]
    for pts in live[PANEL]:
        n=normal(pts)
        hinge.append(float(np.degrees(np.arccos(np.clip(abs(np.dot(n0,n)),-1,1)))))
    knee_gaps=[]; knee_hits=[]
    pfaces=geo[PANEL][1]; kfaces=geo[KNEE][1]
    for i in range(len(frames)):
        p=live[PANEL][i];k=live[KNEE][i]
        knee_gaps.append(float(cKDTree(k).query(p)[0].min()))
        knee_hits.append(bool(tree(p,pfaces).overlap(tree(k,kfaces))))
    finger_gaps={}
    for name in FINGERS:
        finger_gaps[name]=[float(cKDTree(live[PANEL][i]).query(live[name][i])[0].min()) for i in range(len(frames))]
    closest_finger=min((min(v),name,int(np.argmin(v))) for name,v in finger_gaps.items())
    live_delta={n:float(np.linalg.norm(authored[n]-live[n],axis=2).max()*1000) for n in [PANEL,FOLD]}
    report={
      "id":"V101","source_sha256":d["sha"],"source_model_sha256":"6480f2975d0d63b3ddcc99ce056f22a1b3339559f2bee51e557193996ec96826",
      "clip":"action_V101_measure","frames":len(frames),"sample_rate_hz":60,
      "ownership":{"live_owned_bones":["map","crease","cross"],"animator_owned_grip_bones":["hand.L","GripL","index","middle","ring","little","thumb"],"animator_owned_body_bones":["hips","Seat","forearm.L"]},
      "panel_hinge":{"maximum_normal_change_degrees":max(hinge),"peak_frame":int(np.argmax(hinge)),"centroid_path_length_mm":float(np.linalg.norm(np.diff(panel_centers,axis=0),axis=1).sum()*1000),"maximum_live_additive_displacement_mm":live_delta[PANEL]},
      "raised_knee":{"minimum_panel_to_trouser_vertex_gap_mm":min(knee_gaps)*1000,"closest_frame":int(np.argmin(knee_gaps)),"sampled_triangle_contact_frames":[i for i,v in enumerate(knee_hits) if v]},
      "mechanical_grip":{"minimum_finger_to_panel_vertex_gap_mm":closest_finger[0]*1000,"closest_finger":closest_finger[1],"closest_frame":closest_finger[2],"per_finger_minimum_gap_mm":{k:min(v)*1000 for k,v in finger_gaps.items()},"note":"The authored action keys the mechanical fingers; the live layer does not own or synthesize the grip."},
      "maximum_authored_to_live_vertex_displacement_mm":live_delta,
      "accepted":len(frames)==129 and max(hinge)>10 and not any(knee_hits) and closest_finger[0]<.08,
      "limits":["Panel-normal change is a geometry proxy for the authored hinge, not a physical hinge constraint.","Finger-to-panel vertex gap proves proximity, not force, friction or continuous grasp stability.","All results are discrete 60 Hz CPU-skinned samples.","No GPU image, hardware-performance, crowd, global-system or game-client claim is made."]
    }
    if not report["accepted"]:raise AssertionError(report)
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"panel_hinge":report["panel_hinge"],"raised_knee":report["raised_knee"],"mechanical_grip":report["mechanical_grip"],"live_delta_mm":live_delta},indent=2))
if __name__=="__main__":main()
