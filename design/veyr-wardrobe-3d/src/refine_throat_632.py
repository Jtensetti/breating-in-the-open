"""Refit the Bell Founder's six pale lower-throat feather islands to the drawn corvid bib.
Remains an isolated exact-hash close trial; no animation, topology or UV changes.
"""
from pathlib import Path
import sys,struct,json
import numpy as np
from refine_nape_342 import decode,array,digest
from refine_gaze_631 import read_scalar,islands,linear
SOURCE='eb530e8e1c556b01cafd007acfb7ab70e689f0ac9b25e488370b9696660ea735'
def build(src,dst,report):
 raw=src.read_bytes();assert digest(raw)==SOURCE and src.resolve()!=dst.resolve()
 d,b=decode(raw);node,=[n for n in d['nodes'] if n['name']=='Nape feathers']
 pr,=d['meshes'][node['mesh']]['primitives'];pa,na,ca=[pr['attributes'][k] for k in ('POSITION','NORMAL','COLOR_0')]
 P,N,C=[array(d,b,i) for i in [pa,na,ca]];p0=P.copy();c0=C.copy()
 faces=read_scalar(d,b,pr['indices']).reshape(-1,3)
 records=[]
 for mask in islands(P,faces):
  v=P[mask].copy();col=C[mask].mean(0);center=v.mean(0)
  # Exact source: six separate high-value feathers, on the low front throat.
  if not (col[0]>.25 and center[1]<1.72 and center[2]>.03):continue
  # Anchor the root centroid on the upper edge; compress lateral blade width.
  # A subtly stepped length profile keeps the throat pointed rather than tooth-like.
  root=v[v[:,1]>=np.quantile(v[:,1],.78)].mean(0)
  tier=int(np.argmin(np.abs(np.array([.019,.049,.074])-abs(center[0]))))
  scale=np.array([.78,.99 if tier==0 else .90 if tier==1 else .86,.95])
  P[mask]=root+(v-root)*scale
  # Charcoal slate at rooted top, greyer distal tips. Preserve the existing
  # source variation in a subtle manner rather than using a flat colour.
  u=(v[:,1].max()-v[:,1])/max(np.ptp(v[:,1]),1e-9)
  root_colour=linear([52+4*tier,58+3*tier,77+2*tier]);tip_colour=linear([119+3*tier,120+3*tier,133+3*tier])
  variation=np.clip(C[mask].mean(1)/col.mean(),.7,1.3)
  C[mask]=((1-u[:,None])*root_colour+u[:,None]*tip_colour)*variation[:,None]
  normal=N[mask]/scale;N[mask]=normal/np.linalg.norm(normal,axis=1)[:,None]
  records.append({'side':'left' if center[0]>0 else 'right','tier':tier,'vertices':int(mask.sum()),'root_m':root.tolist(),'scale':scale.tolist(),'max_displacement_mm':float(np.linalg.norm(P[mask]-v,axis=1).max()*1000)})
 assert len(records)==6 and sorted(r['tier'] for r in records)==[0,0,1,1,2,2]
 d['accessors'][pa]['min']=P.min(0).tolist();d['accessors'][pa]['max']=P.max(0).tolist()
 jp=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();jp+=b' '*((-len(jp))%4);assert len(b)%4==0
 payload=struct.pack('<4sII',b'glTF',2,28+len(jp)+len(b))+struct.pack('<I4s',len(jp),b'JSON')+jp+struct.pack('<I4s',len(b),b'BIN\0')+b
 dst.write_bytes(payload);report.write_text(json.dumps({'source_sha256':SOURCE,'candidate_sha256':digest(payload),'islands':records,'changed_positions':int(np.sum(np.linalg.norm(P-p0,axis=1)>1e-7)),'changed_colors':int(np.sum(np.linalg.norm(C-c0,axis=1)>1e-7)),'scope':'Nape feathers POSITION NORMAL COLOR_0 plus POSITION bounds; no skin/animation/topology changes'},indent=2)+'\n')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
