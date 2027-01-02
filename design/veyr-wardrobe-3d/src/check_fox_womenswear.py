"""Neutral-pose checks and rigid accessory probes for the additional Foxfolk women.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_fox_womenswear.py
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_fox_men as tests

TAIL=tests.TAIL
LOWER=tests.LOWER
PAW=tests.PAW
PLEATS=['hinged silk '+str(i) for i in range(6)]
CASES={
    'S107':[(TAIL,'rear case'),(TAIL,'side case'),(TAIL,'front case'),
            ('side case',PAW),('front case',PAW),('rear case',PAW)],
    'V107':[(TAIL,n) for n in PLEATS]+[(TAIL,'Orange hinge plates')]+
           [(n,LOWER) for n in PLEATS]+[(n,PAW) for n in PLEATS],
    'V307':[(TAIL,'indigo riding skirt'),(TAIL,'linen underdress'),(TAIL,'Memory apron'),
            ('Memory apron',LOWER),('Memory apron',PAW),('indigo riding skirt',LOWER),('linen underdress',LOWER)],
    'V407':[(TAIL,'royal skirt'),(TAIL,'pale underskirt'),(TAIL,'fur border'),
            ('Winter fan','cupped ear'),('Winter fan','White jaw and tapered muzzle'),
            ('pale underskirt',LOWER),('royal skirt',PAW)]
}


def static(code):
    result=tests.check(code)
    parts={o.name:o for o in tests.bpy.data.objects[code].children}
    if code=='V107':
        for side in ('Left','Right'):
            studs=parts[side+' retracting studs']
            rest=min((studs.matrix_world@v.co).z for v in studs.data.vertices)
            extent=rest-.016
            print(side,'stud clearance in mm, stored / extended',rest*1000,extent*1000)
            result=result and rest>0 and extent<0
    if code=='V407':
        def tree(name,motion=tests.Matrix.Identity(4)):
            o=parts[name]
            return tests.BVHTree.FromPolygons([motion@o.matrix_world@v.co for v in o.data.vertices],
                [tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
        collar=tree('Winter fan')
        head=['Guard hair and throat','White jaw and tapered muzzle','Left cupped ear','Right cupped ear']
        counts={}
        for angle in range(-65,66,5):
            mat=tests.Matrix.Rotation(tests.radians(angle),4,'Z')
            counts[angle]=sum(len(collar.overlap(tree(k,mat))) for k in head)
        print('Glance yaw in degrees and fan contacts',counts)
    return result


if __name__=='__main__':
    tests.CLEAR.update(CASES)
    codes=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CASES)
    if not all([static(code) for code in codes]):
        raise ValueError('Check budget or intersecting surfaces')
