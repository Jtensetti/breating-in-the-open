"""Rework V314 face only, from the exact authored GLB to a new trial path."""
from pathlib import Path
import numpy as np,sys,json
root,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(root/'src'))
from refine_nape_342 import decode,array,digest
from refine_gaze_631 import read_scalar,islands,linear
from copy_lod_clips import write
raw=(root/'rigged/V314.glb').read_bytes()
assert digest(raw)=='1d91712c2209df4e4c56c3f3e72597e48838a990fe6e71ec49c1f326bee961e9'
out.mkdir(parents=True,exist_ok=True)
target=out/'V314.glb'
assert not target.exists()
d,b=decode(raw)
old,check=decode(raw)
report={'source_sha256':digest(raw),'clips':[a['name'] for a in d['animations']],'triangles':sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives']),'sections':{}}
def gradient(t,a,z):
 t=np.clip(t,0,1)[:,None]
 return (1-t)*linear(a)+t*linear(z)
for name,n in [('Swept crest',55),('Brow and gaze',18),('Bill',3)]:
 node,=[u for u in d['nodes'] if u['name']==name]
 p,=d['meshes'][node['mesh']]['primitives']
 attrs=[p['attributes'][k] for k in ('POSITION','NORMAL','COLOR_0')]
 P,N,C=[array(d,b,a) for a in attrs]
 orig=P.copy();colors=C.copy()
 faces=read_scalar(d,b,p['indices']).reshape(-1,3)
 masks=islands(P,faces)
 assert len(masks)==n,(name,len(masks))
 for i,m in enumerate(masks):
  v=P[m].astype(float);x,y,z=v.T
  pivot=(v.max(0)+v.min(0))/2;side=np.sign(x.mean())
  transform=np.eye(3);offset=np.zeros(3)
  if name=='Swept crest':
   # Fan each feather upward from its own root and shorten the projecting tips.
   u=(z.max()-z)/np.ptp(z)
   pivot[2]=z.max()
   lift=np.clip((y.mean()-1.835)/.135,0,1)
   transform[1,2]=-(.026+.074*lift)
   transform[2,2]=.87
   copper=gradient(u,[184,77,32],[245,135,46])
   copper*=np.clip(.77+colors[m,0:1]*.45,.78,1.08)
   ink=gradient(u,[73,40,28],[29,24,28])
   t=np.where(colors[m].sum(1)<.06,1,np.clip((u-.69)/.18,0,1))[:,None]
   C[m]=(1-t)*copper+t*ink
  elif name=='Bill':
   pivot=np.array([0,1.841,.07]);transform=np.diag([.86,.94,.957])
   if i==1:
    u=(z-.07)/.265
    C[m]=gradient(u,[65,45,43],[25,23,30])*(.63+np.clip(colors[m,0:1]*4,0,.98))
   else:C[m]=linear([18,14,18])
  elif i in [0,6,7,10,11,17,8,9]:
   feather=i not in (8,9)
   X=side*x
   pivot=[side*X.min(),y.min(),z.max()]
   transform=np.diag([.55,.65,.87] if feather else [.9,.82,1])
   C[m]=gradient((X-X.min())/np.ptp(X),*[([246,171,97],[152,62,27]),([118,43,20],[189,78,27])][not feather])
  else:
   pivot=[side*.06,1.852,.102]
   transform[1,1]=.9
   transform[1,0]=.16*side
   if i in (1,15):
    transform[0,0]=1.20;transform[1,1]=1.045
    offset=[.001*side,0,.0026]
    C[m]=linear([12,10,16])
   elif i in (2,16):C[m]=gradient((y-y.min())/np.ptp(y),[255,164,45],[143,51,13])
   elif i in (4,13):
    offset=[.001*side,0,.004]
    C[m]=linear([255,248,225])
   elif i in (5,12):C[m]=gradient((y-y.min())/np.ptp(y),[169,74,37],[79,28,21])
   else:C[m]=linear([34,19,19])
  P[m]=(v-pivot)@transform.T+pivot+offset
  normals=N[m]@np.linalg.inv(transform)
  N[m]=normals/np.linalg.norm(normals,axis=1)[:,None]
 assert np.all(np.isfinite(P)) and np.all(C>=0) and np.all(C<=1)
 for key,f in [('min',np.min),('max',np.max)]:
  d['accessors'][attrs[0]][key]=old['accessors'][attrs[0]][key]=f(P,axis=0).tolist()
 for a in attrs:array(d,check,a)[:]=array(d,b,a)
 report['sections'][name]={'parts':n,'positions_changed':int(np.sum(np.any(P!=orig,axis=1))),'colors_changed':int(np.sum(np.any(C!=colors,axis=1))),'span_xyz_mm_before':(np.ptp(orig,axis=0)*1000).round(2).tolist(),'span_xyz_mm_after':(np.ptp(P,axis=0)*1000).round(2).tolist(),'max_displacement_mm':float(np.linalg.norm(P-orig,axis=1).max()*1000)}
write(target,d,b)
updated=target.read_bytes()
doc,bin2=decode(updated)
assert old==doc and bin2==check
report['candidate_sha256']=digest(updated)
report['binary_scope']='Only POSITION, NORMAL, COLOR_0 in the three sections and POSITION min/max changed. All other GLB fields and all other binary bytes verified equal.'
(out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
