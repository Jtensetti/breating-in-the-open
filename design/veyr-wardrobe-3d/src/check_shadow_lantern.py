"""Rest fit of the Shadowfolk. Inspect both Blender topology and exported UV0."""
import json
from pathlib import Path
import sys
from mathutils.bvhtree import BVHTree

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb


COMMON=[('Porcelain','sleeve'),('Porcelain','hand'),('hand','leg'),
        ('Left shoe','Right shoe'),('Left hand','Right hand'),('Left boot','Right boot')]
TESTS={
    'V104':COMMON+[(p,q) for p in ('translucent shell','seam') for q in (
                       'hand','leg','shoe','boot','greaves')]+[
                    ('Folding collar','Porcelain'),('Folding collar','lens'),
                    ('Storm hood','lens'),('hand','Cerise skirt')],
    'V204':COMMON+[(p,q) for p in ('velvet','border','velvet blooms') for q in (
                     'hand','leg','shoe','boot','buckle')]+[
                    ('pearl drops','lens'),('Black cowl','Porcelain'),
                    ('Brim','lens'),('Bow','lens'),('hand','Setting sun')],
    'V404':COMMON+[(p,q) for p in ('Tier 1','Tier 2','Tier 3') for q in (
                     'leg','hand','shoe','Gold waves')]+[
                    ('Wine collar','lens'),('Climbers','lens'),('Tier 1','Tier 3'),
                    ('Climbers','hand'),('Gold waves','Left leg')]
}


def check(code,tests=TESTS,extra_shells=None):
    root=SOURCE.parent
    from finish_shadow_lantern import tailored_model
    _,objects=tailored_model(code)
    parts={o.name:o for o in objects}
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
    hits={x+' vs '+y:len(surface(x)[0].overlap(surface(y)[0])) for x,y in tests[code]}
    shells={}
    if extra_shells is None:
        extra_shells=('Left translucent shell','Right translucent shell','Left velvet','Right velvet',
                      'Tier 1','Tier 2','Tier 3')
    for key in ('Porcelain','Fitted jacket','Left sleeve','Right sleeve',
                'Left leg','Right leg','Left shoe','Right shoe','Left boot','Right boot',*extra_shells):
        if key in parts:
            tree,faces=surface(key)
            shells[key]=sum(1 for i,j in tree.overlap(tree) if j>i and set(faces[i]).isdisjoint(faces[j]))
    roots={s:len(surface(s+' lens')[0].overlap(surface('Porcelain')[0]))
           for s in ('Left','Right')}
    glb=Glb(root/'rigged'/(code+'.glb'))
    alpha={m['name']:round(m['pbrMetallicRoughness']['baseColorFactor'][3],4)
           for m in glb.get('materials') if m.get('alphaMode')=='BLEND'}
    assert alpha=={'V104':{'Smoked rain shell':.36},
                   'V112':{'Turquoise rinse vest':.48}}.get(code,{})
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
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),lens_contacts=roots,
                blended=alpha,intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


def run(tests,stem,label,extra_shells=None):
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    reports=[]
    for code in args or tests:
        result=check(code,tests,extra_shells)
        print(label+' '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>(3 if r['id'] in ('V104','V112') else 2) or any(r['intersections'].values())
           or r['collapsed_uv'] or any(r['nonadjacent_self_crossings'].values())
           or not all(r['lens_contacts'].values()) for r in reports):
        raise ValueError('Shadowfolk fit, geometry or UV check failed')
    if set(args or tests)==set(tests):
        target=SOURCE.parent/'production'/('shadow-'+stem+'-checks.json')
        target.write_text(json.dumps(reports,indent=2)+'\n')



if __name__=='__main__':
    run(TESTS,'lantern','LANTERN')
