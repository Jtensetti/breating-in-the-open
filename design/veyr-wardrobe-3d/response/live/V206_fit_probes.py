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
        joint=np.asarray(surface["joint"]).reshape(count,-1);weight=np.asarray(surface["weight"]).reshape(count,-1);xyz=np.asarray(surface["vertices"]).reshape(count,3)[index];out=[]
        for j,w in zip(joint[index],weight[index]):
            if w>0:
                bind=np.asarray(mesh["binds"][j]).reshape(3,4);p=bind[:,:3]@xyz+bind[:,3];out.append([names[mesh["bones"][j]],round(float(w),8),*np.round(p,8).tolist()])
        return out
    raise IndexError(index)
def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(src.read_text());ids={b["index"]:i for i,b in enumerate(d["bones"])};names={b["index"]:b["name"] for b in d["bones"]}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)[::2]
    parts=d["parts"];moving=parts[:d["moving_count"]];geo={p:worldskin(d["meshes"][p],ids,tf)[0] for p in parts}
    pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    doc={"id":"V206","sha":d["sha"],"source_scenario":d["scenario"],"sample_count":len(tf),"probe_policy":"Topology vertex pairs sampled over all authored clips and crossfades; 92% of measured minimum. Intentional sub-0.20 mm attachment contacts remain covered by full BVH. Riding skirts, jacket vents and ruby drops receive explicit body, wing, crown, shoulder and opposite-side targets.","probes":[]}
    for a,b in pairs:
        A,B=geo[a],geo[b];cand=[]
        for frame in range(0,len(tf),16):
            if (A[frame].max(0)+.03<B[frame].min(0)).any() or (B[frame].max(0)+.03<A[frame].min(0)).any():continue
            dist,idx=cKDTree(B[frame]).query(A[frame])
            for j in np.argsort(dist)[:10]:
                if dist[j]<.03:cand.append((float(dist[j]),int(j),int(idx[j])))
        chosen=[]
        for _,j,k in sorted(cand):
            if any(np.linalg.norm(A[0,j]-A[0,old])<.006 for old in chosen):continue
            minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            if minimum<.0002:continue
            chosen.append(j);doc["probes"].append([a,b,j,k,round(minimum*.92,7),weighted_point(d["meshes"][a],j,names),weighted_point(d["meshes"][b],k,names),minimum])
            if len(chosen)==12:break
    required={
        "Turquoise crown":["Crescent","Bill","Brow and gaze","Throat and head","Nape feathers","Left ruby drop","Right ruby drop"],
        "Crescent":["Turquoise crown","Throat and head","Left ruby drop","Right ruby drop"],
        "Left riding skirt":["Right riding skirt","Joined legs and scaled ankles","Night jacket","Left coverts","Left fan 0","Left fan 4","Tail fan -1","Tail fan 0","Tail fan 1","Signal yellow"],
        "Left jacket vent":["Right jacket vent","Joined legs and scaled ankles","Night jacket","Left coverts","Left fan 0","Left fan 4","Tail fan -1","Tail fan 0","Tail fan 1"],
        "Right riding skirt":["Joined legs and scaled ankles","Night jacket","Right coverts","Right fan 0","Right fan 4","Tail fan -1","Tail fan 0","Tail fan 1","Signal yellow"],
        "Right jacket vent":["Joined legs and scaled ankles","Night jacket","Right coverts","Right fan 0","Right fan 4","Tail fan -1","Tail fan 0","Tail fan 1"],
        "Left ruby drop":["Crescent","Turquoise crown","Throat and head","Left standing collar","Left raised shoulder","Left coverts"],
        "Right ruby drop":["Crescent","Turquoise crown","Throat and head","Right standing collar","Right raised shoulder","Right coverts"],
    }
    covered={(row[0],row[1]) for row in doc["probes"]}
    for a,targets in required.items():
        A=geo[a]
        for b in targets:
            if (a,b) in covered:continue
            B=geo[b];best=(float("inf"),0,0)
            for frame in range(0,len(tf),8):
                dist,idx=cKDTree(B[frame]).query(A[frame]);j=int(np.argmin(dist));candidate=(float(dist[j]),j,int(idx[j]))
                if candidate[0]<best[0]:best=candidate
            _,j,k=best;minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            assert minimum>0
            doc["probes"].append([a,b,j,k,round(minimum*.92,7),weighted_point(d["meshes"][a],j,names),weighted_point(d["meshes"][b],k,names),minimum])
    assert doc["probes"];dst.write_text(json.dumps(doc,indent=2)+"\n");print("Fitted",len(doc["probes"]),"V206 guards")
if __name__=="__main__":main()
