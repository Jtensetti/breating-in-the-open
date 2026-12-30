"""Fledgling fittings. Test the barred fan against hems around its anatomical pivot."""
from pathlib import Path
import sys,bpy,json
from mathutils import Matrix, Vector
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=('Right','Left')
fit.CLEAR.update({
    '613':[('Tail fan','Quilted mantle'),('wing','Blue braces'),('wing','knee patch'),('knee patch','ribbed cuff')],
    '623':[('Tail fan',key) for key in ('notched vest','linen fall','golden sprig','Gathered riding breeches','wing')]
           +[('Bound collar','Lower bill'),('wing','Gathered riding breeches')],
    '633':[('Tail fan','Raised overskirt'),('Tail fan','Split dance skirt'),('Raised overskirt','Split dance skirt'),
           ('wing','Raised overskirt'),('wing','Split dance skirt'),('wing','Two fringed falls')],
    '643':[('Tail fan','Back vented hem'),('wing','Quay flap'),('Lower bill','Neck wrap'),('wing','Reef knot'),
           ('web','rolled knicker'),('web','Front vented hem'),('web','Back vented hem')]
})
fit.CONTACT.update({
    '613':[('knee patch','Seat and gathered legs'),('Tail fan','Seat and gathered legs'),
           ('Blue braces','Waist binding'),('Blue braces','Quilted mantle'),('shank','middle toe'),
           ('shank','hallux'),('shank','ribbed cuff')],
    '623':[('Tail fan','Feather socket'),('Feather socket','Gathered riding breeches')]
           +[(a+' linen knot',s+' notched vest') for a in ('Upper','Middle','Lower') for s in sides]
           +[(s+' golden sprig',s+' notched vest') for s in sides]+[(s+' scaled foot',s+' wrapped shin') for s in sides],
    '633':[('Tail fan','Dance breeches'),('Split dance skirt','Pleated olive sash'),('Raised overskirt','Pleated olive sash'),
           ('Two fringed falls','Pleated olive sash'),('Wild rose stitches','Split flowered waistcoat'),
           ('toes','hooked claw 1'),('toes','scaled shank')],
    '643':[('Tail fan','Seat'),('Shoulder pin','Quay flap'),('Quay flap','Neck wrap'),('Reef knot','Oilskin')]
          +[(s+' web',s+' ankle') for s in sides]+[(s+' wing','Oilskin') for s in sides]
})
def check(code):
    result=fit.inspect(code)
    ob={o.name:o for o in bpy.data.objects[code].children}
    for check in ('clearance','attachment'):
        for row in result[check]:
            if bool(row['intersecting_triangle_pairs']) != (check=='attachment'):
                raise ValueError((code,check,row))
    unit={'613':1.12,'623':1.17,'633':1.15,'643':1.09}[code]/910
    guards={'613':['Quilted mantle'],'623':[s+' '+p for p in ['notched vest','linen fall'] for s in sides],
            '633':['Raised overskirt','Split dance skirt'],'643':['Back vented hem']}[code]
    guard=fit.mesh_tree([ob[k] for k in guards],Matrix.Identity(4))
    pivot=Matrix.Translation(Vector((0,66,432))*unit)
    result['tested_hems']=guards
    result['rigid_tail']=[]
    result['bounds_mm']=[]
    for axis in ['X','Z']:
        for deg in range(-24,25,4):
            mat=pivot @ Matrix.Rotation(radians(deg),4,axis) @ pivot.inverted()
            fan=ob['Tail fan']
            world=mat @ fan.matrix_world
            pts=[world @ v.co for v in fan.data.vertices]
            pts=[(v.x,v.z,-v.y) for v in pts]
            result['bounds_mm'].append([round(1000*f(q[d] for q in pts)) for f in (min,max) for d in range(3)])
            tail=fit.mesh_tree([ob['Tail fan']],mat)
            result['rigid_tail'].append([axis,deg,len(guard.overlap(tail))])
    if any(n for _,_,n in result['rigid_tail']):raise ValueError((code,'Tail crosses hem'))
    if code=='643':
        web=[ob[s+' web'] for s in sides]
        result['web_min_mm']=[round(1000*min((o.matrix_world@v.co).z for v in o.data.vertices),4) for o in web]
        if max(map(abs,result['web_min_mm']))>0.1:raise ValueError('Web above floor')
    return result

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        print('ROOK '+json.dumps(check(code)),flush=True)
