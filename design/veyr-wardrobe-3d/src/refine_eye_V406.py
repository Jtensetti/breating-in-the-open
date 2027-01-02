"""Non-promoted V406 orbital shaping trial on the exact approved close GLB.
Select all five authored eye components per side by welded topology and dye.
Preserve brow feathers, beak, skin, animation and all other bytes."""
from pathlib import Path
import argparse,copy,struct,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from build_library import accessor
from refine_nape_342 import decode,array,digest
EXPECTED='34b6e1bc0eed7eab438b1ad17d1190964ca5328c9ed34b0614a1a58a3529e5f0'
DYES={'9e4023','1f1923','e79731','17111e'}
def build(src,out,report):
    assert src.resolve()!=out.resolve() and not out.exists()
    raw=src.read_bytes();assert digest(raw)==EXPECTED
    d,b=decode(raw);old=copy.deepcopy(d); oldbin=bytes(b)
    node,=[n for n in d['nodes'] if n['name']=='Brow and gaze'];p,=d['meshes'][node['mesh']]['primitives'];a=p['attributes']
    P=array(d,b,a['POSITION']); N=array(d,b,a['NORMAL']); C=accessor(d,b,a['COLOR_0'])[:,:3]
    assert len(P)==944 and C.dtype==np.float32
    rgb=np.rint(np.where(C<.0031308,12.92*C,1.055*np.maximum(0,C)**(1/2.4)-.055)*255).astype(int)
    dye=np.array([''.join('%02x'%i for i in v) for v in rgb]); tri=accessor(d,b,p['indices']).reshape(-1,3)
    parent=np.arange(len(P))
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    def union(a,b):parent[root(b)]=root(a)
    weld={}
    for i,x in enumerate(P):
        key=(tuple(np.rint(x*1e6).astype(int)),dye[i])
        if key in weld:union(weld[key],i)
        else:weld[key]=i
    for t in tri:union(t[0],t[1]);union(t[0],t[2])
    comps=[np.array([i for i in range(len(P)) if root(i)==j]) for j in sorted({root(i) for i in range(len(P))})]
    assert len(comps)==18
    eye={-1:[],1:[]}
    for ix in comps:
        color,=set(dye[ix]); center=P[ix].mean(0);side=1 if center[0]>0 else -1
        if color in DYES or (color=='fff1d2' and len(ix)==46 and center[2]>.10):
            eye[side].append((color,ix))
    prev=P.copy();oldn=N.copy();changed=np.zeros(len(P),dtype=bool)
    result=[]
    for side,group in eye.items():
        assert sorted(c for c,_ in group)==sorted(DYES|{'fff1d2'})
        ix=np.concatenate([x for _,x in group]);changed[ix]=True
        outer=next(x for c,x in group if c=='9e4023')
        center=(P[outer].min(0)+P[outer].max(0))*.5
        # A smaller, oblique raptor-like aperture: retain the orbital depth, narrow
        # the vertical opening, let the outer end lift, and preserve the catchlight.
        T=np.array([[1.10,0,0],[.14*side,.63,0],[0,0,1.]])
        P[ix]=center+(prev[ix]-center)@T.T
        n=oldn[ix]@np.linalg.inv(T);N[ix]=n/np.linalg.norm(n,axis=1)[:,None]
        result.append({'side':side,'components':{c:len(i) for c,i in group},'center_m':center.tolist(),
          'old_outer_span_mm':(np.ptp(prev[outer],axis=0)*1000).tolist(),'new_outer_span_mm':(np.ptp(P[outer],axis=0)*1000).tolist()})
    assert np.array_equal(P[~changed],prev[~changed]) and np.array_equal(N[~changed],oldn[~changed])
    assert not ((changed[tri].sum(1)>0)&(changed[tri].sum(1)<3)).any()
    assert np.isfinite(P).all() and np.max(np.abs(np.linalg.norm(N[changed],axis=1)-1))<1e-6
    # Ensure only the declared two array byte regions changed; all other bytes
    # of the GLB including animation, indices, UV, dye, skin weights match exactly.
    bcheck=bytearray(b)
    for k in ('POSITION','NORMAL'):
        av=d['accessors'][a[k]];v=d['bufferViews'][av['bufferView']];o=v.get('byteOffset',0)+av.get('byteOffset',0);ln=12*av['count'];bcheck[o:o+ln]=oldbin[o:o+ln]
    assert bytes(bcheck)==oldbin
    d['accessors'][a['POSITION']]['min']=P.min(0).tolist();d['accessors'][a['POSITION']]['max']=P.max(0).tolist()
    check=copy.deepcopy(d);check['accessors'][a['POSITION']]=old['accessors'][a['POSITION']];assert check==old
    j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    payload=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload)
    rec={'source_sha256':EXPECTED,'candidate_sha256':digest(payload),'position_accessor':a['POSITION'],'normal_accessor':a['NORMAL'],'orbital_vertex_count':int(changed.sum()),'unmodified_brow_vertex_count':int((~changed).sum()),'eyes':result,'max_vertex_delta_mm':float(np.linalg.norm(P-prev,axis=1).max()*1000),'unmodified_other_bin_bytes':True,'unmodified_other_json_fields':True,'triangle_count':len(tri)}
    report.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('src','out','report'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.src,a.out,a.report)
