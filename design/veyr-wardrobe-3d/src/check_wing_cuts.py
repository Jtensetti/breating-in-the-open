"""Rest checks for fitted Wingfolk including both pairs of membranes."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

from wing_cuts import UPPER,LOWER,WING_LABELS
from itertools import combinations,product


def contacts(items,others):
    return [*combinations(WING_LABELS,2),*product(WING_LABELS,items),
            ('Left shoe','Right shoe'),('hand',LOWER),*others]


def check(code,tests):
    root=SOURCE.parent
    bpy.ops.wm.open_mainfile(filepath=str(root/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
    parts={o.name:o for o in bpy.data.objects[code].children}
    cache={}
    def surface(part):
        if part not in cache:
            names=[part] if part in parts else [side+' '+part for side in ('Left','Right')]
            verts,faces=[],[]
            for name in names:
                obj=parts[name]
                start=len(verts)
                verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
                faces.extend(tuple(i+start for i in t.vertices) for t in obj.data.loop_triangles)
            cache[part]=BVHTree.FromPolygons(verts,faces,all_triangles=True),faces
        return cache[part]
    hits={x+' vs '+y:len(surface(x)[0].overlap(surface(y)[0])) for x,y in tests}
    shells={}
    for key in (UPPER,LOWER,*WING_LABELS):
        tree,faces=surface(key)
        shells[key]=sum(1 for i,j in tree.overlap(tree) if j>i and set(faces[i]).isdisjoint(faces[j]))
    glb=Glb(root/'glb'/(code+'.glb'))
    triangles=0
    bad={}
    for mesh in glb.get('meshes'):
        for primitive in mesh['primitives']:
            a=primitive['attributes']
            indices=glb.accessor(primitive['indices'])
            uv=glb.accessor(a['TEXCOORD_0'])
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            triangles+=len(indices)//3
            collapsed=0
            for i in range(0,len(indices),3):
                (a,b),(c,d),(e,f)=[uv[k[0] if isinstance(k,(tuple,list)) else k] for k in indices[i:i+3]]
                collapsed+=int((c-a)*(f-b)==(d-b)*(e-a))
            if collapsed:bad[mesh['name']]=collapsed
    sheer=[m['name'] for m in glb.get('materials') if m.get('alphaMode')=='BLEND']
    assert sheer==['Amber membrane']
    material=next(m for m in glb.get('materials') if m.get('alphaMode')=='BLEND')
    assert material.get('doubleSided') and 'baseColorTexture' in material['pbrMetallicRoughness']
    assert len(glb.get('materials'))<=3+int(code=='S103')
    if code=='S103':assert any(sum(m.get('emissiveFactor',[]))>1 for m in glb.get('materials'))
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


def run(tests,prefix):
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(tests)
    for code in args:
        result=check(code,tests[code])
        print(prefix+' '+json.dumps(result),flush=True)
        assert not any(result['intersections'].values())
        assert not any(result['nonadjacent_self_crossings'].values())
        assert not result['collapsed_uv'] and result['triangles']<=18000
