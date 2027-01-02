"""Rest fit of four Hornfolk women. Inspect both Blender topology and exported UV0."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb


COMMON=[('horn','sleeve'),('horn','hand'),('hand','leg'),('Left shoe','Right shoe'),
        ('Left hand','Right hand')]
FOLDS=['Top checked fold','Middle checked fold','Bottom checked fold']
TESTS={
    'V105':COMMON+[(p,q) for p in ('tool case','webbing') for q in (
                       'hand','sleeve','shoe','heel coil')]+[
                    ('Work collar','horn'),('Left elbow cap','Left tool case'),
                    ('Orange vest','hand'),('heel coil','leg')],
    'V205':COMMON+[(p,q) for p in ('Left feather fan','Left feather ferrule') for q in (
                     'hand','sleeve','sleeve roses')]+[
                    ('Lariat','horn'),('Lariat','Left feather fan'),('Lariat','Left feather ferrule'),
                    ('Lariat','Copper fall'),('Lariat','sleeve'),('Lariat','sleeve roses'),
                    ('Lariat','Left hand'),('Lariat','leg'),('Lariat','Fitted jacket'),
                    ('Lariat','shoe'),('Copper fall','sleeve'),('Copper fall','sleeve roses')],
    'V305':COMMON+[(p,q) for p in FOLDS+['Rear checked loops','Rear lining','Floral point',
                     'grey coat','hem flowers','scrap pocket'] for q in ('leg','hand','shoe')]+[
                    ('Felt collar','horn'),('scrap pocket','sleeve'),
                    ('Thick offcut','scrap pocket'),('Thick offcut','grey coat')]+[
                    ('Strip '+str(j),p) for j in (1,2,3) for p in FOLDS+['Floral point']]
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
    for key in ('Cheeks and nose bridge','Fitted jacket','Left sleeve','Right sleeve',
                'Left leg','Right leg','Left shoe','Right shoe','Left upper','Right upper',
                'Left heel coil','Right heel coil','Left scrap pocket','Right scrap pocket',
                'Top checked fold','Middle checked fold','Bottom checked fold'):
        if key in parts:
            tree,faces=surface(key)
            shells[key]=sum(1 for i,j in tree.overlap(tree) if j>i and set(faces[i]).isdisjoint(faces[j]))
    roots={s:len(surface(s+' horn')[0].overlap(surface('Cheeks and nose bridge')[0]))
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
        print('SHIFT '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>2 or any(r['intersections'].values())
           or r['collapsed_uv'] or any(r['nonadjacent_self_crossings'].values())
           or not all(r['brow_contacts'].values()) for r in reports):
        raise ValueError('Hornfolk fit, geometry or UV check failed')
    if set(args or TESTS)==set(TESTS):
        target=SOURCE.parent/'production'/'horn-shift-checks.json'
        target.write_text(json.dumps(reports,indent=2)+'\n')
