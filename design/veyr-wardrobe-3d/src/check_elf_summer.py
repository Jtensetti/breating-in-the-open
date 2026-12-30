"""Neutral fit of three early Elven costumes."""
import json
from pathlib import Path
import sys
import bpy
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE))
from validate_rig import Glb

TESTS = {
 'S101':[('Left gathered cuff','Hinge'),('Left gathered cuff','Upper casing'),
         ('Left gathered cuff','Forearm casing'),('Left gathered cuff','Shoulder cup'),
         ('gathered cuff','Bodice'),('Right inner pad','Right outer pad'),
         ('Left inner pad','Left outer pad'),('Left inner pad','Right inner pad'),
         ('Guide light','Nape drop'),('Guide light','Bodice'),('Left hand','leg')],
 'S301':[('bell','Rosette'),('bell','Striped sash'),('bell','Slit skirt'),
         ('bell','Sash tails'),('bell','hand'),('bell','leg'),('Slit skirt','leg'),
         ('Slit skirt','shoe'),('hand','Rosette'),('hand','Sash tails'),('Rosette','Slit skirt'),
         ('Silk brush','Striped sash'),('Braided hair','Bodice'),('Right shoe','Left shoe')],
 'S401':[('Long pearls','shoe'),('Long pearls','leg'),('Long pearls','Slit skirt'),
         ('Long pearls','hand'),('Long pearls','Jewel mantle'),('Long pearls','Mantle pearls'),
         ('Slit skirt','leg'),('Slit skirt','shoe'),('Mantle pearls','hand'),
         ('Jewel mantle','hand'),('Mantle pearls','Slit skirt'),('Jewel mantle','Slit skirt'),('Bun pins','long ear'),('Gold chain','long ear'),
         ('Right shoe','Left shoe')]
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
    for key in ('Bodice','Left sleeve','Right sleeve','Left leg','Right leg',
                'Left shoe','Right shoe','Cheeks and nose bridge'):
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
    assert len(glb.get('materials'))==2+(code=='S101')
    if code=='S101':
        assert max(max(m.get('emissiveFactor',[0])) for m in glb.get('materials'))>.7
    return dict(id=code,triangles=triangles,materials=len(glb.get('materials')),sheer=sheer,
                intersections=hits,nonadjacent_self_crossings=shells,collapsed_uv=bad)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports=[]
    for code in args:
        result=check(code)
        print('SEAS '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Elf fit, geometry or UV check failed')
    if '--' not in sys.argv:
        (SOURCE.parent/'production/elf-summer-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
