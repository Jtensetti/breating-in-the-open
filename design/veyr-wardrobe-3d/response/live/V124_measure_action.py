"""Exact-topology 60 Hz action evidence for V124 After Closing.

Consumes Godot-authored/live transform pairs, measures the visible beard
against chest/collar surfaces and both sleeve edges against the rigid blue
tool cases. Discrete samples are not continuous collision detection.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def nearest_mm(a,b): return float(cKDTree(b).query(a)[0].min()*1000.0)

def main():
    capture,pose_source,output=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(capture.read_text());source=json.loads(pose_source.read_text())
    samples=d["samples"];action=[i for i,r in enumerate(samples) if r[0]=="action_V124_stroll"]
    assert len(action)==129 and [samples[i][1] for i in action]==list(range(129))
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(capture.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    poses=np.ravel([[i*2,i*2+1] for i in action])
    names=["Chin tuft","Jacket body","Left lapel","Right lapel","Torque and stone",
           "Left sleeve","Left tool case","Right sleeve","Right tool case",
           "Left tool strap","Right tool strap","Left hand","Right hand"]
    geo={n:worldskin(d["meshes"][n],ids,tf[poses]) for n in names}
    pairs=[("Chin tuft","Jacket body"),("Chin tuft","Left lapel"),
           ("Chin tuft","Right lapel"),("Chin tuft","Torque and stone"),
           ("Left sleeve","Left tool case"),("Right sleeve","Right tool case")]
    measured={}
    for a,b in pairs:
        va,fa=geo[a];vb,fb=geo[b];rows=[]
        for live in (0,1):
            dist=[];hits=0
            for frame in range(129):
                k=frame*2+live
                dist.append(nearest_mm(va[k],vb[k]))
                hits+=bool(tree(va[k],fa).overlap(tree(vb[k],fb)))
            rows.append({"minimum_mm":float(min(dist)),"minimum_frame_60hz":int(np.argmin(dist)),
                         "intersection_frames":int(hits)})
        measured[a+" / "+b]={"authored":rows[0],"live":rows[1],
                              "new_intersection_frames":max(0,rows[1]["intersection_frames"]-rows[0]["intersection_frames"])}
    protected=names[1:]
    max_protected=max(float(np.linalg.norm(geo[n][0][::2]-geo[n][0][1::2],axis=2).max()*1000) for n in protected)
    beard_delta=np.linalg.norm(geo["Chin tuft"][0][::2]-geo["Chin tuft"][0][1::2],axis=2).max(1)*1000
    report={"id":"V124","title":"After Closing","clip":"action_V124_stroll","sha256":d["sha"],
            "capture_frames_60hz":129,"source_pose_report_sha256":hashlib.sha256(pose_source.read_bytes()).hexdigest(),
            "explicit_collision_pairs":measured,
            "beard_peak_vertex_delta_mm":float(beard_delta.max()),
            "beard_frames_over_0_1mm":int((beard_delta>0.1).sum()),
            "source_30hz_work_check":source["action_V124_stroll"]["work_check"],
            "ownership":{"live":["beard"],"animator":"jacket, lapels, loaded tool cases, straps, sleeves, hands and locomotion",
                         "max_protected_vertex_delta_mm":max_protected},
            "loaded_pocket_behavior":"case.L/case.R and both tool-case meshes remain animator-owned; no additive pocket flex was installed.",
            "scope":"Exact imported topology at 60 Hz; sampled BVH only, no continuous collision, cloth load, or hardware claim."}
    assert max_protected<0.0001
    assert all(v["new_intersection_frames"]==0 for v in measured.values())
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"beard_peak_mm":report["beard_peak_vertex_delta_mm"],
                      "protected_delta_mm":max_protected,
                      "minimum_sleeve_case_mm":min(measured[k]["live"]["minimum_mm"] for k in measured if "sleeve" in k.lower())},indent=2))
if __name__=="__main__":main()

