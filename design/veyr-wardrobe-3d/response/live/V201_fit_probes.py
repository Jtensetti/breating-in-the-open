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
    required=[("Left streaming ribbon","Combed hair"),("Left streaming ribbon","Left long ear"),("Left streaming ribbon","Ochre brim"),("Left streaming ribbon","Shoulders and continuous sleeves"),("Left streaming ribbon","Jacket point"),("Right streaming ribbon","Combed hair"),("Right streaming ribbon","Right long ear"),("Right streaming ribbon","Ochre brim"),("Right streaming ribbon","Shoulders and continuous sleeves"),("Right streaming ribbon","Jacket point")]
    doc={"id":"V201","sha":d["sha"],"source_scenario":d["scenario"],"sample_count":len(tf),"required_pairs":[" / ".join(p) for p in required],"probe_policy":"Topology vertex pairs sampled over all authored clips and crossfades; guards use 88% of measured minimum. Intentional sub-0.20 mm seam contacts remain covered by full BVH.","probes":[]}
    def fit_pair(a,b,required_pair=False):
        A,B=geo[a],geo[b];cand=[]
        for frame in range(0,len(tf),16):
            if not required_pair and ((A[frame].max(0)+.03<B[frame].min(0)).any() or (B[frame].max(0)+.03<A[frame].min(0)).any()):continue
            dist,idx=cKDTree(B[frame]).query(A[frame])
            for j in np.argsort(dist)[:10]:
                if required_pair or dist[j]<.03:cand.append((float(dist[j]),int(j),int(idx[j])))
        chosen=[]
        for _,j,k in sorted(cand):
            if any(np.linalg.norm(A[0,j]-A[0,old])<.006 for old in chosen):continue
            minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
            if minimum<.0002:continue
            chosen.append(j);doc["probes"].append([a,b,j,k,round(minimum*.88,7),weighted_point(d["meshes"][a],j,names),weighted_point(d["meshes"][b],k,names),minimum])
            if len(chosen)==(3 if required_pair else 6):break
        return len(chosen)
    for a,b in pairs:fit_pair(a,b)
    for a,b in required:
        before=len(doc["probes"]);fit_pair(a,b,True);assert len(doc["probes"])>before,(a,b)
    # Exact-BVH negative-control review located a very narrow right-ribbon /
    # ochre-brim sweep corridor.  These topology-stable vertex pairs bracket
    # triangles 86--89 of the ribbon against triangles 41--43 of the brim.
    # Keep 0.1% below the minimum authored separation across every clip so an
    # untouched animator pose cannot be rejected, while the real overdrive
    # intersection crosses the guard before it reaches the brim.
    for j,k in ((85,22),(87,22),(85,64),(85,63)):
        minimum=float(np.linalg.norm(geo["Right streaming ribbon"][:,j]-geo["Ochre brim"][:,k],axis=1).min())
        doc["probes"].append(["Right streaming ribbon","Ochre brim",j,k,round(minimum*.999,7),weighted_point(d["meshes"]["Right streaming ribbon"],j,names),weighted_point(d["meshes"]["Ochre brim"],k,names),minimum,"exact_bvh_brim_corridor"])
    assert doc["probes"];dst.write_text(json.dumps(doc,indent=2)+"\n");print("Fitted",len(doc["probes"]),"V201 guards")
if __name__=="__main__":main()
