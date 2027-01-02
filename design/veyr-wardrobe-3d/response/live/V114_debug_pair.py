"""Print exact authored-empty/candidate-overlap frames for the crest/collar pair."""
from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

src=Path(sys.argv[sys.argv.index("--")+1]);d=json.loads(src.read_text())
ids={b["index"]:i for i,b in enumerate(d["bones"])}
tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
a,b="Swept crest","Shield collar"
geo={p:worldskin(d["meshes"][p],ids,tf) for p in (a,b)}
for frame,sample in enumerate(d["samples"]):
    hits=[]
    for pose in (frame*2,frame*2+1):
        hits.append(set(tree(geo[a][0][pose],geo[a][1]).overlap(tree(geo[b][0][pose],geo[b][1]))))
    if not hits[0] and hits[1]:
        distances={}
        for crest_tri,collar_tri in sorted(hits[1]):
            crest_vertices=list(geo[a][1][crest_tri]);collar_vertices=list(geo[b][1][collar_tri])
            distances[f"{crest_tri}/{collar_tri}"]={"vertices":[crest_vertices,collar_vertices],"nearest":[]}
            for pose in (frame*2,frame*2+1):
                delta=geo[a][0][pose,crest_vertices,None]-geo[b][0][pose,None,collar_vertices]
                distances[f"{crest_tri}/{collar_tri}"]["nearest"].append(float(np.linalg.norm(delta,axis=2).min()))
        print(sample[:5],sorted(hits[1])[:20],distances)
