"""Neutral garment tests for the four Salt Hoof variations.

    blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_variations.py
The shared checker also prints a rigid tail lift in four-degree increments.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_fox_men as tests

CASES={
    'V115':[(tests.TAIL,'Cropped split jacket'),('Ice goggles','amber gaze'),
            ('Padded hood','cupped ear'),('Padded hood','Ice goggles'),
            ('Right thigh pocket',tests.PAW)],
    'V215':[(tests.TAIL,'breeches point'),(tests.TAIL,'Coach braces'),
            ('breeches point',tests.LOWER),('Knotted neckerchief',tests.PAW)],
    'V315':[(tests.TAIL,'banquet skirt'),('Front apron',tests.LOWER),
            ('banquet skirt',tests.LOWER),('Long medallion','Short medallion'),
            ('Long medallion',tests.UPPER),('Short medallion',tests.UPPER)],
    'V415':[(tests.TAIL,'brocade skirt'),('brocade skirt',tests.PAW),
            ('brocade skirt',tests.LOWER),('Left purse','brocade skirt'),
            ('Left purse',tests.PAW),('Left purse',tests.LOWER)]
}

def study(code):
    """Report plate-specific reach limits separately from the neutral gate."""
    if not tests.check(code):
        return False
    parts={o.name:o for o in tests.bpy.data.objects[code].children}
    factor=max((o.matrix_world@v.co).z for o in parts.values() for v in o.data.vertices)/910
    def points(name):
        o=parts[name]
        return [o.matrix_world@v.co for v in o.data.vertices]

    if code=='V115':
        # Rearward extent about the spine axis. Do not invent a seat or a headrest.
        reach={a:round(1000*max((tests.Matrix.Rotation(tests.radians(a),4,'Z')@v).y
                                for v in points('Padded hood')),1) for a in range(0,61,10)}
        print('Padded hood rearward extent in mm by yaw',reach,flush=True)
        return True

    def bvh(name,matrix):
        o=parts[name]
        return tests.BVHTree.FromPolygons([matrix@v for v in points(name)],
              [tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)

    def swing(name,pivot,axis,targets):
        p=tests.Matrix.Translation(tests.Vector(pivot)*factor)
        target_trees=[bvh(n,tests.Matrix.Identity(4)) for n in targets]
        pairs={}
        for angle in range(-18,19,3):
            tree=bvh(name,p@tests.Matrix.Rotation(tests.radians(angle),4,axis)@p.inverted())
            pairs[angle]=sum(len(tree.overlap(t)) for t in target_trees)
        print(name,'vs',targets,'rigid',axis,'sweep by degrees',pairs,flush=True)

    if code=='V215':
        swing(tests.TAIL,(0,60,499),'Y',['Left breeches point','Right breeches point'])
    if code=='V315':
        for name in ('Short medallion','Long medallion'):
            swing(name,(0,-63,707),'X',['Open orange shirt',tests.UPPER])
    if code=='V415':
        targets=['Left brocade skirt','Right brocade skirt']
        swing(tests.TAIL,(0,60,499),'Y',targets)
        swing('Left purse',(60,-57,539),'X',targets)
    return True


if __name__=='__main__':
    tests.CLEAR.update(CASES)
    codes=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CASES)
    if not all([study(i) for i in codes]):
        raise ValueError('Check budget or intersecting surfaces')
