"""Reopen the four base studies to test clearances in metres.
The rigid reach and horn turns are pose probes, not rig or cloth tests.
"""
from pathlib import Path
import sys, json
from math import radians
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

SIDES=('Left','Right')
CLEAR={
    '422':[(p,q) for p in ('Ivory mask','open ear') for q in
           ('Curled fleece collar','Swept brim','Winter spire','Crossed throat cloth','Chest')]
          + [('Right lined skirt','Left lined skirt'),('lined skirt','leg'),('Saddle belt','sleeve')],
    '432':[(p,q) for p in ('Carrying face','Rear apron','side lacing')
           for q in ('gathered breeches','crescent hand','Knotted sash ends')]
          + [('side lacing','Striped sash'),('Rust folded hood','Horn mask seat'),
             ('Horn mask seat','open ear'),('Rust folded hood','open ear')],
    '442':[(p,q) for p in ('crescent hand','bare calf') for q in ('split linen trousers',)]
          + [('crescent hand','Left hip knot and lozenge fringe'),('Left bare arm','Right vine mantle')],
    '512':[(p,q) for p in ('ridged horn','Forks of grey beard') for q in
           ('Upturned collar','pointed rain cape','shoulder piece','front harness')]
          + [(p,q) for p in ('weathered hand','forearm','red breeches','knee patch')
             for q in ('long storm flap','pointed rain cape')]
}
CONTACT={
    '422':[(s+' scarlet shoots',s+' lined skirt') for s in SIDES]
          + [('Swept brim','Winter spire'),('Ivory mask','Violet mask seat'),
             ('Saddle belt','Rolled brass buckle'),('Curled fleece collar','Crossed throat cloth')],
    '432':[(s+' side lacing',p) for s in SIDES for p in ('Carrying face','Rear apron')]
          + [('Horn mask seat','Nape and speckled head'),('Horn mask seat','Ivory mask')],
    '442':[('Chest knot',s+' tied linen vest') for s in SIDES]
          + [(s+' plaited rope sandal',s+' foot and toes') for s in SIDES]
          + [('Left hip knot and lozenge fringe','Violet hip wrap')],
    '512':[(s+' ridged horn','Neck and face') for s in SIDES]
          + [(s+' pointed rain cape',p) for s in SIDES for p in (s+' front harness','Yoke and back ring')]
          + [(s+' weathered hand',s+' forearm') for s in SIDES]
}


def points(obj):
    m=obj.matrix_world
    return (m@v.co for v in obj.data.vertices)


def samples(parts):
    pairs=[('Ivory mask','Curled fleece collar'),('Ivory mask','Swept brim')]
    pairs+=[(s+' leg',s+' lined skirt') for s in SIDES]
    out=[]
    for src,dest in pairs:
        static=fit.mesh_tree([parts[dest]],Matrix.Identity(4))
        d=min(static.find_nearest(p)[3] for p in points(parts[src]))
        if d<=0:
            raise ValueError(('Invalid sampled clearance',src,dest))
        out.append(dict(vertices=src,surface=dest,nearest_sample_mm=round(d*1000,3)))
    return out


def setbacks(parts):
    # Plane normal is +Y, tangent to the apron at its foremost point.
    y=min(p.y for p in points(parts['Carrying face']))
    offset={s:round((min(p.y for p in points(parts[s+' side lacing']))-y)*1000,2) for s in SIDES}
    if min(offset.values())<=0:
        raise ValueError('Lacing projects past apron front')
    return dict(front_y_m=round(y,6),side_lacing_behind_plane_mm=offset)


def reach(parts):
    caps=['Right vine mantle','Raised ochre hood','Oval mask with two tactile crests','Chest knot',
          'Violet hip wrap','Left hip knot and lozenge fringe','Left split linen trousers','Right split linen trousers']
    stationary=fit.mesh_tree([parts[p] for p in caps],Matrix.Identity(4))
    pivot=Vector((91,0,730))*(1.905/916)
    m=Matrix.Translation(pivot)
    rows=[]
    for angle in range(0,116,5):
        q=Matrix.Rotation(radians(-angle),4,'X')
        arm=fit.mesh_tree([parts['Left bare arm'],parts['Left crescent hand']],m@q@m.inverted())
        n=len(arm.overlap(stationary))
        if n:raise ValueError(('Ferryman reach',angle,n))
        rows.append(dict(degrees=angle,intersections=n))
    return dict(axis='negative world X',pivot_m=[round(x,6) for x in pivot],targets=caps,samples=rows)


def horn_arc(parts,lift):
    pivot=Vector((0,-.013,1.651))
    held=fit.mesh_tree([parts['Upturned collar']],Matrix.Translation((0,0,lift)))
    horns=[parts[s+' ridged horn'] for s in SIDES]
    samples=[]
    q=Matrix.Translation(pivot)
    for angle in range(-90,91,10):
        turn=q@Matrix.Rotation(radians(angle),4,'Z')@q.inverted()
        moving=fit.mesh_tree(horns,turn)
        hits=len(moving.overlap(held))
        if hits:raise ValueError(('Horn strike',angle,lift,hits))
        samples.append(dict(degrees=angle,intersections=hits))
    return dict(axis='world Z',pivot_m=[round(x,6) for x in pivot],collar_lift_mm=round(lift*1000),samples=samples)


def inspect(code):
    result=fit.inspect(code)
    parts={o.name:o for o in bpy.data.objects[code].children}
    for test in ('clearance','attachment'):
        for row in result[test]:
            if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                raise ValueError((code,test,row))
    if code=='422':result['vertex_samples']=samples(parts)
    if code=='432':result['apron_plane']=setbacks(parts)
    if code=='442':result['rigid_reach']=reach(parts)
    if code=='512':
        tip=min(p.z for s in SIDES for p in points(parts[s+' pointed rain cape']))
        knees=min(p.z for s in SIDES for p in points(parts[s+' knee patch']))
        if tip>=knees:raise ValueError('Rain point above knee patch')
        result['tip_below_both_patches_mm']=round((knees-tip)*1000,2)
        result['rigid_horns']=[horn_arc(parts,lift) for lift in (0,.012,.02)]
    print('SNOW '+json.dumps(result),flush=True)


if __name__=='__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in ids:
        inspect(code)
