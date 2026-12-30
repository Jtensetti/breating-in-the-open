"""Saved Foxfolk garment clearance. No armatures, skinning, or simulation.
Use world-space meshes from the published Blender assets. Test the courier's
ears individually at fixed angles around an assumed vertical pivot.
"""
from pathlib import Path
from math import radians
import json
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


ROOT = Path(__file__).resolve().parents[1]
CASES = {
    '711': [('Winter brush', 'channel quilt and split skirt'),
            ('Winter brush', 'Diamond tail flap'),
            ('Diamond tail flap', 'channel quilt and split skirt')],
    '721': [('Red brush with ivory tip', 'split coat skirt'),
            ('Red brush with ivory tip', 'blue flax spray')],
    '731': [('White-tipped tail', 'Striped apron and tail opening'),
            ('White-tipped tail', 'Clove skirt'),
            ('Open cherry fold', 'Striped apron and tail opening')],
    '741': [('White-tipped brush', 'pointed coat tail'),
            ('Short pilot mantle', 'Right bunched sleeve'),
            ('Short pilot mantle', 'Bottle green coat'),
            ('Short pilot mantle', 'Left bunched sleeve')]
}
HAT = ['Perforated straw crown', 'Wide woven brim',
       'Sea blue twisted hatband', 'Knotted scarf and silk ends']


def mesh_tree(objects, matrix):
    points, triangles = [], []
    for obj in objects:
        off = len(points)
        transform = matrix @ obj.matrix_world
        points.extend(transform @ v.co for v in obj.data.vertices)
        triangles.extend(tuple(i+off for i in t.vertices) for t in obj.data.loop_triangles)
    if not triangles:
        raise ValueError('Missing mesh data')
    return BVHTree.FromPolygons(points, triangles, all_triangles=True)


def inspect(code):
    path = ROOT/'blend'/(code+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    bpy.context.view_layer.update()
    children = list(bpy.data.objects[code].children)

    def test_group(name, matrix=Matrix.Identity(4)):
        parts = [obj for obj in children if obj.name in (name, 'Left '+name, 'Right '+name)]
        if len(parts) != (1 if name in bpy.data.objects else 2):
            raise ValueError(code+' missing mesh for '+name)
        return mesh_tree(parts, matrix)

    report = {'id':code, 'checks':[]}
    for left, right in CASES[code]:
        overlaps = test_group(left).overlap(test_group(right))
        report['checks'].append({'sections':[left, right], 'intersecting_triangle_pairs':len(overlaps)})
    if code == '721':
        angles = list(range(0, 181, 5))
        hat = [test_group(name) for name in HAT]
        sweep = {'targets':HAT, 'unsigned_yaw_degrees':angles, 'ears':{}}
        for side, sign in [('Left',1), ('Right',-1)]:
            pivot = Vector((sign*39, 2, 843))*(1.793/906)
            move = Matrix.Translation(pivot)
            counts = []
            for angle in angles:
                turn = move @ Matrix.Rotation(radians(sign*angle),4,'Z') @ move.inverted()
                ear = test_group(side+' cupped fox ear', turn)
                counts.append([len(ear.overlap(target)) for target in hat])
            sweep['ears'][side] = {'pivot_world_m':[round(v,7) for v in pivot],
                                   'yaw_sign':sign,'triangle_pairs_by_angle_and_target':counts}
        report['rigid_ear_test'] = sweep
    return report


if __name__ == '__main__':
    codes = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CASES)
    for code in codes:
        result = inspect(code)
        print('FOX '+json.dumps(result), flush=True)
        ears = result.get('rigid_ear_test',{}).get('ears',{})
        if any(c['intersecting_triangle_pairs'] for c in result['checks']) or any(
                any(row) for ear in ears.values() for row in ear['triangle_pairs_by_angle_and_target']):
            raise ValueError('Inspect overlapping surfaces on '+code)
