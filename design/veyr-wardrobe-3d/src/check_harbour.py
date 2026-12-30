"""Reuse the neutral garment checks for three Knytlings and a Wingfolk pilot.
Run the separate membrane and material audit with check_wings.py -- 312.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

CLEAR = {
    '222': [('Curl',cloth) for cloth in ('skirt','Bound hem','Mirror sprays','Rear piping',
                                         'Rope girdle','Knot and weights')]
           + [('grip','skirt'),('grip','Knot and weights'),
              ('Right skirt','Left skirt'),('Knot and weights','skirt'),
              ('Rope girdle','sleeve'),('Hood','Smile and eyes'),('Crown fleece','Brow crowns')],
    '232': [(part,cloth) for part in ('Quay spiral','grip')
            for cloth in ('Front diagonal apron','Rear diagonal apron','Wound apple sash','Right hip knot')],
    '242': [('Speckled coil',cloth) for cloth in
            ('Linen undershirt','slate wrap','Double rope belt','Knotted rope ends')]
           + [('Folded hood',part) for part in
              ('Muzzle and throat','Mottled cheek pebbles','Granite spots and nuchal knobs','full sleeve')]
           + [('full sleeve','Cropped oilskin'),('full sleeve','Double rope belt'),
              ('mottled hand','Knotted rope ends'),('mottled hand','Double rope belt'),
              ('Linen undershirt','tucked breeches')],
    '312': [(wing,part) for wing in ('long wing','lesser wing')
            for part in ('Central ladder buckle','Centre back webbing','Gold flight harness',
                         'Diamond quilted flight coat','padded sleeve','ochre flight trousers')]
           + [('Front pouch','hand'),('Pouch lid and fastening','hand')]
}

CONTACT = {
    '222': [('Curl','Seat and tail root'),('Knot and weights','Rope girdle'),
            ('Right skirt','Rear piping'),('Left skirt','Rear piping')],
    '232': [('Quay spiral','Clove seat'),('Seven ears of grain','Cropped red coat'),
            ('Rear diagonal apron','Front diagonal apron')],
    '242': [('Speckled coil','Tail socket'),('Knotted rope ends','Double rope belt'),
            ('Cropped oilskin','Folded hood'),('Cropped oilskin','Canal brooch'),
            ('Cropped oilskin','Canal vine')],
    '312': [(side+' '+wing,side+' reinforced wing apertures')
            for wing in ('long wing','lesser wing') for side in ('Left','Right')]
           + [('Central ladder buckle','Centre back webbing'),('Front pouch','Chest pouch anchors'),
              ('Pouch lid and fastening','Front pouch')]
}



def spread():
    """Sample rigid orientation only. Each hinge is the first membrane row centre."""
    from math import radians
    from mathutils import Matrix, Vector
    from itertools import combinations
    import bpy
    objects = list(bpy.data.objects['312'].children)
    wings = [o for o in objects if o.name.endswith(' wing')]
    body = [o for o in objects if o not in wings and not o.name.endswith('wing apertures')]
    assert len(wings)==4 and body
    fixed=fit.mesh_tree(body,Matrix.Identity(4))
    pivot={o:sum((o.matrix_world @ v.co for v in o.data.vertices[:11]),Vector())/11 for o in wings}
    angles=list(range(0,91,10))
    rows=[]
    for angle in angles:
        moving={}
        for o in wings:
            sign=-1 if o.name.startswith('Left') else 1
            q=Matrix.Rotation(radians(sign*angle),4,'Y')
            delta=Matrix.Translation(pivot[o])
            moving[o]=fit.mesh_tree([o],delta @ q @ delta.inverted())
        body_hits=sum(len(moving[o].overlap(fixed)) for o in wings)
        cross_hits=sum(len(moving[a].overlap(moving[b])) for a,b in combinations(wings,2))
        rows.append(dict(degrees=angle,wing_to_body_pairs=body_hits,wing_to_wing_pairs=cross_hits))
    return {'pivot_m':{o.name:[round(x,6) for x in pivot[o]] for o in wings},
            'excluded':'Reinforced wing apertures','axis':'world Y mirrored','samples':rows}



if __name__ == '__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in ids:
        result=fit.inspect(code)
        if code=='312':
            result['rigid_wing_spread']=spread()
            for row in result['rigid_wing_spread']['samples']:
                if row['wing_to_body_pairs'] or row['wing_to_wing_pairs']:
                    raise ValueError(('Inspect spread',row))
        print('QUAY '+json.dumps(result),flush=True)
        for test in ('clearance','attachment'):
            for row in result[test]:
                if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                    raise ValueError((code,test,row))
