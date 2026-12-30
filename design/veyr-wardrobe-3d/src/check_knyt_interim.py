"""Rest fit of Knytling women in three factions. No posed motion implied."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

TESTS = {
 'S102':[('Grasping tail','Battery'),('Grasping tail','Pack charge'),('Grasping tail','Jacket body'),
         ('Goggle frames','High collar'),('hand','leg'),('Left shoe','Right shoe'),
         ('Battery','sleeve'),('Pack charge','Webbing'),('eye','High collar')],
 'S202':[('Grasping tail','ribbon'),('Grasping tail','coat point'),('Grasping tail','Belt'),
         ('ribbon','hand'),('ribbon','sleeve'),('hand','coat point'),('Left shoe','Right shoe'),
         ('Left drop 0','Left drop 1'),('Left drop 1','Left drop 2'),('Right drop 0','Right drop 1'),
         ('Right drop 1','Right drop 2'),('drop 2','eye'),('drop 2','sleeve')],
 'S402':[('Grasping tail','Rear pearls'),('Grasping tail','Front pearls'),('Grasping tail','Rear diagonal sash'),
         ('Grasping tail','Jacket body'),('Grasping tail','Vent bezel'),('White plume','Company ship'),
         ('White plume','eye'),('hand','Jacket body'),('hand','Front pearls'),('hand','Rear pearls'),
         ('Left shoe','Right shoe'),('leg','Jacket body'),('Company ship','Rear diagonal sash')]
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
    assert len(sheer)==0
    assert len(glb.get('materials'))==2+int(code=='S102')
    if code=='S102':assert any(sum(m.get('emissiveFactor',[]))>1 for m in glb.get('materials'))
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('COIL '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Knytling fit, geometry or UV check failed')
    if '--' not in sys.argv:
        (SOURCE.parent/'production/knyt-interim-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
