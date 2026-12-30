"""Neutral-pose fit and UV checks for four Willowmere women.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/check_elf_women.py -- V101 V201 V301 V401
"""
import sys
import json
from pathlib import Path
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from validate_rig import Glb

UPPER='Shoulders and continuous sleeves'
LOWER='Joined seat and folded trousers'
EAR='long ear'
HAND='hand'
SHOE='shoe'
MAP='Detachable map'
APRON='Floral apron'
TOOL='Left measuring tool'
FAN='Standing silver fan'

TESTS={
    'V101':[(EAR,'folded shoulder'),(EAR,'Standing lapels'),(MAP,LOWER),(MAP,TOOL),
            (MAP,HAND),(TOOL,LOWER),(TOOL,'Left hand'),('Right folded ochre','Right hand'),
            ('Right belt pouch',HAND),('Back map fold',LOWER)],
    'V201':[(EAR,'Ochre brim'),(EAR,'Creased crown'),(EAR,'streaming ribbon'),
            ('streaming ribbon',UPPER),('streaming ribbon',HAND),('side pocket',HAND),
            ('side pocket','Racing belt'),('Jacket point','Scalloped yoke')],
    'V301':[(EAR,'Berry wreath'),(EAR,'Left shoulder plait'),('Left shoulder plait',HAND),
            ('Left shoulder plait','Floral apron'),(APRON,'Gathered skirt'),(APRON,HAND),
            (APRON,LOWER),('Gathered skirt',LOWER),('Gathered skirt',HAND),
            ('embroidered point',HAND)]+[(EAR,'Cherry %02d'%(j+1)) for j in range(6)],
    'V401':[(EAR,FAN),(FAN,'long earring'),(FAN,'Right bell sleeve'),
            ('Right bell sleeve',HAND),('Right trailing sleeve',HAND),
            ('Right trailing sleeve',SHOE),('Plum train',HAND),('Plum train',SHOE),
            ('Plum train',LOWER),('Right trailing sleeve',LOWER)]
}


def check(code):
    root=HERE.parent
    bpy.ops.wm.open_mainfile(filepath=str(root/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    parts={o.name:o for o in bpy.data.objects[code].children}
    cache={}
    def surface(name):
        if name not in cache:
            targets=[parts[name]] if name in parts else [parts[k+' '+name] for k in ('Left','Right')]
            vs,fs=[],[]
            for obj in targets:
                base=len(vs)
                vs.extend(obj.matrix_world@v.co for v in obj.data.vertices)
                fs.extend(tuple(base+i for i in t.vertices) for t in obj.data.loop_triangles)
            cache[name]=BVHTree.FromPolygons(vs,fs,all_triangles=True),fs
        return cache[name]
    hits={x+' vs '+y:len(surface(x)[0].overlap(surface(y)[0])) for x,y in TESTS[code]}
    shells={}
    for key in (UPPER,LOWER):
        mesh=bmesh.new()
        mesh.from_mesh(parts[key].data)
        mesh.verts.ensure_lookup_table()
        todo=[mesh.verts[0]]
        seen=set()
        while todo:
            v=todo.pop()
            if v not in seen:
                seen.add(v)
                todo.extend(e.other_vert(v) for e in v.link_edges)
        assert len(seen)==len(mesh.verts) and all(e.is_manifold for e in mesh.edges)
        mesh.free()
        tree,faces=surface(key)
        shells[key]=sum(1 for i,j in tree.overlap(tree) if j>i and set(faces[i]).isdisjoint(faces[j]))
    glb=Glb(root/'glb'/(code+'.glb'))
    triangles=0
    bad={}
    assert not glb.get('animations')
    for mesh in glb.get('meshes'):
        for primitive in mesh['primitives']:
            a=primitive['attributes']
            assert 'COLOR_0' in a
            indices=[i for i, in glb.accessor(primitive['indices'])]
            uv=glb.accessor(a['TEXCOORD_0'])
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            triangles+=len(indices)//3
            collapsed=0
            for i in range(0,len(indices),3):
                (a,b),(c,d),(e,f)=[uv[k] for k in indices[i:i+3]]
                collapsed+=int((c-a)*(f-b)==(d-b)*(e-a))
            if collapsed:bad[mesh['name']]=collapsed
    assert triangles==sum(len(o.data.loop_triangles) for o in parts.values())
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('ELF '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>2 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Check Elf fit, geometry and UVs')
