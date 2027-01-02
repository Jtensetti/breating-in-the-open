"""Fit skin-weighted 342 joint cloak, sash and membrane contact probes from an actual Godot capture.
Distance margins are conservative sample-derived engineering parameters, not
triangle intersection proof. The separate Blender audit is authoritative for
the sampled mesh intersections."""
from pathlib import Path
import json,sys,itertools
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin

def weighted_point(m,idx,names):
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
def main():
 src,dst=map(Path,sys.argv[1:]);d=json.loads(src.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])};names={b['index']:b['name'] for b in d['bones']}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[::2]
 parts=d['parts'];moving=parts[:6]
 geo={p:worldskin(d['meshes'][p],ids,tf)[0] for p in parts}
 pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[6:]))
 doc={'id':'342','sha':d['sha'],'sample_count':len(tf),'probe_policy':'Three separated pairs per nearby named surface pair. Sample every eighth authored pose, evaluate candidate distance over all authored poses, use 75% of measured minimum. Distant (over 40 mm) pairs excluded from guard but retained in BVH audit.','probes':[]}
 for a,b in pairs:
  A,B=geo[a],geo[b]
  candidates=[]
  for i in range(0,len(tf),8):
   if (np.max(A[i],axis=0)+.04<np.min(B[i],axis=0)).any() or (np.max(B[i],axis=0)+.04<np.min(A[i],axis=0)).any():continue
   dist,idx=cKDTree(B[i]).query(A[i])
   for j in np.argsort(dist)[:16]:
    if dist[j]<.04:candidates.append((float(dist[j]),int(j),int(idx[j])))
  selected=[]
  for dmin,j,k in sorted(candidates):
   if any(np.linalg.norm(A[0,j]-A[0,v])<.025 for v in selected):continue
   base_min=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
   if base_min<.00015:continue
   selected.append(j)
   doc['probes'].append([a,b,j,k,round(base_min*.75,7),weighted_point(d['meshes'][a],j,names),weighted_point(d['meshes'][b],k,names),base_min])
   if len(selected)==3:break
  if selected:print(a,b,len(selected),flush=True)
 # Two reverse-wind samples in the first 2-degree cape trial introduced
 # actual intersections at cape triangle 502 and sleeve 295/296/305/306/307.
 # Expand to edge-sharing triangles (within 0.05 mm coincident position), and
 # serialize actual skin-weighted triangles, not a garment bounding sphere.
 doc['patch']={'reason':'Reverse-wind launch 20 and crossfade 259 created cape/sleeve contacts in first trial; inspect the negative evidence.','a':'Left leaf cape','b':'Left brocade sleeve','triangles_a':[],'triangles_b':[]}
 for key,name,indices in [('triangles_a',doc['patch']['a'],[502]),('triangles_b',doc['patch']['b'],[295,296,305,306,307])]:
  xyz,faces=worldskin(d['meshes'][name],ids,tf[:1])
  faces=np.array(faces)
  rounded=np.round(xyz[0,faces]*20000).astype(int)
  seeds={tuple(v) for i in indices for v in rounded[i]}
  chosen=sorted(set(indices)|{i for i,t in enumerate(rounded) if sum(tuple(v) in seeds for v in t)>=2})
  for i in chosen:doc['patch'][key].append({'index':i,'vertices':[weighted_point(d['meshes'][name],int(k),names) for k in faces[i]]})
 assert len(doc['patch']['triangles_a'])==4 and len(doc['patch']['triangles_b'])==10
 assert doc['probes']
 dst.write_text(json.dumps(doc,indent=2)+'\n')
 print('Fitted',len(doc['probes']),'point pairs',flush=True)
if __name__=='__main__':main()
