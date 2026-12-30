"""Validate selected interfaces on the saved forest guardian studies.
The two antler sweeps only sample rigid orientations. No rig or cloth solver.
"""
from pathlib import Path
from math import radians
import json
import sys
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_foxfolk import mesh_tree

TESTS = {
    '911': [('living antler','Berry stems'),
            ('autumn foliage','Berry stems'),
            ('living antler','Canvas pack'),
            ('Silver nape plait','Berry stems'),
            ('Left living antler','Right living antler')],
    '921': [('living antler','shoulder plait'),
            ('seasonal leaves','Rear plait and woven tendril'),
            ('shoulder plait','split jacket'),
            ('Rear plait and woven tendril','split jacket'),
            ('Gathered side knot and tails','Tooled leather belt'),
            ('Overlapping rust wrap','split jacket'),
            ('Rear plait and woven tendril','Green shoots and buds'),
            ('Gathered side knot and tails','Round flower buckle')],
    '931': [('Left antler','Right antler'),
            ('hand','Front saffron apron'),
            ('Pale seed pocket','Dark seed pocket'),
            ('Pale seed pocket','Pale seeds'),
            ('Dark seed pocket','Dark seeds'),
            ('Amber seed pocket','Amber seeds'),
            ('Dark seed pocket','Amber seed pocket'),
            ('Pale seeds','Dark seeds'),
            ('Dark seeds','Amber seeds'),
            ('Pale seeds','Amber seeds')],
    '941': [('Rope fall','Navy mantle'),
            ('Nape ropes','Navy mantle'),
            ('Shoulder ropes','Navy mantle'),
            ('autumn shoots','Rope fall'),
            ('alder antler','Pressed maple wreath'),
            ('Navy mantle','Right arm'),
            ('Navy mantle','Crossover bodice'),
            ('Reed skirt','Cross grain overskirt'),
            ('Saffron lining','Cross grain overskirt'),
            ('Saffron lining','Reed skirt'),
            ('leg','Reed skirt'),
            ('leg','Saffron lining'),
            ('hand','Cross grain overskirt'),
            ('Left leg','Right leg')]
}


def inspect(code):
    path = ROOT/'blend'/(code+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.view_layer.update()
    children = {o.name:o for o in bpy.data.objects[code].children}
    cache = {}

    def parts(name):
        return [children[name]] if name in children else [children[s+' '+name] for s in ['Left','Right']]

    def tree(name):
        if name not in cache:
            cache[name] = mesh_tree(parts(name), Matrix.Identity(4))
        return cache[name]

    def points(name):
        return [o.matrix_world @ v.co for o in parts(name) for v in o.data.vertices]

    result = {'id':code,'checks':[]}
    for a,b in TESTS[code]:
        count = len(tree(a).overlap(tree(b)))
        result['checks'].append({'sections':[a,b],'intersecting_triangle_pairs':count})

    if code in ('911','921'):
        if code=='911':
            targets=['Canvas pack','Berry stems','Pack flap with tree']
            axis,angles,base='X',list(range(0,-51,-5)),1.590
            leaves='autumn foliage'
        else:
            targets=['split jacket','flared three quarter sleeve','Tooled leather belt']
            axis,angles,base='Z',list(range(-90,91,10)),1.612
            leaves='seasonal leaves'
        crown=parts('living antler')+parts(leaves)
        shift=Matrix.Translation(Vector((0,0,base)))
        samples=[]
        for angle in angles:
            transform=shift @ Matrix.Rotation(radians(angle),4,axis) @ shift.inverted()
            sample=mesh_tree(crown,transform)
            samples.append([len(sample.overlap(tree(name))) for name in targets])
        result['rigid_crown']={'axis':'world '+axis,'assumed_pivot_m':[0,0,base],
            'degrees':angles,'targets':targets,'triangle_pairs_by_angle_and_target':samples}
        if code=='911':
            end_points=[transform @ o.matrix_world @ v.co for o in crown for v in o.data.vertices]
            result['last_angle_vertex_to_surface_mm']={
                target:round(min(tree(target).find_nearest(p)[-1] for p in end_points)*1000,1)
                for target in targets}
        else:
            result['lowest_knot_tail_m']=round(min(p.z for p in points('Gathered side knot and tails')),4)
            result['lowest_plait_m']=round(min(p.z for p in points('shoulder plait')+points('Rear plait and woven tendril')),4)
    if code=='931':
        # The mouth of each bag is the tenth row of its 23-column shell.
        # Check the horizontal footprint, without treating this as retention in motion.
        rows=[]
        for colour in ['Pale','Dark','Amber']:
            bag=points(colour+' seed pocket')[9*23:10*23]
            seeds=points(colour+' seeds')
            misses=0
            for v in seeds:
                inside=False
                for a,b in zip(bag,bag[1:]+bag[:1]):
                    if (a.y>v.y)!=(b.y>v.y) and v.x < (b.x-a.x)*(v.y-a.y)/(b.y-a.y)+a.x:
                        inside=not inside
                if not inside:
                    misses+=1
            rows.append({'pocket':colour,'vertices':len(seeds),'outside_mouth_projection':misses})
        result['seed_footprints']=rows
    if code=='941':
        cloth=tree('Navy mantle')
        result['nearest_hair_vertex_to_mantle_mm']={
            name:round(min(cloth.find_nearest(p)[-1] for p in points(name))*1000,2)
            for name in ['Rope fall','Nape ropes','Shoulder ropes']}
    return result


if __name__ == '__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    for code in ids:
        result=inspect(code)
        print('GROVE '+json.dumps(result),flush=True)
        sweep=result.get('rigid_crown',{}).get('triangle_pairs_by_angle_and_target',[])
        if any(c['intersecting_triangle_pairs'] for c in result['checks']) or any(any(row) for row in sweep):
            raise ValueError('Inspect overlapping surfaces on '+code)
        if any(row['outside_mouth_projection'] for row in result.get('seed_footprints',[])):
            raise ValueError('Inspect seed placement on '+code)
