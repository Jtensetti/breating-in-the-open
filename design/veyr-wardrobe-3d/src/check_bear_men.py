"""Rest-fit checks on the four adult Bearfolk men. No action clips are evaluated."""
import json
import sys
from pathlib import Path
from math import radians
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_foxfolk import mesh_tree

TESTS = {
    '812': [('paw','map case'),('Hemp rope coil','layered sleeve'),
            ('Hemp rope coil','map case'),('Short brush','Waxed cape and rain points')],
    '822': [('paw','quilted saddle skirt'),('paw','Long sash fall'),
            ('Round saddle tail','stitched moons'),('round ear','Rolled fleece collar')],
    '832': [('paw','apron return'),('paw','Hammer apron'),('lacing','Wound belt'),
            ('lacing','apron closure'),('Soot black tail','apron return')],
    '842': [('Left rolled sleeve','Right shoulder mantle'),('Right rolled sleeve','Right shoulder mantle'),
            ('Left rolled sleeve','Belt knot'),('Left rolled sleeve','Long sash fall'),
            ('Left paw','Long sash fall'),('Pale rear brush','jacket skirts')]
}


def inspect(code):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False)
    bpy.context.view_layer.update()
    pieces = list(bpy.data.objects[code].children)

    def objects(name):
        group = [o for o in pieces if o.name in (name,'Left '+name,'Right '+name)]
        if len(group) != (1 if name in bpy.data.objects else 2):
            raise ValueError(f'{code}: missing {name}')
        return group

    def tree(name, matrix=Matrix.Identity(4)):
        return mesh_tree(objects(name),matrix)

    result = dict(id=code,checks=[])
    for a,b in TESTS[code]:
        result['checks'].append(dict(pair=[a,b],overlaps=len(tree(a).overlap(tree(b)))))
    if code in ('822','832','842'):
        knot = tree('Belt knot')
        result['knot_contacts'] = {name:bool(knot.overlap(tree(name)))
                                   for name in ('Wound belt','Short sash fall','Long sash fall')}
    if code == '812':
        cloth = objects('Waxed cape and rain points')[0]
        points = [cloth.matrix_world@v.co for v in cloth.data.vertices]
        tips = [min((p for p in points if p.y>0 and p.x*s>0),key=lambda p:p.z) for s in (-1,1)]
        tips.append(min(points,key=lambda p:p.z))
        cases = tree('map case')
        result['vertical_drips'] = [
            dict(point_m=[round(x,6) for x in p], hit=cases.ray_cast(p,Vector((0,0,-1)),p.z)[0] is not None)
            for p in tips]
    if code == '822':
        fleece = tree('Rolled fleece collar')
        result['yaw_samples'] = []
        for angle in range(-60,61,10):
            turn = Matrix.Rotation(radians(angle),4,'Z')
            values = [len(tree(part,turn).overlap(fleece)) for part in ('round ear','Cap cord and tassel')]
            result['yaw_samples'].append(dict(degrees=angle,ears=values[0],tassel=values[1]))
    return result


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(TESTS)
    failed = []
    for code in args:
        result = inspect(code)
        print('BRUIN '+json.dumps(result),flush=True)
        if (any(r['overlaps'] for r in result['checks'])
                or not all(result.get('knot_contacts',{}).values())
                or any(r['hit'] for r in result.get('vertical_drips',[]))
                or any(r['ears'] or r['tassel'] for r in result.get('yaw_samples',[]))):
            failed.append(code)
    if failed:
        raise ValueError('Check rest fit on '+', '.join(failed))
