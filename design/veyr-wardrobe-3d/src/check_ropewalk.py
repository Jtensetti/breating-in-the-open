"""Neutral garment tests, mirrored wing spread, and rigid mask tilt.
All orientation probes use the stored study meshes and static attachment points.
Run after export with Blender --python-exit-code 1 -P src/check_ropewalk.py.
"""
from pathlib import Path
import sys, json
from itertools import combinations
from math import radians
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

SIDES=('Left','Right')
WINGS=('long wing','lesser wing')
ROOTS={'322':'wing hinges','332':'wing roots','342':'reinforced wing apertures'}
CLEAR={
    '322':[(wing,part) for wing in WINGS for part in
           ('split vest','bound edges','saddle lilies','side fastenings','arm','hand')]
          + [('side fastenings','arm'),('hand','split vest')]
          + [('Pollen feelers',part) for part in ('Wind-curled brim','Pinched felt crown','Madder hat cord')],
    '332':[(wing,part) for wing in WINGS for part in
           ('Forest waistcoat','Pointed hide apron','Red waist wrap','Left hip knot','loose sleeve')]
          + [('Pointed hide apron',part) for part in
             ('gathered breeches','Seat','forearm','hand')]
          + [('Left hip knot','hand'),('turned cuff','Forest waistcoat'),
             ('wing roots','Forest waistcoat'),('wing roots','Open linen shirt')],
    '342':[(wing,part) for wing in WINGS for part in
           ('Left leaf cape','Vented midnight coat','Right bound shoulder','brocade sleeve',
            'Crossed ochre sash','Right sash knot and fringed ends')]
          + [('hand','Right sash knot and fringed ends'),
             ('Right sash knot and fringed ends','striped voluminous trousers'),
             ('Right sash knot and fringed ends','Vented midnight coat')],
    '412':[(part,'Tucked cowl') for part in ('Carved mask','Mask seat','Azure sockets')]
          + [('crescent hand',part) for part in
             ('Flap and stud','Gusseted thigh pocket','billowed trouser')]
          + [('bare arm','open jerkin'),('open jerkin','Gathered waist and fly')]
}
CONTACT={
    code:[(s+' '+wing,s+' '+root) for s in SIDES for wing in WINGS]
    for code,root in ROOTS.items()
}
CONTACT['322'] += [(s+' '+k,s+' split vest') for s in SIDES for k in ('saddle lilies','side fastenings')]
CONTACT['332'] += [(s+' wing roots','Orchard worker torso') for s in SIDES]
CONTACT['332'] += [('Pointed hide apron',p) for p in ('Press cloth ties','Red waist wrap','Left hip knot')]
CONTACT['342'] += [('Left leaf cape','Vented midnight coat'),('Right sash knot and fringed ends','Crossed ochre sash')]
CONTACT['412'] = [('Carved mask','Mask seat'),('Carved mask','Azure sockets'),
                  ('Flap and stud','Gusseted thigh pocket'),('Gusseted thigh pocket','Right billowed trouser'),
                  ('Y back brace','Gathered waist and fly')] + [(s+' front brace','Gathered waist and fly') for s in SIDES]


def spread(code,parts):
    wings=[o for o in parts if o.name.endswith(' wing')]
    body=[o for o in parts if o not in wings and not o.name.endswith(ROOTS[code])]
    assert len(wings)==4 and body
    fixed=fit.mesh_tree(body,Matrix.Identity(4))
    pivot={o:sum((o.matrix_world@v.co for v in o.data.vertices[:11]),Vector())/11 for o in wings}
    rows=[]
    for angle in range(0,91,10):
        moving={}
        for o in wings:
            t=Matrix.Translation(pivot[o])
            q=Matrix.Rotation(radians(-angle if pivot[o].x>0 else angle),4,'Y')
            moving[o]=fit.mesh_tree([o],t@q@t.inverted())
        body_hits=sum(len(moving[o].overlap(fixed)) for o in wings)
        cross_hits=sum(len(moving[a].overlap(moving[b])) for a,b in combinations(wings,2))
        rows.append(dict(degrees=angle,wing_to_body_pairs=body_hits,wing_to_wing_pairs=cross_hits))
    return {'pivot_m':{o.name:[round(x,6) for x in pivot[o]] for o in wings},
            'excluded':ROOTS[code],'axis':'world Y mirrored','samples':rows}


def nod(parts):
    cowl=next(o for o in parts if o.name=='Tucked cowl')
    mask=[o for o in parts if o.name in ('Carved mask','Mask seat','Azure sockets')]
    held=fit.mesh_tree([cowl],Matrix.Identity(4))
    pivot=Vector((0,-.0134,1.732))
    rows=[]
    for a in range(0,31,3):
        q=Matrix.Translation(pivot)
        transform=q@Matrix.Rotation(radians(a),4,'X')@q.inverted()
        moving=fit.mesh_tree(mask,transform)
        hits=len(moving.overlap(held))
        d=min(held.find_nearest((transform@o.matrix_world)@v.co)[3] for o in mask for v in o.data.vertices)
        rows.append(dict(degrees=a,intersections=hits,nearest_sample_mm=round(1000*d,2)))
    return dict(pivot_m=[round(x,6) for x in pivot],axis="world X",samples=rows)

def raised_edge(parts):
    # Apply a smooth offset only to the free edge. Restore the source coordinates.
    cape=next(o for o in parts if o.name=='Left leaf cape')
    inv=cape.matrix_world.inverted().to_3x3()
    coords=[v.co.copy() for v in cape.data.vertices]
    peak=0
    try:
        for v in cape.data.vertices:
            z=(cape.matrix_world@v.co).z
            f=min(1.,max(0.,(1.45-z)/.123))**1.5
            v.co+=inv@Vector((0,.007*f,.024*f))
            peak=max(peak,f)
        if peak==0:
            raise ValueError('Cape edge did not move')
        cape.data.update()
        probe=spread('342',parts)
        return {'applied_up_mm':round(24*peak,2),'applied_aft_mm':round(7*peak,2),
                'samples':probe['samples']}
    finally:
        for v,co in zip(cape.data.vertices,coords):
            v.co=co
        cape.data.update()


def verify(code):
    result=fit.inspect(code)
    parts=list(bpy.data.objects[code].children)
    if code in ROOTS:
        # The first mesh row is the 11 point hinge line in these three scripts.
        sweep=result['rigid_wing_spread']=spread(code,parts)
        if any(row['wing_to_body_pairs'] or row['wing_to_wing_pairs'] for row in sweep['samples']):
            raise ValueError((code,'Inspect wing spread',sweep))
        if code=='342':
            lift=result['manual_cape_lift']=raised_edge(parts)
            if any(row['wing_to_body_pairs'] or row['wing_to_wing_pairs'] for row in lift['samples']):
                raise ValueError((code,'Inspect the raised cape',lift))
        if code=='322':
            highest=max((o.matrix_world@v.co).z for o in parts if o.name.endswith('saddle lilies')
                        for v in o.data.vertices)
            diff=min(v[2] for v in sweep['pivot_m'].values())-highest
            result['back_embroidery_below_lowest_pivot_mm']=round(diff*1000,1)
            lower=min((o.matrix_world@v.co).z for o in parts if o.name.endswith('wing hinges')
                      for v in o.data.vertices)
            result['back_embroidery_below_lowest_hinge_vertex_mm']=round((lower-highest)*1000,1)
            if diff<=0 or lower<=highest:
                raise ValueError('322 embroidery above lower pivot')
    else:
        tilt=result['rigid_mask_tilt']=nod(parts)
        if any(row['intersections'] or row['nearest_sample_mm']<=0 for row in tilt['samples']):
            raise ValueError((code,'Inspect the cowl',tilt))
    for test in ('clearance','attachment'):
        for row in result[test]:
            if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                raise ValueError((code,test,row))
    print('WALK '+json.dumps(result),flush=True)


if __name__=='__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in ids:
        verify(code)
