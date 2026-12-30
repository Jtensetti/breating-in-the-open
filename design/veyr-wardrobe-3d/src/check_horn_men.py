"""Rest fit of four Hornfolk men's outfits. Print one HORN JSON object per plate."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb
from horn_men import LIMBS

TESTS={
    'V113':[('cuff','battery pocket'),('hand','battery pocket'),('gauntlet scales','battery pocket'),
            ('wrist pivot','battery pocket'),('battery pocket','knee guard'),('cuff','Striped work vest'),
            ('cuff','Long central plait'),('horn','Striped work vest')],
    'V213':[('horn','Riding feathers'),('horn','Rolled riding brim'),('horn','brace'),
            ('hand','Reinforced seat'),('hand','embroidered pocket'),('brace','embroidered pocket'),
            ('Brace disc','embroidered pocket'),('Mane','embroidered pocket')],
    'V313':[('horn','Cropped embroidered jacket'),('horn','jacket sleeve'),('grip','Cropped embroidered jacket'),
            ('grip','arm'),('grip','hand'),('hand','Gathered seat'),('hand','Forked apron'),
            ('Gathered seat','foot'),('Left grip','Right grip')],
    'V413':[('horn','Shoulder fan'),('horn','Sunburst clasp'),('horn','Ivory folds'),
            ('hand','Long right fall'),('hand','Velvet ends'),('hand','Ivory folds'),
            ('hand','Velvet wrap'),('arm','Shoulder fan'),('forked beard','Sunburst clasp'),
            ('arm','Long right fall'),('arm','Ivory folds'),('arm','Velvet wrap'),
            ('Velvet wrap','Long right fall'),('Velvet wrap','leg'),('arm','Ivory edging')]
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
    for key in ('Head','Striped work vest' if code=='V113' else 'Torso','Left arm','Right arm',
                'Left leg','Right leg','Left horn','Right horn','Left shoe','Right shoe',
                'Left grip','Right grip','Gathered seat','Ivory folds','Long right fall','Velvet wrap'):
        if key in parts:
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
    result=dict(id=code,triangles=triangles,materials=len(glb.get('materials')),
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)
    if code=='V113':
        scale=1.912/910
        # Both circular bearing stacks have X-aligned axes through the wrist.
        offsets={}
        for side in ('Left','Right'):
            obj=parts[side+' wrist pivot']
            v=[obj.matrix_world@p.co for p in obj.data.vertices]
            offsets[side]=max(abs(.5*(max(p[i] for p in v)+min(p[i] for p in v))
                                  -LIMBS[0][2][i]*scale) for i in (1,2))
        result['wrist_axis_error_m']=offsets
    return result


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    reports=[]
    for code in args or TESTS:
        result=check(code)
        print('HORN '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>2 or any(r['intersections'].values())
           or r['collapsed_uv'] or any(r['nonadjacent_self_crossings'].values())
           or any(d>1e-6 for d in r.get('wrist_axis_error_m',{}).values()) for r in reports):
        raise ValueError('Hornfolk fit, geometry or UV check failed')
