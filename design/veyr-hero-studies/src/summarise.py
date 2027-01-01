"""List rig, materials and mesh details straight from GLB."""
import json,struct,hashlib,sys
from pathlib import Path
def describe(path):
    data=path.read_bytes()
    magic,version,size,num,kind=struct.unpack_from('<4s4I',data)
    assert magic==b'glTF' and version==2 and size==len(data) and kind==0x4e4f534a
    j=json.loads(data[20:20+num])
    def count(k):return j['accessors'][k]['count']
    ps=[p for m in j['meshes'] for p in m['primitives']]
    return dict(name=path.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
                triangles=sum(count(p['indices']) if 'indices'in p else count(p['attributes']['POSITION']) for p in ps)//3,
                vertices=sum(count(p['attributes']['POSITION']) for p in ps),surfaces=len(ps),
                materials=len(j.get('materials',[])),images=len(j.get('images',[])),
                clips=[a.get('name') for a in j.get('animations',[])],joints=[len(a['joints']) for a in j.get('skins',[])],
                has_uv=any('TEXCOORD_0' in p['attributes'] for p in ps),
                weighted_surfaces=sum('JOINTS_0' in p['attributes'] and 'WEIGHTS_0' in p['attributes'] for p in ps))
if __name__=='__main__':print(json.dumps([describe(Path(p)) for p in sys.argv[1:]],indent=2))
