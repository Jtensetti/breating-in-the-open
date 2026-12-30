"""Exact-source trial relief of the relay courier's front saddle insert.

The existing exported hip-bound insert intersects the right split skirt on
mount frames 26–37. Fit a small, smooth, symmetric depression in the front
insert only. Keep the rear, side and waist hems unchanged. No animation, index,
weight, UV or material buffers are rewritten. Never replace the approved rig.
"""
from pathlib import Path
import argparse,struct,json,hashlib
import numpy as np
from refine_nape_342 import decode,array,digest

EXPECTED='f4d45bec612c457214586664f6e5eb40a09212b3f90af33e58951e1acc2f9c73'

def field(p,depth):
    # glTF coordinates: X side, Y up, positive Z forward. Compact C1 bell
    # at the front mid-hip; smooth front-only gate avoids the rear surface.
    x,y,z=p.T
    r2=(x/.136)**2+((y-1.081)/.111)**2
    gate=np.clip((z-.024)/.045,0,1)
    return depth*np.maximum(0,1-r2)**2*gate**2*(3-2*gate)

def build(source,out,report,depth):
    raw=source.read_bytes();assert digest(raw)==EXPECTED
    assert source.resolve()!=out.resolve() and not out.exists()
    doc,buf=decode(raw)
    node,=[n for n in doc['nodes'] if n['name']=='Cream saddle breeches']
    prim,=doc['meshes'][node['mesh']]['primitives']
    pa,na=prim['attributes']['POSITION'],prim['attributes']['NORMAL']
    pos,norm=array(doc,buf,pa),array(doc,buf,na)
    assert (pa,na,len(pos))==(22,23,145)
    old=pos.astype(float);delta=field(old,depth)
    affected=delta>1e-8
    pos[affected,2]-=delta[affected]
    # The Jacobian of (x,y,z-f) updates each affected exported normal via
    # inverse transpose; split vertices at identical positions stay coherent.
    eps=1e-6;grad=np.stack([(field(old+np.eye(3)[i]*eps,depth)-field(old-np.eye(3)[i]*eps,depth))/(2*eps) for i in range(3)],axis=1)
    J=np.broadcast_to(np.eye(3),(len(pos),3,3)).copy();J[:,2,:]-=grad
    assert np.min(np.linalg.det(J))>.33,'too aggressive deformation'
    N=np.linalg.solve(J[affected].transpose(0,2,1),norm[affected,:,None])[:,:,0]
    norm[affected]=N/np.linalg.norm(N,axis=1)[:,None]
    doc['accessors'][pa]['min']=pos.min(0).tolist();doc['accessors'][pa]['max']=pos.max(0).tolist()
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload)
    rec={'source_sha256':EXPECTED,'candidate_sha256':digest(payload),'section':node['name'],'position_accessor':pa,'normal_accessor':na,'changed_positions':int(affected.sum()),'peak_inset_mm':float(delta.max()*1000),'parameter_depth_mm':depth*1000,'minimum_jacobian_determinant':float(np.linalg.det(J).min()),'scope':'Front-only smooth scalar deformation. Remaining position, normal, indices, weights, animation, UV and material bytes unchanged.'}
    report.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('report',type=Path);p.add_argument('--depth-mm',type=float,default=16)
    a=p.parse_args();assert 0<a.depth_mm<=42
    build(a.source,a.out,a.report,a.depth_mm/1000)
