"""Neutral fastening checks and rigid wing excursions around the two pivots per side."""
import sys,json,bpy
from pathlib import Path
from math import radians
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

SIDES=['Right','Left']
torso='Joined shoulders sleeves wrists and palms'
fit.CLEAR.update({
    '313':[('snowflake mitten',p) for p in ['flaring coat panel','side fasteners','fingers']]
        + [('quilted knee','Split under hem'),('fingers','flaring coat panel')],
    '323':[('feelers',p) for p in ['Felt hat','Hat band and trailing ribbons','chin tie']],
    '333':[('side straps','festival sleeve'),('hand','side clasps'),('hand','Gathered skirt'),
           ('Square patch pocket','hand'),('back embroidery','bound slot')],
    '343':[('fingers',p) for p in ['Side closures','Sash knot and tails','Split rain skirt']]
        + [('Storm flap',torso),('Storm flap','bound slot'),('Dropped hood','bound slot')]
})
fit.CONTACT.update({
    '313':[('Hood braid','Dropped hood')]+[(s+' quilted knee','Joined seat and gathered legs') for s in SIDES]
        + [(s+' snowflake mitten',s+p) for s in SIDES for p in [' winter star',' keeper cord']]
        + [(s+' keeper cord','Coat placket and knots') for s in SIDES],
    '323':[('Domed buttons','Diagonal binding'),('Felt hat','Hat band and trailing ribbons')]
        + [('Felt hat',s+' chin tie') for s in SIDES]+[(s+' meadow embroidery',s+' saddle skirt') for s in SIDES],
    '333':[('Square patch pocket','Striped apron'),('Woven waistband','Striped apron')]
        + [(s+' '+a,s+' '+b) for s in SIDES for a,b in [('side clasps','side straps'),
           ('hand','festival sleeve'),('flower spray','mustard jacket')]],
    '343':[('Tide brooch','Storm flap'),('Tide brooch','Dropped hood'),('Sash knot and tails','Twisted sash'),
           ('Side closures','Split rain skirt'),('Side closures',torso)]
})

def test(code):
    for side in SIDES:
        fit.CONTACT[code].append((side+' bound slot',side+' mustard jacket' if code=='333' else torso))
        for kind in (' long wing',' lesser wing'):
            fit.CONTACT[code].append((side+kind,side+' bound slot'))
    result=fit.inspect(code)
    parts=list(bpy.data.objects[code].children)
    wings=[o for o in parts if o.name.endswith(' wing')]
    fixed=[o for o in parts if not o.name.endswith((' wing',' bound slot'))]
    body=fit.mesh_tree(fixed,Matrix.Identity(4))
    sweep=[]
    for angle in [0,15,30,45]:
        tests={}
        for wing in wings:
            # First transverse row of the leaf mesh sits on the hinge line.
            centre=wing.matrix_world@wing.data.vertices[5].co
            about=Matrix.Rotation(radians(angle*(1 if wing.name.startswith('Right') else -1)),4,'Y')
            moved=Matrix.Translation(centre)@about@Matrix.Translation(-centre)
            tree=fit.mesh_tree([wing],moved)
            tests[wing.name]=len(tree.overlap(body))
        sweep.append(dict(outward_degrees=angle,body_triangle_pairs=tests))
    result['rigid_sweep']=sweep
    print('ORCHARD '+json.dumps(result),flush=True)
    for group in ('clearance','attachment'):
        for row in result[group]:
            if bool(row['intersecting_triangle_pairs'])!=(group=='attachment'):
                raise ValueError((code,group,row))
    if len(wings)!=4 or any(any(item['body_triangle_pairs'].values()) for item in sweep):
        raise ValueError((code,sweep))

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        test(code)
