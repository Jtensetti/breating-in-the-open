"""Experimental, exact-source correction to one left-side silver hair wisp.

Preserves all original skins, animation buffers, indices, embedded wing image,
material and UV bytes. Writes to an explicit NEW path, never rigged/342.glb.
The trial reduces the long nape strand's tip about its root plane. Three split
tip vertices get identical positions. Normals of the affected root/tip island
use the inverse transpose of the local axial contraction.
"""
from pathlib import Path
import struct,hashlib,json,argparse
import numpy as np
EXPECTED='1748811010770e82f3ba8294c37b90424ca6d0f4f3ed595b5cc34a92fb85a5ac'
TIP=np.array([.10494153946638107,1.548134684562683,-.05821476876735687])
ROOTS=np.array([[.095041,1.606165,-.031895],[.094127,1.607146,-.029383],[.093468,1.602988,-.032545]])
def digest(b):return hashlib.sha256(b).hexdigest()
def decode(raw):
    magic,version,length=struct.unpack_from('<4sII',raw)
    assert magic==b'glTF' and version==2 and length==len(raw)
    n,kind=struct.unpack_from('<I4s',raw,12);assert kind==b'JSON'
    doc=json.loads(raw[20:20+n])
    ln,kind=struct.unpack_from('<I4s',raw,20+n);assert kind==b'BIN\0' and 28+n+ln==len(raw)
    return doc,bytearray(raw[28+n:])
def array(doc,b,index):
    a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and a['type']=='VEC3' and not a.get('sparse')
    assert v.get('byteStride',12)==12
    offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=offset).reshape(-1,3)
def build(source,out,report,factor):
    raw=source.read_bytes();assert digest(raw)==EXPECTED,'unexpected source GLB'
    assert source.resolve()!=out.resolve() and not out.exists(),'the destination must be new'
    doc,buf=decode(raw)
    node,=[n for n in doc['nodes'] if n['name']=='Silver hair and topknot']
    primitive=doc['meshes'][node['mesh']]['primitives'][0]
    pa,na=primitive['attributes']['POSITION'],primitive['attributes']['NORMAL']
    pos=array(doc,buf,pa);normal=array(doc,buf,na)
    tip=np.linalg.norm(pos-TIP,axis=1)<.000003;assert sum(tip)==3
    root=np.zeros(len(pos),dtype=bool)
    for point in ROOTS:root|=np.linalg.norm(pos-point,axis=1)<.000003
    assert len(np.unique(pos[root],axis=0))==3
    before=pos[tip].copy()
    center=np.unique(pos[root],axis=0).mean(0,dtype=np.float64)
    axis=TIP-center;length=np.linalg.norm(axis);axis/=length
    # Contraction parallel to the hair fibre, with its root plane unchanged.
    pos[tip]=center+(before-center)*factor
    transform=np.eye(3)+(factor-1)*np.outer(axis,axis)
    affected=tip|root
    old_lengths=np.linalg.norm(normal[affected],axis=1);assert np.min(old_lengths)>.9
    N=normal[affected]@np.linalg.inv(transform)
    normal[affected]=N/np.linalg.norm(N,axis=1)[:,None]
    doc['accessors'][pa]['min']=pos.min(0).tolist();doc['accessors'][pa]['max']=pos.max(0).tolist()
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    j+=b' ' *((-len(j))%4);assert len(buf)%4==0
    payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload)
    rec={'source_sha256':EXPECTED,'candidate_sha256':digest(payload),'position_accessor':pa,'normal_accessor':na,
         'tip_vertex_count':int(sum(tip)),'normal_vertex_count':int(sum(affected)),
         'old_tip_m':before[0].tolist(),'new_tip_m':pos[tip][0].tolist(),
         'root_centroid_m':center.tolist(),'contraction_factor':factor,
         'original_strand_length_mm':float(length*1000),'shortening_mm':float(np.linalg.norm(before[0]-pos[tip][0])*1000),
         'changes_only':'POSITION of 3 split tips, NORMAL of tip+root island, POSITION bounds; no change to indices, skin, materials, UV, animation or material image'}
    report.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('source',type=Path);ap.add_argument('out',type=Path);ap.add_argument('report',type=Path);ap.add_argument('--factor',type=float,default=.48)
    a=ap.parse_args();assert .25<=a.factor<=.8
    build(a.source,a.out,a.report,a.factor)
