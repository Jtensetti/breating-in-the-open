"""Measure the two gold swallows in rear projection through the actual Godot
mount action. The flatness and clearance are geometry measures, not a human
recognition score or a rendered target camera measurement."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def audit(path):
 d=json.loads(path.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])}
 tf=np.fromfile(path.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
 frames=[i for i,r in enumerate(d['samples']) if r[0]=='action_421_mount'];assert len(frames)==129
 selection=np.array([[i*2,i*2+1] for i in frames]).reshape(-1)
 rows={}
 for side in ('Left','Right'):
  emblem,ef=worldskin(d['meshes'][side+' embroidered swallow'],ids,tf[selection])
  garment,gf=worldskin(d['meshes'][side+' split coat skirt'],ids,tf[selection])
  S=np.linalg.svd(emblem[:,:,[0,1]]-emblem[:,:,[0,1]].mean(1,keepdims=True),compute_uv=False)
  projected=S[:,0]*S[:,1]/(S[0,0]*S[0,1])
  plane=np.linalg.svd(emblem-emblem.mean(1,keepdims=True),compute_uv=False)[:,2]/np.sqrt(emblem.shape[1])*1000
  gap=[]
  for e,g in zip(emblem,garment):
   t=tree(g,gf);gap.append(min(t.find_nearest(tuple(v))[-1] for v in e)*1000)
  gap=np.array(gap)
  rows[side]={'mount_frames':len(frames),'projection_min_authored':float(projected[::2].min()),'projection_min_live':float(projected[1::2].min()),'max_absolute_projection_change':float(np.abs(projected[::2]-projected[1::2]).max()),'plane_rms_max_authored_mm':float(plane[::2].max()),'plane_rms_max_live_mm':float(plane[1::2].max()),'emblem_to_garment_vertex_surface_min_authored_mm':float(gap[::2].min()),'emblem_to_garment_vertex_surface_min_live_mm':float(gap[1::2].min())}
 return {'scenario':d['scenario'],'sha256':d['sha'],'rows':rows}
if __name__=='__main__':
 root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);d={s:audit(root/('final-'+s)/'421.json') for s in ('still','gust','reverse')};out.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d),flush=True)
 assert all(r['emblem_to_garment_vertex_surface_min_live_mm']>0 for m in d.values() for r in m['rows'].values())
