"""Check neutral membrane separation in Blender and transparent material export.
Usage: blender -b --python-exit-code 1 -P src/check_wings.py -- 311 321 331 341
"""
from itertools import combinations
from pathlib import Path
import bpy
import json
from mathutils.bvhtree import BVHTree
import struct
import sys

DIR=Path(__file__).resolve().parents[1]


def verify(code):
    path=DIR/'glb'/f'{code}.glb'
    with path.open('rb') as f:
        magic,version,size,n,kind=struct.unpack('<4sIII4s',f.read(20))
        if (magic,version,kind)!=(b'glTF',2,b'JSON') or size!=path.stat().st_size:
            raise ValueError(f'{code} bad GLB header')
        g=json.loads(f.read(n))
    bpy.ops.wm.open_mainfile(filepath=str(DIR/'blend'/f'{code}.blend'),load_ui=False)
    surfaces={}
    rows=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not o.name.lower().endswith('wing'):continue
        transparent={i for i,m in enumerate(o.data.materials) if .01<m.diffuse_color[3]<.99}
        polys=[list(p.vertices) for p in o.data.polygons if p.material_index in transparent]
        if len(polys)<30 or len(polys)==len(o.data.polygons):
            raise ValueError(f'{code} missing wing surface or opaque detailing on {o.name}')
        points=[o.matrix_world@x.co for x in o.data.vertices]
        z=[points[k].z for face in polys for k in face]
        if max(z)-min(z)<.15:raise ValueError(f'{code} unexpectedly short membrane')
        surfaces[o.name]=BVHTree.FromPolygons(points,polys)
        node=next(node for node in g['nodes'] if node['name']==o.name)
        parts=g['meshes'][node['mesh']]['primitives']
        glass=[]
        for p in parts:
            m=g['materials'][p['material']]
            if m.get('alphaMode')=='BLEND':
                a=m['pbrMetallicRoughness']['baseColorFactor'][3]
                if not 0<a<1:raise ValueError(f'{code} invalid alpha on {o.name}')
                glass.append(round(a,3))
        if not glass or len(glass)==len(parts):raise ValueError(f'{code} GLB lost transparent or opaque surfaces on {o.name}')
        rows.append(dict(name=o.name,vertical_span_m=round(max(z)-min(z),4),alpha=glass,polygons=len(polys)))
    if len(surfaces)!=4 or any(sum(k.startswith(side+' ') for k in surfaces)!=2 for side in ['Left','Right']):
        raise ValueError(f'{code} expected two membranes on each side')
    contacts=[]
    for a,b in combinations(surfaces,2):
        hit=surfaces[a].overlap(surfaces[b])
        if hit:contacts.append((a,b,len(hit)))
    print('WING',json.dumps(dict(id=code,membranes=rows,overlaps=contacts)),flush=True)
    return not contacts


codes=sys.argv[sys.argv.index('--')+1:]
if not codes or not all([verify(c) for c in codes]):
    raise ValueError('Check membrane intersections above')
