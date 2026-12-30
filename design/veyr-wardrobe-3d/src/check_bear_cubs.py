"""Neutral-pose checks for the four Bearfolk children, in Blender.

This checks garment clearance in the saved studies and measures fittings
for the later actions. No animating, compression or simulated water here.
"""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_foxfolk import mesh_tree

TESTS = {
    '813': [('Sled tail','Seat reinforcement'),('Sled tail','Rear brace'),
            ('paw','knee reinforcement'),('scarf end','Wood toggle 602'),
            ('Wood toggle 425','paw'),('boot loop','knee reinforcement')],
    '823': [('Short tawny tail','riding skirt'),('Short tawny tail','red horse'),
            ('Oak toggle 495','Side knot'),('Oak toggle 563','Side knot'),
            ('Oak toggle 495','Short tie'),('paw','riding skirt'),('paw','Riding pocket')],
    '833': [('Cream brush','Rear apron'),('paw','coin pocket'),
            ('coin pocket','Long tie'),('coin pocket','Short tie'),
            ('coin pocket','Side knot'),('paw','apple and sprig')],
    '843': [('Water tail','jacket skirts'),('paw','sleeve'),
            ('paw','Long tie'),('Right leaf mantle','Right sleeve'),('paw','side insert'),
            ('Three wooden toggles','Cloth girdle')]
}
UNIT = {'813':1.326/894,'823':1.308/917,'833':1.342/894,'843':1.307/894}


def inspect(code):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    names = {o.name:o for o in bpy.data.objects[code].children}
    unit = UNIT[code]

    def tree(name):
        parts = [names[name]] if name in names else [names[s+' '+name] for s in ('Left','Right')]
        return mesh_tree(parts,Matrix.Identity(4))

    def points(name):
        obj = names[name]
        return [obj.matrix_world@v.co for v in obj.data.vertices]

    def span(pts,axis):
        return max(p[axis] for p in pts)-min(p[axis] for p in pts)

    report = dict(id=code,clearance=[dict(parts=[a,b],crossings=len(tree(a).overlap(tree(b))))
                                       for a,b in TESTS[code]])
    if code=='813':
        # The mitten is external to this study. Compare against the wider bare paw.
        paws = [span(points(s+' paw'),0) for s in ('Right','Left')]
        closures = [span(points('Wood toggle '+str(z)),0) for z in (425,517,602)]
        report.update(paw_span_m=round(max(paws),5), closure_span_m=[round(w,5) for w in closures])
        report['attachments'] = {name:bool(tree(name).overlap(tree('trousers'))) for name in
                                 ('Seat reinforcement','Right knee reinforcement','Left knee reinforcement')}
        for side in ('Left ','Right '):
            report['attachments'][side+'boot loop'] = bool(tree(side+'boot loop').overlap(tree(side+'boot')))
    if code in ('823','833','843'):
        knot = tree('Side knot')
        report['knot_offset_m'] = round(min(abs(v.x) for v in points('Side knot')),5)
        report['attachments'] = {name:bool(knot.overlap(tree(name)))
                                 for name in ('Cloth girdle','Long tie','Short tie')}
    if code=='833':
        report['pockets'] = []
        for side,opposite in [('Left','Right'),('Right','Left')]:
            pocket = side+' coin pocket'
            # The ring at z=407 is the mouth. Discount the piping on both sides
            # and the four-unit backing overlap. Size the palm at the knuckles.
            rim = points(pocket)[5*16:6*16]
            if any(abs(p.z/unit-407)>.02 for p in rim):
                raise ValueError('Pocket rim topology changed')
            knuckle = [p for p in points(opposite+' paw') if 394<p.z/unit<399]
            dims = [span(rim,i)-delta*unit for i,delta in enumerate((5,9))]
            hand = [span(knuckle,i) for i in range(2)]
            report['pockets'].append(dict(name=pocket, rim_m=[round(k,5) for k in dims],
                     knuckle_m=[round(k,5) for k in hand], clears=all(v>w for v,w in zip(dims,hand))))
            report['attachments'][pocket] = bool(tree(pocket).overlap(tree('Market apron')))
    return report


if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    reports = []
    for code in args:
        result = inspect(code)
        print('CUB '+json.dumps(result),flush=True)
        reports.append(result)
    for result in reports:
        if (any(test['crossings'] for test in result['clearance'])
           or not all(result.get('attachments',{}).values())
           or not all(v['clears'] for v in result.get('pockets',[]))):
            raise ValueError('Check rest fit on '+result['id'])
    if '--' not in sys.argv:
        (ROOT/'production'/'bear-cubs-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
