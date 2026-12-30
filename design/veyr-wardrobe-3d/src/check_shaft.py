"""Fittings at the stable, forge, court and shaft.
Measure the saved high-detail studies before building deformable versions.
"""
from pathlib import Path
import sys, json
from mathutils import Matrix
import bpy
from math import radians
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

SIDES=('Left','Right')
CLEAR={
    '522':[(p,q) for p in ('Cropped jacket','Jacket hem and collar','saddle flower')
           for q in ('Leather belt','Palmette buckle')]
           + [('hand','Leather belt'),('hand','laced breeches'),('ram horn','Jacket hem and collar')],
    '532':[(p,q) for p in ('Soot apron','Tucked knot and fringe')
           for q in ('hammer glove','gathered breeches','Rust jacket','riveted vambrace')]
          + [('Soot apron','Tucked knot and fringe'),('ridged horn','High split collar'),
             ('Bound plait','Rust jacket'),('Bound plait','High split collar'),
             ('riveted vambrace','hammer sleeve'),('riveted vambrace','Checked sash')],
    '542':[(p,q) for p in ('Right half mantle','Mantle gold laurel','Left hip knot and woven ends')
           for q in ('signing hand','forearm')]
          + [('pale ram horn','Standing split collar'),('signing hand','Split violet court coat')],
    '612':[(p,q) for p in ('barred primaries','spotted coverts','folded joint')
           for q in ('upper latch','lower latch','Winter tail fan','ochre vest')]
          + [('Winter tail fan',p) for p in ('wide indigo breeches','Seat','ochre vest','Back Y strap')]
          + [('amber eye','Hooked upper bill and cere'),('Standing rain collar','folded joint')]
}
CONTACT={
    '522':[(s+' saddle flower','Cropped jacket') for s in SIDES]
           + [(s+' hand',s+' wrist') for s in SIDES]+[('Palmette buckle','Leather belt')],
    '532':[(part,'Checked sash') for part in ('Soot apron','Tucked knot and fringe')]
           + [('Bound plait','Split whiskers')]
           + [(s+' riveted vambrace',s+' '+part) for part in ('hammer glove','freckled elbow') for s in SIDES],
    '542':[(p,'Right half mantle') for p in ('Mantle gold laurel','Sun wheel pin','Split violet court coat')]
           + [(s+' signing hand',s+' forearm') for s in SIDES]
           + [('Left hip knot and woven ends','Cross wound mist sash')],
    '612':[(s+' '+part,s+' ochre vest') for s in SIDES for part in ('inner fleece edge','lower latch','upper latch')]
           + [(s+' folded joint',s+' inner fleece edge') for s in SIDES]
           + [('Winter tail fan','Tail socket')]
}


def minimum(parts,src,dst):
    target=fit.mesh_tree([parts[dst]],Matrix.Identity(4))
    obj=parts[src]
    gap=min(target.find_nearest(obj.matrix_world@v.co)[3] for v in obj.data.vertices)
    return dict(vertices=src,surface=dst,nearest_sample_mm=round(gap*1000,3))


def heights(parts):
    belt=parts['Leather belt']
    top=max((belt.matrix_world@v.co).z for v in belt.data.vertices)
    result={}
    for name in ('Cropped jacket','Jacket hem and collar','Left saddle flower','Right saddle flower'):
        obj=parts[name]
        gap=min((obj.matrix_world@v.co).z for v in obj.data.vertices)-top
        if gap<=0:raise ValueError((name,'below the belt line'))
        result[name]=round(gap*1000,3)
    return result


def latches(parts):
    samples=[]
    for side,sign in [('Right',-1),('Left',1)]:
        fixed=fit.mesh_tree([parts[side+' '+name] for name in (
            'folded joint','barred primaries','spotted coverts','inner fleece edge')],Matrix.Identity(4))
        for name in ['upper latch','lower latch']:
            latch=parts[side+' '+name]
            for delta in range(0,21,2):
                moved=fit.mesh_tree([latch],Matrix.Translation((sign*delta*.001,0,0)))
                n=len(moved.overlap(fixed))
                samples.append({'name':latch.name,'outward_mm':delta,'triangle_pairs':n})
    return samples


def cuff_arc(parts):
    # The signer's two elbow axes are fixed. Flex both forearms forwards
    # to check the mantle pin, seam and raised leaves above the sightline.
    fixed=['Right half mantle','Mantle gold laurel','Sun wheel pin']
    targets=fit.mesh_tree([parts[p] for p in fixed],Matrix.Identity(4))
    records=[]
    for sign,side in [(-1,'Right'),(1,'Left')]:
        pivot=Vector((sign*134,3,585))*(1.847/916)
        t=Matrix.Translation(pivot)
        areas=[parts[side+' '+name] for name in ('forearm','signing hand','rolled linen cuff')]
        samples=[]
        for angle in range(0,116,5):
            q=Matrix.Rotation(radians(-angle),4,'X')
            moved=fit.mesh_tree(areas,t@q@t.inverted())
            hits=len(moved.overlap(targets))
            if hits:
                raise ValueError(('Inspect folded arm',side,angle,hits))
            samples.append(dict(degrees=angle,intersections=hits))
        records.append(dict(side=side,axis='negative world X',pivot_m=[round(x,6) for x in pivot],
                            targets=fixed,samples=samples))
    return records


def verify(code):
    result=fit.inspect(code)
    parts={o.name:o for o in bpy.data.objects[code].children}
    for test in ('clearance','attachment'):
        for row in result[test]:
            if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                raise ValueError((code,test,row))
    if code=='522':
        result['above_belt_mm']=heights(parts)
    if code=='532':
        result['vertex_samples']=[minimum(parts,s+' riveted vambrace',s+' hammer sleeve') for s in SIDES]
        result['vertex_samples'].append(minimum(parts,'Bound plait','High split collar'))
    if code=='542':
        result['rigid_cuff_arc']=cuff_arc(parts)
        result['vertex_samples']=[minimum(parts,'Right '+part,'Right half mantle')
                                  for part in ('forearm','signing hand')]
    if code=='612':
        rows=latches(parts)
        if len(rows)!=44 or any(r['triangle_pairs'] for r in rows):
            raise ValueError(('Inspect hardware clearance',rows))
        result['rigid_latch_translation']=rows
    print('SHAFT '+json.dumps(result),flush=True)


if __name__=='__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in ids:
        verify(code)
