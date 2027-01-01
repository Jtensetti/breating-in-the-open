from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree
def nearest(a,b):return float(cKDTree(b).query(a)[0].min()*1000)
def main():
    src,pose,out=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(src.read_text());base=json.loads(pose.read_text());samples=d["samples"];action=[i for i,r in enumerate(samples) if r[0]=="action_V115_drive"];assert len(action)==129
    ids={b["index"]:i for i,b in enumerate(d["bones"])};tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4);poses=np.ravel([[i*2,i*2+1] for i in action])
    names=["Left cupped ear","Right cupped ear","Ice goggles","Guard hair and throat","Padded hood","Cropped split jacket","White tipped brush","Joined seat and folded trousers"]
    geo={n:worldskin(d["meshes"][n],ids,tf[poses]) for n in names};pairs=[]
    for ear in names[:2]:
        for target in names[2:5]:pairs.append((ear,target))
    clearance={}
    for a,b in pairs:
        va,fa=geo[a];vb,fb=geo[b];rows=[]
        for live in (0,1):
            vals=[nearest(va[2*f+live],vb[2*f+live]) for f in range(129)];hits=sum(bool(tree(va[2*f+live],fa).overlap(tree(vb[2*f+live],fb))) for f in range(129));rows.append({"minimum_mm":min(vals),"frame_60hz":int(np.argmin(vals)),"intersection_frames":hits})
        clearance[a+" / "+b]={"authored":rows[0],"live":rows[1]}
    protected=names[2:];delta=max(float(np.linalg.norm(geo[n][0][::2]-geo[n][0][1::2],axis=2).max()*1000) for n in protected)
    brush=geo["White tipped brush"][0];jacket=geo["Cropped split jacket"][0];bj=[]
    for live in (0,1):bj.append(sum(bool(tree(brush[2*f+live],geo["White tipped brush"][1]).overlap(tree(jacket[2*f+live],geo["Cropped split jacket"][1]))) for f in range(129)))
    report={"id":"V115","clip":"action_V115_drive","frames_60hz":129,"sha256":d["sha"],"ear_clearance":clearance,"brush_jacket_intersection_frames":{"authored":bj[0],"live":bj[1]},"source_30hz":base["action_V115_drive"],"ownership":{"live":["ear_tip.L","ear_tip.R"],"animator":"brush, ear roots, hood, goggles, jacket, seat, body","max_protected_vertex_delta_mm":delta},"headrest_note":"The GLB contains a Seat control but no headrest mesh; hood-to-headrest clearance cannot be measured from these bytes.","scope":"Discrete exact-topology 60 Hz action evidence; no continuous collision or vehicle/headrest claim."}
    assert delta<0.0001 and bj[0]==bj[1];out.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"frames":129,"protected_delta_mm":delta,"brush_jacket":bj},indent=2))
if __name__=="__main__":main()
