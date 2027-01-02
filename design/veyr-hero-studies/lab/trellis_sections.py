"""Measure the frontmost vertices on V417's right side in the TRELLIS study.
Use python trellis_sections.py V417-pbr.glb > trellis_sections.json
These drafting samples are guides for the hand-fitted control rows in
winter.py. They do not form the deployed geometry or rig.
"""
from pathlib import Path
import numpy as np
import struct,json,sys,hashlib
source=Path(sys.argv[1])
digest=hashlib.sha256(source.read_bytes()).hexdigest()
if digest!='e0fe05af4b0f9bdb31152035ae99b8a58331223a71fb1259cc391ba80fe182e7':
    raise ValueError('The coordinates are calibrated to the V417 TRELLIS study')
with source.open('rb') as f:
    magic,version,length,n,kind=struct.unpack('<4sIII4s',f.read(20))
    assert magic==b'glTF' and version==2 and length==source.stat().st_size and kind==b'JSON'
    d=json.loads(f.read(n))
    f.read(8)
    data=f.read()
p=d['meshes'][0]['primitives'][0]
a=d['accessors'][p['attributes']['POSITION']]
v=d['bufferViews'][a['bufferView']]
assert a['type']=='VEC3' and a['componentType']==5126
x=np.ndarray((a['count'],3),dtype='<f4',buffer=data,
       offset=a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',12),4))
# Register the study's crown, sole and midline to the wardrobe drafting grid.
X,Y,Z=(-x[:,0]*915,470-x[:,1]*915,x[:,2]*915)
columns=list(range(0,164,10))
rows=[70,90,120,145,160,170,180,190,200,215,230,245,260,275,290,300,310,320,330,340,355,370,380,390,400,415,430,450,470,490,505,525,545,565,585,605,625,645,675]
def depth(u,y):
    mask=(abs(X-u)<6)&(abs(Y-y)<6)
    return int(Z[mask].max()) if mask.any() else None
print(json.dumps(dict(source_sha256=digest,vertices=len(x),
    directions=['to her right','down','toward front camera'],
    millimeters_per_drafting_unit=2,half_window_units=6,
    x=columns,y=rows,front_z=[[depth(u,y) for u in columns] for y in rows])))
