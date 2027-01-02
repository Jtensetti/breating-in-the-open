"""Rest fit of four forest guardians. Inspect both Blender topology and exported UV0."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb


TESTS={
    'V117':[('Right silver bracer','Cross belts'),('Right silver bracer','hip panel'),
            ('Right silver bracer','leg'),('hand','Field case'),('hand','leg'),
            ('hand','hip panel'),('Field case','sleeve'),('sleeve','Cross belts'),
            ('Loose locks','High collar'),('antler','High collar')],
    'V217':[(n,t) for n in ('antler','forks','inner leaves','outer leaves')
            for t in ('Open green crown','Curved green brim','Wheat hat piping')]+[
            ('ribbon','leg'),('ribbon','sleeve'),('ribbon','Bodice'),
            ('hand','leg'),('sleeve','leg'),('sleeve','floral stripe'),
            ('Curved green brim','shoulder flower')],
    'V317':[('turned fold','hand'),('turned fold','sleeve'),('turned fold','Rust placket'),
            ('turned fold','Placket stitch'),('turned fold','Front buckles'),('turned fold','leg'),('turned fold','shoe'),
            ('hand','Fluted skirt'),('hand','Hanging ties'),('Fluted skirt','shoe'),
            ('Fluted skirt','leg'),('Heavy plait','Bodice'),('Heavy plait','Geometric sash')],
    'V417':[('ear plait','raised ridges'),('ear plait','Spine tree'),('ear plait','sleeve'),
            ('antler','raised ridges'),('Fluted skirt','leg'),('Fluted skirt','shoe'),
            ('falling waves','hand'),('falling waves','sleeve'),('hand','Fluted skirt'),
            ('Spine tree','falling waves'),('falling waves','shoe')]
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
    for key in ('Cheeks and nose bridge','Bodice','Left sleeve','Right sleeve',
                'Left leg','Right leg','Left shoe','Right shoe','Left ribbon','Right ribbon',
                'Fluted skirt','Rust placket','Open green crown','Curved green brim'):
        if key in parts:
            tree,faces=surface(key)
            shells[key]=sum(1 for i,j in tree.overlap(tree) if j>i and set(faces[i]).isdisjoint(faces[j]))
    roots={s:len(surface(s+' antler')[0].overlap(surface('Cheeks and nose bridge')[0]))
           for s in ('Left','Right')}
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
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),brow_contacts=roots,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    reports=[]
    for code in args or TESTS:
        result=check(code)
        print('GRDN '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>2 or any(r['intersections'].values())
           or r['collapsed_uv'] or any(r['nonadjacent_self_crossings'].values())
           or not all(r['brow_contacts'].values()) for r in reports):
        raise ValueError('Guardian fit, geometry or UV check failed')
    if set(args or TESTS)==set(TESTS):
        target=SOURCE.parent/'production'/'horn-garden-checks.json'
        target.write_text(json.dumps(reports,indent=2)+'\n')
