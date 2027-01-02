"""Fit skin-weighted V124 point guards from exact imported mesh topology.

The guards are conservative sampled separation checks. The independent Blender
BVH audit is authoritative for sampled triangle overlap state.
"""
from pathlib import Path
import itertools,json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

def weighted_point(mesh,index,names):
    for surface in mesh["surfaces"]:
        count=len(surface["vertices"])//3
        if index>=count:index-=count;continue
        joint=np.asarray(surface["joint"]).reshape(count,-1);weight=np.asarray(surface["weight"]).reshape(count,-1)
        xyz=np.asarray(surface["vertices"]).reshape(count,3)[index];out=[]
        for j,w in zip(joint[index],weight[index]):
            if w>0:
                bind=np.asarray(mesh["binds"][j]).reshape(3,4);p=bind[:,:3]@xyz+bind[:,3]
                out.append([names[mesh["bones"][j]],round(float(w),8),*np.round(p,8).tolist()])
        return out
    raise IndexError(index)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(src.read_text())
    ids={b["index"]:i for i,b in enumerate(d["bones"])};names={b["index"]:b["name"] for b in d["bones"]}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)[::2]
    parts=d["parts"];moving=parts[:d["moving_count"]];geo={p:worldskin(d["meshes"][p],ids,tf)[0] for p in parts}
    moving_pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    required_pairs=[
        ("Chin tuft","Jacket body"),("Chin tuft","Left lapel"),
        ("Chin tuft","Right lapel"),("Chin tuft","Torque and stone"),
        ("Left sleeve","Left tool case"),("Right sleeve","Right tool case"),
    ]
    doc={"id":"V124","sha":d["sha"],"source_scenario":d["scenario"],"sample_count":len(tf),
         "required_pairs":[" / ".join(p) for p in required_pairs],
         "probe_policy":"Four spatially separated topology pairs for each explicit beard/chest-collar and sleeve/tool-case guard, plus up to eight for every nearby moving-section pair. Candidates are discovered every sixteenth authored pose, re-evaluated over all 809 authored poses, and guarded at 85% of measured minimum. Sub-0.20 mm authored spacing is excluded as intentional contact and remains covered by the all-section BVH audit.","probes":[]}
    def fit_pair(a,b,required=False):
        A,B=geo[a],geo[b];cand=[]
        for frame in range(0,len(tf),16):
            if not required and ((A[frame].max(0)+.03<B[frame].min(0)).any() or (B[frame].max(0)+.03<A[frame].min(0)).any()):continue
            dist,idx=cKDTree(B[frame]).query(A[frame])
            for j in np.argsort(dist)[:10]:
                if required or dist[j]<.03:cand.append((float(dist[j]),int(j),int(idx[j])))
        chosen=[]
        for _,j,k in sorted(cand):
            if any(np.linalg.norm(A[0,j]-A[0,old])<.006 for old in chosen):continue
            minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            if minimum<.0002:continue
            chosen.append(j);doc["probes"].append([a,b,j,k,round(minimum*.85,7),weighted_point(d["meshes"][a],j,names),weighted_point(d["meshes"][b],k,names),minimum])
            if len(chosen)==(4 if required else 8):break
        return len(chosen)
    for a,b in moving_pairs:fit_pair(a,b)
    for a,b in required_pairs:
        before=len(doc["probes"])
        fit_pair(a,b,True)
        assert len(doc["probes"])>before,(a,b)
    assert doc["probes"]
    dst.write_text(json.dumps(doc,indent=2)+"\n")
    print("Fitted",len(doc["probes"]),"V124 topology-derived point guards")
if __name__=="__main__":main()

