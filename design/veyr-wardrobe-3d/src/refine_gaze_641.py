"""Refit the Channel Pilot's six overhanging pale brow feathers and two ridges.
Conservative exact-hash close trial: preserve the eyes, bill, rig, UVs and clips.
"""
from pathlib import Path
import sys,struct,json
import numpy as np
from refine_nape_342 import decode,array,digest
from refine_gaze_631 import read_scalar,islands,linear
SOURCE='d831ebaf5e22548e005a92e25bfb5d207de67ec4afcc5c59a9548adadec0fa61'
def build(src,dst,report):
 raw=src.read_bytes();assert digest(raw)==SOURCE and src.resolve()!=dst.resolve()
 d,b=decode(raw);node,=[n for n in d['nodes'] if n['name']=='Brow and gaze'];pr,=d['meshes'][node['mesh']]['primitives']
 pa,na,ca=[pr['attributes'][k] for k in ('POSITION','NORMAL','COLOR_0')]
 P,N,C=[array(d,b,i) for i in [pa,na,ca]];p0=P.copy();c0=C.copy()
 faces=read_scalar(d,b,pr['indices']).reshape(-1,3)
 records=[]
 for i,mask in enumerate(islands(P,faces)):
  v=P[mask].copy();side=1 if v[:,0].mean()>0 else -1;x=v[:,0]*side
  if i in (0,6,7,10,11,17):
   assert x.max()>.10 and v[:,1].mean()>1.90
   root=np.array([side*x.min(),v[:,1].min(),v[:,2].max()]);scale=np.array([.70,.84,.92])
   u=np.clip((x-x.min())/np.ptp(x),0,1)
   C[mask]=(1-u[:,None])*linear([76,69,67])+u[:,None]*linear([31,32,41])
   label='swept slate brow feather'
  elif i in (8,9):
   assert x.max()>.08 and v[:,1].mean()>1.90
   root=np.array([side*x.min(),v[:,1].min(),v[:,2].max()]);scale=np.array([.83,.77,1.0])
   u=np.clip((x-x.min())/np.ptp(x),0,1)
   C[mask]=(1-u[:,None])*linear([112,105,95])+u[:,None]*linear([50,51,59])
   label='orbital ridge'
  else:continue
  P[mask]=root+(v-root)*scale
  normals=N[mask]/scale;N[mask]=normals/np.linalg.norm(normals,axis=1)[:,None]
  records.append({'island':i,'side':side,'label':label,'vertices':int(mask.sum()),'scale':scale.tolist(),'max_displacement_mm':float(np.linalg.norm(P[mask]-v,axis=1).max()*1000)})
 assert len(records)==8
 d['accessors'][pa]['min']=P.min(0).tolist();d['accessors'][pa]['max']=P.max(0).tolist()
 j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);assert len(b)%4==0
 payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 dst.write_bytes(payload);report.write_text(json.dumps({'source_sha256':SOURCE,'candidate_sha256':digest(payload),'islands':records,'changed_positions':int(np.sum(np.linalg.norm(P-p0,axis=1)>1e-7)),'changed_colors':int(np.sum(np.linalg.norm(C-c0,axis=1)>1e-7)),'source_brow_span_mm':float(np.ptp(p0[:,0])*1000),'candidate_brow_span_mm':float(np.ptp(P[:,0])*1000),'scope':'Brow and gaze POSITION NORMAL COLOR_0 plus POSITION bounds; no skin/animation/topology changes'},indent=2)+'\n')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
