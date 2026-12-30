"""Rest fit of Hornfolk running, riding, kitchen and winter clothes. No posed motion implied."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

TESTS = {
    'V125': [('Left spring leaves','Right leg'),('Left spring leaves','Left shoe'),
             ('horn','Raised collar'),('Left sleeve','Left racing panel'),
             ('hand','racing panel'),('horn','Nape')],
    'V225': [('horn','sleeve'),('horn','Blue race plume'),('horn','Tilted race brim'),('horn','Fitted torso'),
             ('hand','saddle seam'),('saddle seam','shoe'),('mounted scrolls','Short jacket')],
    'V325': [('horn','sleeve'),('horn','lace cuff'),('hand','lace cuff'),
             ('hand','Spoon cloth 01'),('Spoon cloth 01','Spoon cloth 12'),
             ('Spoon cloth 01','Spoon cloth 02'),('Spoon cloth 01','shoe'),
             ('Spoon cloth 01','Brass hooks'),('Spoon cloth 01','leg')],
    'V425': [('horn','ermine'),('horn','ermine tips'),('horn','Tall black collar'),
             ('hand','Pearl closures'),('ermine','Pearl closures'),('shoe','ermine tips'),
             ('Coiled knot','ermine'),('shoe','Diagonal back drape')]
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
    for key in ('Fitted torso','Left sleeve','Right sleeve','Left leg','Right leg',
                'Left shoe','Right shoe','Left horn','Right horn'):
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
    if code=='V125':
        assert sheer==['Saffron voile']
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('RAM '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Hornfolk fit, geometry or UV check failed')
    if '--' not in sys.argv:
        (SOURCE.parent/'production/horn-women-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
