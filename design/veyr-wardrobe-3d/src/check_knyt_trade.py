"""Rest fit of Knytling women in four factions. No posed motion implied."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

TESTS = {
 'V123':[('Grasping tail','Air tank'),('Grasping tail','Tank harness'),('Air tank','Skull'),
         ('Breathing tube','Skull'),('Tube ribs','Skull'),('Goggles','eye'),('hand','Tool pouch'),
         ('hand','Thigh plate'),('guard','Tool pouch'),('guard','Thigh plate'),
         ('Right hand','Left hand'),('Tool pouch','shoe')],
 'V223':[('Grasping tail','Coat skirts'),('Grasping tail','Gold edges'),('Grasping tail','Twin fish'),
         ('Grasping tail','leg'),('beads','eye'),('beads','Shoulder cape'),('beads','Collar'),
         ('hand','Coat skirts'),('fan','Shoulder cape'),('fan','eye')],
 'V323':[('Grasping tail','Round trim'),('Grasping tail','Pleats'),('Grasping tail','Waistcoat'),
         ('Pleats','blade'),('Apron','blade'),('Pleats','hand'),('blade','hand'),
         ('Right blade','Left blade'),('Apron','leg'),('Apron','hand')],
 'V423':[('Grasping tail','Lavender bell'),('Grasping tail','Rigid rim'),('Grasping tail','Rear lining'),('Grasping tail','Folded silk'),
         ('cuff','Folded silk'),('hand','Rigid rim'),('hand','Lavender bell'),('platform','Folded silk'),
         ('platform','Lavender bell'),('ear drop','Skull'),('ear drop','eye'),('Split collar','eye')]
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
    assert len(sheer)==int(code in ('V123','V423'))
    assert len(glb.get('materials'))==2+len(sheer)
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('KTR '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Knytling fit, geometry or UV check failed')
    if '--' not in sys.argv:
        (SOURCE.parent/'production/knyt-trade-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
