"""Fit skin-weighted S106 crest-feather clearance probes from a Godot capture.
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
 parts=d['parts'];moving=parts[:int(d['moving_count'])]
 assert d['id']=='S106' and len(parts)==43 and len(moving)==1 and d['sha']=='01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3'
 geo={p:worldskin(d['meshes'][p],ids,tf)[0] for p in parts}
 pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
 doc={'id':'S106','sha':d['sha'],'sample_count':len(tf),'probe_policy':'Three separated pairs per nearby crest/named-section surface pair. Sample every eighth authored pose, evaluate candidate distance over all authored poses, use 75% of measured minimum. Head, nape and collar pairs use a 120 mm search envelope; other distant (over 45 mm) pairs remain in the full BVH audit.','probes':[]}
 for a,b in pairs:
  A,B=geo[a],geo[b]
  limit=.18 if b in ('Bill','Brow and gaze','Throat and head','Nape feathers','Flared collar') else .06
  dynamic=np.array([any(t[0]=='crest' and t[1]>=.1 for t in weighted_point(d['meshes'][a],j,names)) for j in range(len(A[0]))])
  candidates=[]
  for i in range(0,len(tf),8):
   if (np.max(A[i],axis=0)+limit<np.min(B[i],axis=0)).any() or (np.max(B[i],axis=0)+limit<np.min(A[i],axis=0)).any():continue
   dist,idx=cKDTree(B[i]).query(A[i])
   for j in np.argsort(dist):
    if dist[j]>=limit:break
    if dynamic[j]:candidates.append((float(dist[j]),int(j),int(idx[j])))
  selected=[]
  for dmin,j,k in sorted(candidates):
   if any(np.linalg.norm(A[0,j]-A[0,v])<.025 for v in selected):continue
   base_min=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
   if base_min<.00015:continue
   selected.append(j)
   doc['probes'].append([a,b,j,k,round(base_min*.75,7),weighted_point(d['meshes'][a],j,names),weighted_point(d['meshes'][b],k,names),base_min])
   if len(selected)==3:break
  if selected:print(a,b,len(selected),flush=True)
 assert doc['probes']
 dst.write_text(json.dumps(doc,indent=2)+'\n')
 print('Fitted',len(doc['probes']),'point pairs',flush=True)
if __name__=='__main__':main()

