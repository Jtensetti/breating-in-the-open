"""Fit 30 mm spaced guard probes from the authored half of a gust capture.

Run with Python, SciPy and NumPy. The sampled distances are engineering
thresholds. BVH tests measure the resulting intersections independently.
"""
import sys
from audit_hair_stress import worldskin
from scipy.spatial import cKDTree
import json,numpy as np
from pathlib import Path
SELECTION={
'112':['Woven Y','Left back waistcoat','Right back waistcoat'],
'131':['Moss binding','Shoulders and continuous sleeves'],
'132':['Nape','Shoulders and continuous sleeves','Left long ear','Right long ear'],
'141':['Indigo mantle'],
'142':['Single shoulder mantle']}
def pt(m,idx):
 for s in m['surfaces']:
  count=len(s['vertices'])//3
  if idx>=count:idx-=count;continue
  j=np.array(s['joint']).reshape(count,-1);w=np.array(s['weight']).reshape(count,-1)
  xyz=np.array(s['vertices']).reshape(count,3)[idx]
  ret=[]
  for k,weight in zip(j[idx],w[idx]):
   if weight>0:
    b=np.array(m['binds'][k]).reshape(3,4)
    point=b[:,:3]@xyz+b[:,3];ret.append([names[m['bones'][k]],round(float(weight),8),*np.round(point,8).tolist()])
  return ret
 raise ValueError(idx)
def closest(hair,obstacle,k):
 ds=[]
 for i,h in enumerate(hair):
  x=np.percentile(h[:,1],70)
  dist,idx=cKDTree(obstacle[i]).query(h)
  choices=np.where(h[:,1]<=x,dist,np.inf).argsort()[:32]
  for j in choices:ds.append([float(dist[j]),int(j),int(idx[j]),i])
 pairs=[]
 for d,j,l,i in sorted(ds):
  if any(np.linalg.norm(hair[0,j]-hair[0,o[1]])<.03 for o in pairs):continue
  delta=hair[:,j]-obstacle[:,l]
  dmin=float(np.linalg.norm(delta,axis=1).min())
  pairs.append((dmin,j,l,i))
  if len(pairs)>=k:break
 return pairs
doc={}
for path in sorted(Path(sys.argv[1]).glob('*.json')):
 if path.stem not in SELECTION:continue
 d=json.loads(path.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])}; names={b['index']:b['name'] for b in d['bones']}
 tf=np.fromfile(path.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[::32]
 parts=d['parts'];hair,hf=worldskin(d['meshes'][parts[0]],ids,tf)
 print(path,flush=True)
 doc[path.stem]={'sha':d['sha'],'moving':parts[0],'probes':[]}
 for name in SELECTION[path.stem]:
  obs,of=worldskin(d['meshes'][name],ids,tf)
  for dist,j,l,i in closest(hair,obs,5 if len(SELECTION[path.stem])==1 else 2):
   print(name,dist,j,l,i)
   doc[path.stem]['probes'].append([name,j,l,round(dist*.70,7),pt(d['meshes'][parts[0]],j),pt(d['meshes'][name],l)])
assert set(doc)==set(SELECTION)
Path(sys.argv[2]).write_text(json.dumps(doc,indent=2)+'\n')
