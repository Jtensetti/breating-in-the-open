"""Rest pose clearance, topology and UV checks for Salt Hoof's four men.

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_men.py -- 712 722 732 742
"""
from pathlib import Path
import json
import sys
import bpy
import bmesh
from math import radians
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


DIR=Path(__file__).resolve().parents[1]
UPPER='Shoulders and continuous sleeves'
LOWER='Joined seat and folded trousers'
TAIL='White tipped brush'
PAW='working paw'
SASH='Knotted silk ends'
CLEAR={
    '712':[(TAIL,'jacket point'),('Left climbing coil',LOWER),('Left climbing coil',PAW)],
    '722':[(TAIL,'riding skirt'),(TAIL,'scarlet feather grass'),('riding skirt',LOWER),(SASH,PAW)],
    '732':[(TAIL,'back apron'),(TAIL,'vented jacket'),('split apron',LOWER),('vented jacket','back apron'),('vented jacket','split apron'),(SASH,PAW)],
    '742':[(TAIL,'lower tunic'),(TAIL,'rain shingle'),('rain shingle','lower tunic'),('rain shingle',PAW),('Right shoulder mantle',UPPER),(SASH,PAW)],
}


def check(code):
    bpy.ops.wm.open_mainfile(filepath=str(DIR/'blend'/(code+'.blend')),load_ui=False)
    bpy.context.view_layer.update()
    parts={o.name:o for o in bpy.data.objects[code].children}
    def tree(name, rotation=Matrix.Identity(4), thigh=False):
        objects=[parts[name]] if name in parts else [parts[s+' '+name] for s in ('Left','Right')]
        verts,faces=[],[]
        for o in objects:
            n=len(verts)
            points=[o.matrix_world@v.co for v in o.data.vertices]
            verts.extend(rotation@p for p in points)
            for t in o.data.loop_triangles:
                if thigh and not all(points[k].x>0 and .59<points[k].z<.865 for k in t.vertices):
                    continue
                faces.append(tuple(i+n for i in t.vertices))
        return BVHTree.FromPolygons(verts,faces,all_triangles=True)

    contacts={a+' vs '+b:len(tree(a).overlap(tree(b))) for a,b in CLEAR[code]}
    # Rigid clearance probes only. The bending thigh and brush require a rig pass.
    probes={}
    scale=max((o.matrix_world@v.co).z for o in parts.values() for v in o.data.vertices)/910
    if code=='712':
        pivot=Matrix.Translation(Vector((46,2,445))*scale)
        for degrees in range(0,91,15):
            motion=Matrix.Rotation(radians(degrees/4),4,'Z')@Matrix.Rotation(radians(-degrees),4,'X')
            probes[str(degrees)]=len(tree(LOWER,pivot@motion@pivot.inverted(),True).overlap(tree('Left climbing coil')))
    else:
        pivot=Matrix.Translation(Vector((0,60,499))*scale)
        axis='Y' if code=='732' else 'X'
        targets=[tree(b) for a,b in CLEAR[code] if a==TAIL]
        for degrees in (range(-12,13,3) if code=='732' else range(0,21,4)):
            motion=Matrix.Rotation(radians(degrees),4,axis)
            brush=tree(TAIL,pivot@motion@pivot.inverted())
            probes[str(degrees)]=sum(len(brush.overlap(t)) for t in targets)
    shells={}
    for name in (UPPER,LOWER):
        bm=bmesh.new()
        obj=parts[name]
        bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
        seen=set()
        todo=[bm.verts[0]]
        while todo:
            v=todo.pop()
            if v not in seen:
                seen.add(v)
                todo.extend(e.other_vert(v) for e in v.link_edges)
        nonmanifold=sum(not e.is_manifold for e in bm.edges)
        assert not nonmanifold and len(seen)==len(bm.verts)
        bm.free()
        tri=[set(t.vertices) for t in obj.data.loop_triangles]
        bvh=tree(name)
        shells[name]=sum(a<b and tri[a].isdisjoint(tri[b]) for a,b in bvh.overlap(bvh))
    assert all(o.data.uv_layers.active for o in parts.values())
    tris=sum(len(o.data.loop_triangles) for o in parts.values())
    print('DEN '+json.dumps(dict(id=code,triangles=tris,intersections=contacts,
                                 nonadjacent_self_crossings=shells,rigid_probe_pairs_by_degree=probes)),flush=True)
    return not any(contacts.values()) and not any(shells.values()) and tris<=18000


if __name__=='__main__':
    codes=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    if not all([check(i) for i in codes]):
        raise ValueError('Check budget or intersecting surfaces')
