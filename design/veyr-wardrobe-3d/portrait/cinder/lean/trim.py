"""Trim occluded rigid triangles from Cinder V417. Keep vertex and skin streams intact."""
import sys
import hashlib
import json
import struct
from pathlib import Path
import numpy as np

def trim(raw,cut,Rig):
    if hashlib.sha256(raw).hexdigest()!='2bdd061a788612a51cd948b42601469ab5c405eef83db0109fd6ec6a56cff1b7':
        raise ValueError('This cut list applies only to the exact Cinder V417 close candidate.')
    model=Rig(raw)
    d=model.d
    views=d['bufferViews']
    parts=[bytes(model.bin[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]) for v in views]
    changed=set()
    for key,ids in cut.items():
        i,j=map(int,key.split('.'))
        assert i not in (28,30,46,48) and not 5<=i<=15
        p=d['meshes'][i]['primitives'][j]
        a=d['accessors'][p['indices']]
        idx=a['bufferView']
        assert not a.get('byteOffset') and 'byteStride' not in views[idx]
        assert sum(b['bufferView']==idx for b in d['accessors'])==1
        changed.add(p['indices'])
        tri=model.get(p['indices']).reshape(-1,3)
        keep=np.ones(len(tri),bool)
        keep[ids]=False
        assert keep.any() and sum(~keep)==len(ids)
        s=model.slices[i,j]
        remove=tri[~keep]
        assert (model.weights[s][remove,0]==1).all()
        assert (model.primary[s][remove]==model.primary[s][remove[:,:1]]).all()
        for target in p.get('targets',[]):
            assert not model.get(target['POSITION'])[remove].any()
        parts[idx]=tri[keep].tobytes()
        a['count']=int(keep.sum()*3)
    binary=bytearray()
    for v,b in zip(views,parts,strict=True):
        v.update(byteOffset=len(binary),byteLength=len(b))
        binary+=b+bytes(-len(b)%4)
    d['buffers'][0]['byteLength']=len(binary)
    doc=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
    doc+=b' '*(-len(doc)%4)
    out=(struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(binary),len(doc),b'JSON')
         +doc+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    before,after=Rig(raw),Rig(out)
    for k in ('meshes','skins','animations','nodes','materials','images','textures'):
        assert before.d[k]==after.d[k]
    for i in range(len(d['accessors'])):
        if i not in changed:
            assert np.array_equal(before.get(i),after.get(i))
    count=sum(len(after.get(p['indices']))//3 for m in d['meshes']for p in m['primitives'])
    print(count,'triangles,',len(changed),'index buffers changed,',hashlib.sha256(out).hexdigest())
    return out

if __name__=='__main__':
    root,source,target=map(Path,sys.argv[1:])
    sys.path.insert(0,str(root/'portrait/motion'))
    from rig import Rig
    assert target.resolve()!=source.resolve()
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(trim(source.read_bytes(),json.loads(Path(__file__).with_name('cut.json').read_bytes()),Rig))
