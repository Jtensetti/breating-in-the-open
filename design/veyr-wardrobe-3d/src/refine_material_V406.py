"""Exact authored face-provenance split; use on an isolated new GLB only."""
from pathlib import Path
import argparse,copy,hashlib,json,struct
import numpy as np
from scipy.spatial import cKDTree
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from build_library import load_glb, accessor
from refine_nape_342 import decode,digest
EXPECTED='34b6e1bc0eed7eab438b1ad17d1190964ca5328c9ed34b0614a1a58a3529e5f0'
NAME='Joined chest and wing roots'
def run(source,faces,out,report):
    assert source.resolve()!=out.resolve() and not out.exists()
    doc,buf=decode(source.read_bytes());assert digest(source.read_bytes())==EXPECTED
    authored=json.loads(faces.read_text());v=np.array(authored['v'])
    assert len(v)==760 and len(authored['f'])==708
    # In bird_women.body(), 12 joins of 24 quads, minus 4 * 8 wing openings,
    # plus two torso caps = 258 polygons. Wing root joins/caps follow.
    boundary=12*24-4*8+2
    node,=[n for n in doc['nodes'] if n['name']==NAME]
    mi=node['mesh'];p,=doc['meshes'][mi]['primitives']
    pos=accessor(doc,buf,p['attributes']['POSITION']);inds=accessor(doc,buf,p['indices']).reshape(-1,3)
    rgb=accessor(doc,buf,p['attributes']['COLOR_0'])[:,:3]
    tree=cKDTree(v);dist,k=tree.query(pos)
    offset=np.median(pos-v[k],axis=0)
    dist,k=tree.query(pos-offset);assert dist.max()<1e-6
    mp={}
    for i,face in enumerate(authored['f']):
        for idx in face:mp.setdefault(idx,set()).add(i)
    found=[set.intersection(*(mp.get(x,set()) for x in k[t])) for t in inds]
    assert all(len(x)==1 for x in found)
    source_ids=np.array([next(iter(x)) for x in found])
    family=source_ids>=boundary
    assert len(inds)==1480 and sum(family)==924
    expected=np.array([authored['c'][i] for i in source_ids])
    linear=rgb.astype(float)/(np.iinfo(rgb.dtype).max if rgb.dtype.kind=='u' else 1)
    srgb=np.rint(np.where(linear<.0031308,12.92*linear,1.055*np.maximum(0,linear)**(1/2.4)-.055)*255).astype(int)
    names=np.array([''.join('%02x'%i for i in c) for c in srgb])
    assert np.all(names[inds]==expected[:,None])
    assert sum((expected=='f8e6d3')&~family)==128
    old=copy.deepcopy(doc);oldbin=bytes(buf);new=[]
    for group,label in [(~family & (expected=='103f54'),'V406 coat linen'),(~family & (expected=='f8e6d3'),'V406 breast feather'),(family,'V406 wing-root feather')]:
        q=copy.deepcopy(p); arr=np.ascontiguousarray(inds[group].reshape(-1))
        while len(buf)%4:buf.append(0)
        bv=len(doc['bufferViews']);doc['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':arr.nbytes,'target':34963})
        buf.extend(arr.tobytes());acc=len(doc['accessors'])
        doc['accessors'].append({'bufferView':bv,'componentType':doc['accessors'][p['indices']]['componentType'],'count':len(arr),'type':'SCALAR','min':[int(arr.min())],'max':[int(arr.max())]})
        mat=copy.deepcopy(doc['materials'][p['material']]);mat['name']=label
        q['indices']=acc;q['material']=len(doc['materials']);doc['materials'].append(mat);new.append(q)
    doc['meshes'][mi]['primitives']=new
    while len(buf)%4:buf.append(0)
    doc['buffers'][0]['byteLength']=len(buf)
    # Exact original bytes and document fields except the target mesh,
    # appended materials/accessors/index views, and total buffer length.
    comp=copy.deepcopy(doc);comp['meshes'][mi]=old['meshes'][mi]
    for key in ('materials','accessors','bufferViews'):comp[key]=comp[key][:len(old[key])]
    comp['buffers']=old['buffers']
    assert comp==old and bytes(buf[:len(oldbin)])==oldbin
    from collections import Counter
    assert Counter(map(tuple,inds))==Counter(map(tuple,np.concatenate([accessor(doc,buf,q['indices']).reshape(-1,3) for q in new])))
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.write_bytes(payload)
    rec={'source_sha256':EXPECTED,'candidate_sha256':digest(payload),'source_authored_polygons':len(authored['f']),
         'authored_torso_polygons':boundary,'authored_wing_polygons':len(authored['f'])-boundary,
         'rest_translation_m':offset.tolist(),'max_source_vertex_residual_m':float(dist.max()),
         'exact_unique_face_matches':len(found),'exact_dye_matches':len(found),'torso_triangles':int(sum(~family)),
         'breast_ivory_triangles':128,'linen_blue_triangles':428,'wing_root_ivory_triangles':924,
         'unchanged_original_bin_bytes':len(oldbin),'unchanged_other_fields':True,'exact_triangle_multiset':True,
         'all_position_normal_uv_color_joint_weight_accessors_reused':True,'animation_and_skin_data_unchanged':True,
         'source_face_by_original_triangle':source_ids.tolist()}
    report.write_text(json.dumps(rec,indent=2)+'\n');print({k:v for k,v in rec.items() if k!='source_face_by_original_triangle'})
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for key in ('source','faces','out','report'):a.add_argument(key,type=Path)
    p=a.parse_args();run(p.source,p.faces,p.out,p.report)
