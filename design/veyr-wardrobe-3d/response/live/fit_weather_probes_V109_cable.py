"""Fit skin-weighted V109 point guards from exact imported mesh topology.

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

def live_vertex_mask(mesh,live_indices):
    masks=[]
    for surface in mesh["surfaces"]:
        count=len(surface["vertices"])//3
        joint=np.asarray(surface["joint"]).reshape(count,-1)
        weight=np.asarray(surface["weight"]).reshape(count,-1)
        surface_mask=np.zeros(count,dtype=bool)
        for bind,bone_index in enumerate(mesh["bones"]):
            if bone_index in live_indices:
                surface_mask|=((joint==bind)&(weight>0)).any(1)
        masks.append(surface_mask)
    return np.concatenate(masks)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(src.read_text())
    ids={b["index"]:i for i,b in enumerate(d["bones"])};names={b["index"]:b["name"] for b in d["bones"]}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)[::2]
    parts=d["parts"];moving=parts[:d["moving_count"]];geo={p:worldskin(d["meshes"][p],ids,tf)[0] for p in parts}
    live_names=set(d["ownership"]["live"]);live_indices={i for i,n in names.items() if n in live_names}
    active={p:np.flatnonzero(live_vertex_mask(d["meshes"][p],live_indices)) for p in moving}
    assert all(len(active[p]) for p in moving),active
    pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    doc={"id":"V109","sha":d["sha"],"source_scenario":d["scenario"],"sample_count":len(tf),
         "probe_policy":"Up to eight spatially separated topology vertex pairs per nearby named-surface pair. Candidates are discovered every sixteenth authored pose, re-evaluated over all 809 authored poses, and guarded at 85% of measured minimum. Pairs with sub-0.20 mm authored spacing are excluded as intentional contacts/overlaps and remain covered by the all-section BVH audit.","probes":[]}
    for a,b in pairs:
        A,B=geo[a],geo[b];cand=[]
        for frame in range(0,len(tf),16):
            if (A[frame].max(0)+.03<B[frame].min(0)).any() or (B[frame].max(0)+.03<A[frame].min(0)).any():continue
            dist,idx=cKDTree(B[frame]).query(A[frame,active[a]])
            for local in np.argsort(dist)[:10]:
                j=int(active[a][local])
                if dist[local]<.03:cand.append((float(dist[local]),j,int(idx[local])))
        chosen=[]
        for _,j,k in sorted(cand):
            if any(np.linalg.norm(A[0,j]-A[0,old])<.006 for old in chosen):continue
            minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            if minimum<.0002:continue
            chosen.append(j);doc["probes"].append([a,b,j,k,round(minimum*.85,7),weighted_point(d["meshes"][a],j,names),weighted_point(d["meshes"][b],k,names),minimum])
            if len(chosen)==8:break
    assert doc["probes"]
    dst.write_text(json.dumps(doc,indent=2)+"\n")
    print("Fitted",len(doc["probes"]),"V109 topology-derived point guards")
if __name__=="__main__":main()
