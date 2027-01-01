"""Fit conservative point guards from exact imported V108 named geometry."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin
def weighted_point(mesh,index,names):
 for surface in mesh['surfaces']:
  count=len(surface['vertices'])//3
  if index>=count:index-=count;continue
  joint=np.asarray(surface['joint']).reshape(count,-1);weight=np.asarray(surface['weight']).reshape(count,-1);xyz=np.asarray(surface['vertices']).reshape(count,3)[index];out=[]
  for j,w in zip(joint[index],weight[index]):
   if w>0:
    bind=np.asarray(mesh['binds'][j]).reshape(3,4);p=bind[:,:3]@xyz+bind[:,3];out.append([names[mesh['bones'][j]],round(float(w),8),*np.round(p,8).tolist()])
  return out
 raise IndexError(index)
def main():
 src,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);d=json.loads(src.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])};names={b['index']:b['name'] for b in d['bones']}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)[::2];parts=d['parts'];A=worldskin(d['meshes']['cape'],ids,tf)[0]
 doc={'id':'V108','sha':d['sha'],'source_scenario':d['scenario'],'sample_count':len(tf),'probe_policy':'Up to twelve spatially separated exact-topology cape/obstacle vertex pairs, discovered every sixteenth authored pose, re-evaluated over all 809 authored poses and guarded at 85% of measured minimum. Intentional contacts below 0.20 mm are excluded; the independent full-section BVH remains authoritative for sampled overlap state.','probes':[]}
 for b in parts[1:]:
  B=worldskin(d['meshes'][b],ids,tf)[0];cand=[]
  for frame in range(0,len(tf),16):
   if (A[frame].max(0)+.035<B[frame].min(0)).any() or (B[frame].max(0)+.035<A[frame].min(0)).any():continue
   dist,idx=cKDTree(B[frame]).query(A[frame])
   for j in np.argsort(dist)[:16]:
    if dist[j]<.035:cand.append((float(dist[j]),int(j),int(idx[j])))
  chosen=[]
  for _,j,k in sorted(cand):
   if any(np.linalg.norm(A[0,j]-A[0,old])<.006 for old in chosen):continue
   minimum=float(np.linalg.norm(A[:,j]-B[:,k],axis=1).min())
   if minimum<.0002:continue
   chosen.append(j);doc['probes'].append(['cape',b,j,k,round(minimum*.85,7),weighted_point(d['meshes']['cape'],j,names),weighted_point(d['meshes'][b],k,names),minimum])
   if len(chosen)==12:break
 assert doc['probes'];dst.write_text(json.dumps(doc,indent=2)+'\n');print('Fitted',len(doc['probes']),'V108 topology-derived point guards')
if __name__=='__main__':main()
