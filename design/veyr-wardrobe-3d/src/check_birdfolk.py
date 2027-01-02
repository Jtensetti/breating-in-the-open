"""Measure selected clearances at rest on the saved Birdfolk meshes.

Run with Blender in background mode. World-space triangle overlaps are exact
surface tests in this pose. Nearest distances are samples at mesh vertices,
not certified continuous clearances. No rigging or animation is assumed.
"""
from pathlib import Path
import json
import sys

import bpy
from mathutils.bvhtree import BVHTree


ROOT = Path(__file__).resolve().parents[1]
# Record the specific interfaces the drawing asks us to watch.
CASES = {
    '611': [('Snow line', 'wing root|long primaries|flight coverts'),
            ('Snow line', 'Barred tail fan'),
            ('Snow line', 'Quilted rescue vest'), ('Barred tail fan', 'Quilted rescue vest')],
    '621': [('Tail fan and black bars|Tail coverts', 'rear poppies'),
            ('Tail fan and black bars|Tail coverts', 'poppy coat skirt'),
            ('Tail fan and black bars', 'dark primaries|long grey secondaries')],
    '631': [('Gathered pear pocket', 'barred primaries|barred secondaries'),
            ('Barred tail fan|Olive tail coverts', 'Gathered pear pocket')],
    '641': [('Signal mantle on right wing', 'Left elbow|Left charcoal|Left inner|Left outer|Left leading'),
            ('Stepped pale tail', 'diagonal overskirt|split undercoat'),
            ('Long wind crest', 'Signal mantle on right wing'),
            ('Signal mantle on right wing', 'Right outer coverts|Right leading|Midnight cross wrap|Port lapel|Sea green wound sash')],
}


def inspect(code):
    if code not in CASES:
        raise ValueError('No Birdfolk test cases for '+code)
    path = ROOT/'blend'/(code+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    bpy.context.view_layer.update()
    parts = bpy.data.objects[code].children

    def group(pattern):
        verts, triangles = [], []
        for term in pattern.split('|'):
            matches = [obj for obj in parts if term in obj.name]
            if not matches:
                raise ValueError(code+' missing '+term)
            for obj in matches:
                offset = len(verts)
                verts.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
                triangles.extend(tuple(offset+i for i in t.vertices) for t in obj.data.loop_triangles)
        return BVHTree.FromPolygons(verts, triangles, all_triangles=True), verts

    def nearest(tree, points):
        return min(tree.find_nearest(p)[3] for p in points)

    report = {'id':code, 'checks':[]}
    for left, right in CASES[code]:
        a, pa = group(left)
        b, pb = group(right)
        report['checks'].append({
            'sections':[left, right],
            'intersecting_triangle_pairs':len(a.overlap(b)),
            'nearest_vertex_to_surface_mm':round(1000*min(nearest(a, pb), nearest(b, pa)), 1)
        })
    return report


if __name__ == '__main__':
    codes = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CASES)
    for code in codes:
        result = inspect(code)
        print('BIRD '+json.dumps(result), flush=True)
        if any(c['intersecting_triangle_pairs'] for c in result['checks']):
            raise ValueError('Inspect overlapping surfaces on '+code)
