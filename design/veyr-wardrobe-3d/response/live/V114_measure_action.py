"""Exact-topology 60 Hz lower-wing evidence for V114.

Checks the plate-specific wing/tail/coat/battery relationships without changing
the model. This is sampled evidence, not continuous collision or force proof.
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
    d=json.loads(capture.read_text()); source=json.loads(pose_source.read_text()); samples=d["samples"]
    action=[i for i,r in enumerate(samples) if r[0]=="action_V114_lower_wings"]
    assert len(action)==129 and [samples[i][1] for i in action]==list(range(129))
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(capture.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    poses=np.ravel([[i*2,i*2+1] for i in action])
    protected=["Back battery","Battery vent","Left coat corner","Right coat corner","Left fan 4","Right fan 4","Tail fan -1","Tail fan 0","Tail fan 1"]
    geo={n:worldskin(d["meshes"][n],ids,tf[poses]) for n in protected}
    delta={n:float(np.linalg.norm(v[0][::2]-v[0][1::2],axis=2).max()*1000.0) for n,v in geo.items()}
    assert max(delta.values())<0.0001
    checks={}
    pairs=[("Left coat corner","Left fan 4"),("Right coat corner","Right fan 4")]
    pairs += [(side,tail) for side in ("Left coat corner","Right coat corner") for tail in ("Tail fan -1","Tail fan 0","Tail fan 1")]
    pairs += [("Battery vent",tail) for tail in ("Tail fan -1","Tail fan 0","Tail fan 1")]
    for a,b in pairs:
        va,fa=geo[a];vb,fb=geo[b];dist=[[],[]];hits=[0,0]
        for frame in range(129):
            for live in (0,1):
                k=frame*2+live;dist[live].append(nearest_mm(va[k],vb[k]));hits[live]+=bool(tree(va[k],fa).overlap(tree(vb[k],fb)))
        checks[a+" / "+b]={"authored_minimum_mm":float(min(dist[0])),"live_minimum_mm":float(min(dist[1])),"authored_intersection_frames":hits[0],"live_intersection_frames":hits[1]}
    battery=geo["Back battery"][0][::2].mean(1); tails=np.concatenate([geo[n][0][::2] for n in ("Tail fan -1","Tail fan 0","Tail fan 1")],axis=1).mean(1)
    report={"id":"V114","title":"The Lookout","clip":"action_V114_lower_wings","sha256":d["sha"],"capture_frames_60hz":129,
      "source_pose_report_sha256":hashlib.sha256(pose_source.read_bytes()).hexdigest(),"source_crossings":source["action_V114_lower_wings"]["crossings"],
      "protected_vertex_delta_mm":delta,"clearance":checks,
      "battery_tail_lateral_offset_mm":[float(np.abs(battery[:,0]-tails[:,0]).min()*1000),float(np.abs(battery[:,0]-tails[:,0]).max()*1000)],
      "ownership":{"live":["crest"],"animator":"both wings, all tail fans, coat corners, battery, collar, sight and locomotion","max_action_owned_vertex_delta_mm":max(delta.values())},
      "scope":"Exact imported topology at 60 Hz; sampled discrete BVH, no continuous collision, aerodynamic, force, GPU or hardware claim."}
    assert all(v["live_intersection_frames"]==v["authored_intersection_frames"] for v in checks.values())
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"protected_delta_mm":max(delta.values()),"minimum_clearance_mm":min(v["live_minimum_mm"] for v in checks.values())},indent=2))
if __name__=="__main__":main()
