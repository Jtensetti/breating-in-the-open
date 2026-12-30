"""Verify the four Birdfolk women in neutral stance. The frame checks reuse these pairs."""
from pathlib import Path
import sys
import json
import bpy
import bmesh
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from validate_rig import Glb
from bird_women import UPPER,LOWER,BILL,IDS,TOES

FLIGHT=['fan '+str(i) for i in range(5)]
TAIL=['Tail fan '+str(i) for i in (-1,0,1)]
APRON='Cream embroidered apron'
SKIRT='Flowered bell skirt'
CAPE='Right copper silk'
GOWN='Sea blue train'
LENS='Thermal camera'
TESTS={plate:[('Left '+tip,'Right '+tip) for tip in TOES]+[(name,LOWER) for name in FLIGHT+TAIL]+[
       (wing,tail) for wing in FLIGHT for tail in TAIL] for plate in IDS}
TESTS['V106'] += [(LENS,BILL),(LENS,'Plum storm collar'),(BILL,'Plum storm collar'),
                   ('cargo pocket','Hip harness'),('ankle armour','toe'),('ankle armour','hallux')]
TESTS['V106'] += [(fan,'cargo pocket') for fan in FLIGHT]+[(fan,'Hip harness') for fan in FLIGHT]
TESTS['V206'] += [(BILL,'standing collar'),('ruby drop','standing collar'),('ruby drop','raised shoulder'),
                   ('Crescent','ruby drop'),('Left riding skirt','Right riding skirt'),
                   ('Left jacket vent','Right jacket vent')]
TESTS['V206'] += [(fan,garment) for fan in FLIGHT+TAIL for garment in ('riding skirt','jacket vent')]
TESTS['V306'] += [(APRON,SKIRT),(BILL,'Lace collar'),(SKIRT,LOWER),('hair ribbon','Golden crest'),
                   ('Left hair ribbon','Right hair ribbon')]
TESTS['V306'] += [(fan,garment) for fan in FLIGHT for garment in (SKIRT,APRON)]
TESTS['V406'] += [(BILL,'long drops'),(CAPE,LOWER),('long drops','Right sunburst pin'),
                   (GOWN,LOWER),('Left long drops','Right long drops'),('anklet','toe')]
TESTS['V406'] += [(fan,GOWN) for fan in FLIGHT]+[(fan,CAPE) for fan in TAIL+FLIGHT+['coverts',UPPER,GOWN]]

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
        print('AVIA '+json.dumps(result),flush=True)
        reports.append(result)
    if any(r['triangles']>18000 or r['materials']>2 or any(r['intersections'].values()) or r['collapsed_uv'] or
           any(r['nonadjacent_self_crossings'].values()) for r in reports):
        raise ValueError('Check Birdfolk fit, geometry and UVs')
