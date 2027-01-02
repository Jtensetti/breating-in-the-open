"""Neutral garment tests and a rigid fit test for the bell on the envoy.
The bell is moved through independent orientations, never simulated.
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
    '811': [('Brass rescue ring','Integral fur lined hood'),
            ('Brass rescue ring','Broad padded shoulders and body'),
            ('Pale tail','Short back skirt'),
            ('Shoulder webbing','Integral fur lined hood'),
            ('Shoulder webbing','Broad padded shoulders and body'),
            ('Shoulder webbing','storm sleeve'),
            ('Large front patch pocket','paw and claws')],
    '821': [('round ear','Perforated straw crown'),
            ('round ear','Wide woven brim'),
            ('round ear','Indigo hatband with gilt sprigs'),
            ('Short tail','flaring coat skirt'),
            ('Short tail','raised cornflowers'),
            ('embroidered cuff','flaring coat skirt'),
            ('pleated ventilation gusset','Four curved brass clasps')],
    '831': [('rounded ear','Blue kerchief'),
            ('rounded ear','Gold flowers'),
            ('rounded ear','Nape knot'),
            ('gathered cuff','Striped apron'),
            ('paw','Striped apron')],
    '841': [('Asymmetric aubergine mantle','Right flared sleeve'),
            ('Asymmetric aubergine mantle','Bear head and ruff'),
            ('Hollow presentation bell','Offset front and chest')],
}
TARGETS = ['Bear head and ruff','Offset front and chest','Right inset collar',
           'Left inset collar','Five paw-wide clasps','Asymmetric aubergine mantle',
           'Cream magnolias in relief']


def inspect(code):
    path = ROOT/'blend'/(code+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.view_layer.update()
    children = {o.name:o for o in bpy.data.objects[code].children}
    def tree(name):
        parts = [children[name]] if name in children else [children[s+' '+name] for s in ['Left','Right']]
        return mesh_tree(parts,Matrix.Identity(4))

    result = {'id':code,'checks':[]}
    for a,b in TESTS[code]:
        count = len(tree(a).overlap(tree(b)))
        result['checks'].append({'sections':[a,b],'intersecting_triangle_pairs':count})
    if code == '811':
        ring = children['Brass rescue ring']
        points = [ring.matrix_world @ v.co for v in ring.data.vertices]
        result['ring_extent_mm'] = [round(1000*(max(v[i] for v in points)-min(v[i] for v in points)),2)
                                    for i in range(3)]
        for part in ['Shoulder webbing','Back load tab']:
            if not tree(ring.name).overlap(tree(part)):
                raise ValueError('Ring detached from '+part)
    if code == '821':
        result['inserts'] = {}
        for side in ['Left','Right']:
            gusset = children[side+' pleated ventilation gusset']
            stud = tree(side+' gusset stud')
            # Row four of the first grid crosses the widest part of the front pleat.
            pts = [gusset.matrix_world @ gusset.data.vertices[3*21+i].co for i in range(21)]
            span = (pts[-1]-pts[0]).length
            arc = sum((b-a).length for a,b in zip(pts,pts[1:]))
            if arc<=span or not stud.overlap(tree(gusset.name)) or not stud.overlap(tree(side+' work sleeve')):
                raise ValueError(side+' ventilation pleat or stud needs inspection')
            result['inserts'][side] = {'span_mm':round(span*1000,2),'pleated_length_mm':round(arc*1000,2),
                                      'stud_contacts_sleeve_and_insert':True}
    if code == '841':
        pivot = Vector((-55,-141,714))*(2.12/906)
        shift = Matrix.Translation(pivot)
        fixed = [tree(name) for name in TARGETS]
        moving = [children[name] for name in ['Hollow presentation bell','Hanging clapper']]
        angles = list(range(-18,19,3))
        samples = []
        for angle in angles:
            transform = shift @ Matrix.Rotation(radians(angle),4,'Y') @ shift.inverted()
            sample = mesh_tree(moving,transform)
            samples.append([len(sample.overlap(target)) for target in fixed])
        result['bell_fit'] = {'axis':'world Y','pivot_world_m':[round(x,7) for x in pivot],
            'degrees':angles,'targets':TARGETS,'triangle_pairs_by_angle_and_target':samples}
    return result


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    for code in ids:
        result = inspect(code)
        print('BEAR '+json.dumps(result),flush=True)
        sweep = result.get('bell_fit',{}).get('triangle_pairs_by_angle_and_target',[])
        if any(c['intersecting_triangle_pairs'] for c in result['checks']) or any(any(row) for row in sweep):
            raise ValueError('Inspect overlapping surfaces on '+code)
