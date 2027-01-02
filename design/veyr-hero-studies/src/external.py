"""Write a standard glTF asset with its original, independently editable texture maps.

Geometry, skin weights, animations, materials and image bytes are unchanged.
"""
import json,struct,sys,re
from pathlib import Path

def split(source,out):
    dst=out/source.stem
    dst.mkdir(parents=True,exist_ok=True)
    data=source.read_bytes()
    magic,version,size,n,kind=struct.unpack_from('<4s4I',data)
    assert magic==b'glTF' and version==2 and size==len(data) and kind==0x4e4f534a
    j=json.loads(data[20:20+n])
    payload=data[28+n:]
    assert len(j['buffers'])==1 and len(payload)>=j['buffers'][0]['byteLength']
    def chunk(view):
        start=view.get('byteOffset',0)
        return payload[start:start+view['byteLength']]
    removed=set()
    for i,im in enumerate(j['images']):
        which=im.pop('bufferView')
        removed.add(which)
        tex=chunk(j['bufferViews'][which])
        ext,magic={'image/png':('.png',bytes.fromhex('89504e47')),'image/jpeg':('.jpg',bytes.fromhex('ffd8ff'))}[im['mimeType']]
        assert tex.startswith(magic)
        im['uri']=f"{source.stem}-{i:02}-"+re.sub('[^0-9a-z]+','-',im['name'].lower())+ext
        (dst/im['uri']).write_bytes(tex)
    parts=[bytearray()]
    remap={}
    views=[]
    for i,v in enumerate(j['bufferViews']):
        if i in removed:continue
        part=chunk(v)
        # Standard glTF multi-buffer layout. Never split one view across files.
        if len(parts[-1])+len(part)>4_000_000:
            parts.append(bytearray())
        buf=parts[-1]
        v['buffer']=len(parts)-1
        buf.extend(bytes(-len(buf)%4))
        v['byteOffset']=len(buf)
        buf.extend(part)
        remap[i]=len(views)
        views.append(v)
    for a in j['accessors']:
        assert 'sparse' not in a
        if 'bufferView' in a:a['bufferView']=remap[a['bufferView']]
    j['bufferViews']=views
    j['buffers']=[]
    for i,buf in enumerate(parts):
        name=f'{source.stem}-{i:02}.bin'
        j['buffers'].append(dict(uri=name,byteLength=len(buf)))
        (dst/name).write_bytes(buf)
    (dst/(source.stem+'.gltf')).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    for name in sys.argv[2:]:split(Path(name),Path(sys.argv[1]))
