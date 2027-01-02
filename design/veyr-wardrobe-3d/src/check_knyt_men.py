"""Rest fit of Knytling men in three factions. No posed motion implied."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

TESTS = {
 'V210':[('Grasping tail','Jacket body'),('Grasping tail','Coat braid'),
         ('hat tassel','sleeve'),('hat tassel','hand'),('hand','Jacket body'),
         ('bell 1','shoe'),('bell 3','shoe'),('bell 2','shoe'),('bell 4','shoe'),
         ('Left bell 1','Right bell 1'),('Left bell 2','Right bell 2')],
 'V310':[('Grasping tail','Jacket body'),('Grasping tail','Coat braid'),
         ('hand','Jacket body'),('hand','Bird apron'),('Bird apron','leg'),
         ('Sample 1','Bird apron'),('Sample 1','Apron embroidery')]+
        [('Sample '+str(j),'Sample '+str(j+1)) for j in range(1,6)],
 'V410':[('Grasping tail','Jacket body'),('Grasping tail','Coat braid'),
         ('Grasping tail','Trailing silk'),('Grasping tail','Sash fringe'),('Tail cuff','Trailing silk'),
         ('Sash fringe','leg'),('Trailing silk','leg'),('Sash return','hand'),('Ostrich plume','sleeve'),
         ('hand','Waist wraps')]
}


def check(code):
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
    hits={x+' vs '+y:len(surface(x)[0].overlap(surface(y)[0])) for x,y in TESTS[code]}
    shells={}
    for key in ('Jacket body','Left sleeve','Right sleeve','Left leg','Right leg',
                'Left shoe','Right shoe','Grasping tail'):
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
    assert not sheer
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('KNYT '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Knytling fit, geometry or UV check failed')
    if '--' not in sys.argv:
        (SOURCE.parent/'production/knyt-men-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
