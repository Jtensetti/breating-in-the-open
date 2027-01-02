"""Preserve original GLB animation accessors exactly when a fitted LOD is exported.

Some Blender re-import/export action samples differ, even though named joints
and durations match. This copies original sampler bytes by named joint, not
retargeted animation, to keep Godot distance changes phase-continuous. The
distance mesh, bind matrices, materials and weights remain untouched.
Only self-contained, uncompressed glTF 2.0 models are accepted.
"""
import copy,json,struct
from pathlib import Path

def read(path):
    raw=Path(path).read_bytes()
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,4)[0]==2
    assert len(raw)==struct.unpack_from('<I',raw,8)[0]
    n,kind=struct.unpack_from('<I4s',raw,12);assert kind==b'JSON'
    data=json.loads(raw[20:20+n])
    size,kind=struct.unpack_from('<I4s',raw,20+n);assert kind==b'BIN\x00'
    assert len(data['buffers'])==1 and not data['buffers'][0].get('uri')
    return data,raw[28+n:28+n+size]

def write(path,data,buf):
    data['buffers'][0]['byteLength']=len(buf)
    body=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
    body+=b' '*((-len(body))%4);buf+=b'\0'*((-len(buf))%4)
    out=struct.pack('<4sII',b'glTF',2,12+8+len(body)+8+len(buf))+struct.pack('<I4s',len(body),b'JSON')+body+struct.pack('<I4s',len(buf),b'BIN\x00')+buf
    Path(path).write_bytes(out)

def copy_clips(near,lod):
    ng,nb=read(near);lg,lb=read(lod)
    assert len(ng['skins'])==len(lg['skins'])==1
    assert not lg.get('extensionsRequired'), 'compressed or unsupported buffer references'
    def joints(g):return {g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    nj,lj=joints(ng),joints(lg)
    assert nj.keys()==lj.keys() and len(nj)==len(ng['skins'][0]['joints'])==len(lg['skins'][0]['joints'])
    def joint_parent(g,js):
        parents={c:p for p,n in enumerate(g['nodes']) for c in n.get('children',[])}
        return {name:g['nodes'][parents[i]]['name'] if parents.get(i) in js.values() else None for name,i in js.items()}
    assert joint_parent(ng,nj)==joint_parent(lg,lj)
    for name in nj:
        a,b=ng['nodes'][nj[name]],lg['nodes'][lj[name]]
        assert 'matrix' not in a and 'matrix' not in b
        for key,d in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]:
            assert max(abs(x-y) for x,y in zip(a.get(key,d),b.get(key,d)))<.0002,(name,key)
    assert {a['name'] for a in ng['animations']}=={a['name'] for a in lg['animations']}
    # Repack only referenced mesh/skin/image views and the original animation
    # accessors. Avoid retaining unused re-exported animation bytes.
    newviews=[];newacc=[];blob=bytearray();views={};accessors={}
    def view(g,buf,src,i):
        key=(src,i)
        if key in views:return views[key]
        old=g['bufferViews'][i];assert old['buffer']==0 and 'extensions' not in old
        at=old.get('byteOffset',0);size=old['byteLength']
        assert at+size<=len(buf)
        blob.extend(b'\0'*((-len(blob))%4))
        v=copy.deepcopy(old);v['byteOffset']=len(blob)
        blob.extend(buf[at:at+size])
        views[key]=len(newviews);newviews.append(v)
        return views[key]
    def acc(g,buf,src,i):
        key=(src,i)
        if key in accessors:return accessors[key]
        a=copy.deepcopy(g['accessors'][i]);assert 'sparse' not in a and 'extensions' not in a
        if 'bufferView' in a:a['bufferView']=view(g,buf,src,a['bufferView'])
        accessors[key]=len(newacc);newacc.append(a)
        return accessors[key]
    for m in lg['meshes']:
        for p in m['primitives']:
            assert 'extensions' not in p
            p['attributes']={k:acc(lg,lb,'l',a) for k,a in p['attributes'].items()}
            if 'indices' in p:p['indices']=acc(lg,lb,'l',p['indices'])
            if 'targets' in p:p['targets']=[{k:acc(lg,lb,'l',a) for k,a in t.items()} for t in p['targets']]
    for s in lg['skins']:
        if 'inverseBindMatrices' in s:s['inverseBindMatrices']=acc(lg,lb,'l',s['inverseBindMatrices'])
    for i in lg.get('images',[]):
        if 'bufferView' in i:i['bufferView']=view(lg,lb,'l',i['bufferView'])
    anims=copy.deepcopy(ng['animations'])
    for a in anims:
        for s in a['samplers']:
            s['input']=acc(ng,nb,'n',s['input']);s['output']=acc(ng,nb,'n',s['output'])
        for c in a['channels']:
            target=c['target'];name=ng['nodes'][target['node']]['name']
            assert name in lj and target['path'] in ('translation','rotation','scale')
            target['node']=lj[name]
    lg['animations']=anims;lg['accessors']=newacc;lg['bufferViews']=newviews
    write(lod,lg,blob)
    print('Exact animation channels restored:',Path(lod).name,sum(len(a['channels']) for a in anims),flush=True)

if __name__=='__main__':
    import sys
    for p in sys.argv[2:]:copy_clips(sys.argv[1],p)
