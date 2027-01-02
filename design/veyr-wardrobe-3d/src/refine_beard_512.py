"""Hash-pinned beard shoulder clearance trial, not an approved close replacement."""
from pathlib import Path
import argparse,struct,json
import numpy as np
from refine_nape_342 import decode,array,digest
TAILORED='e292c2e6bc9fc8804c2de127c11366488390da0ab51ab4f9d2d29ff2d34adf87'
EXPECTED='85dfdab9218c89a549436f06aae34238b73df364a1eb29e16ed1e50c5cc0f9a9'
def build(source,out,report,lift=.021,taper=.16,cutoff=1.650,width=.078,forward=.035,tailored=False):
    raw=source.read_bytes();expected=TAILORED if tailored else EXPECTED;assert digest(raw)==expected and not out.exists()
    doc,buf=decode(raw);node,=[n for n in doc['nodes'] if n['name']=='Forks of grey beard']
    assert not (set(node)&{'matrix','translation','rotation','scale'})
    at=doc['meshes'][node['mesh']]['primitives'][0]['attributes'];pa,na=at['POSITION'],at['NORMAL']
    p,n=array(doc,buf,pa),array(doc,buf,na);old=p.astype(float).copy()
    # Blender Z is glTF Y. Smoothstep progressively lifts and tapers the
    # lower locks; upper locks, roots, all other meshes and animation are untouched.
    t=np.clip((cutoff-old[:,1])/width,0,1);s=t*t*(3-2*t)
    ds=np.where((t>0)&(t<1),-6*t*(1-t)/width,0.)
    scale=1-taper*s;dy=1+lift*ds;assert min(dy)>.25
    p[:,0]=old[:,0]*scale;p[:,1]=old[:,1]+lift*s;p[:,2]=old[:,2]+forward*s
    # Analytic inverse transpose of the local world-coordinate Jacobian.
    hit=s>0;norm=n[hit].astype(float);norm[:,0]/=scale[hit];norm[:,1]=(norm[:,1]+taper*old[hit,0]*ds[hit]*norm[:,0]-forward*ds[hit]*norm[:,2])/dy[hit]
    n[hit]=norm/np.linalg.norm(norm,axis=1)[:,None]
    doc['accessors'][pa]['min']=p.min(0).tolist();doc['accessors'][pa]['max']=p.max(0).tolist()
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    data=struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    rec={'source_sha256':expected,'candidate_sha256':digest(data),'position_accessor':pa,'normal_accessor':na,'affected_vertices':int(hit.sum()),'peak_displacement_mm':float(np.linalg.norm(p-old,axis=1).max()*1000),'lift_parameter_mm':lift*1000,'taper_parameter':taper,'cutoff_m':cutoff,'width_m':width,'forward_parameter_mm':forward*1000,'unchanged':'all non-beard positions, indices, materials, UVs, weights, joints, animations; bounds updated only for the beard; inverse-transpose transformed normals'}
    report.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('out',type=Path);a.add_argument('report',type=Path);a.add_argument('--lift',type=float,default=.021);a.add_argument('--taper',type=float,default=.16);a.add_argument('--cutoff',type=float,default=1.650);a.add_argument('--width',type=float,default=.078);a.add_argument('--forward',type=float,default=.035);a.add_argument('--tailored',action='store_true');p=a.parse_args();build(p.source,p.out,p.report,p.lift,p.taper,p.cutoff,p.width,p.forward,p.tailored)
