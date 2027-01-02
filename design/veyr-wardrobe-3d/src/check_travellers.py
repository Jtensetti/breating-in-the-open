"""Selected static clearances and attachments on four saved studies.
Contact means triangle intersection at a fastening in the standing mesh.
It cannot establish that the pieces will follow one another in motion.
"""
from pathlib import Path
import json
import sys
import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_foxfolk import mesh_tree

CLEAR = {
    '112': [(cloth,part)
            for cloth in ('front waistcoat','back waistcoat','shoulder seam and armhole')
            for part in ('Neck chest and abdomen','deltoid arm and forearm')]
            + [('relaxed hand','strapped bellows pocket'),
               ('Left hip rope coil','strapped bellows pocket'),
               ('Lake stone and braided necklace','Neck chest and abdomen'),
               ('Lake stone and braided necklace','Swept silver hair')],
    '122': [(part,cloth)
            for part in ('long elven ear','shoulder plait','rear plait')
            for cloth in ('Peaked cap','Fur rolled hat edge and crest',
                          'Storm cape of cream fleece','High double collar')]
            + [('long elven ear','shoulder plait'),
               ('long elven ear','rear plait'),
               ('Diagonal overlap','Indigo underlap'),
               ('Cord and two nephrite pendants','independent coat skirt'),
               ('Right rearing horse','Left independent coat skirt'),
               ('Left rearing horse','Right independent coat skirt')],
    '132': [(beard,cloth)
            for beard in ('Red beard','River stone beard slide','Braided beard')
            for cloth in ('Open linen shirt','Felled shirt plackets','Cropped waistcoat')]
            + [('Three ears of barley','long curls')]
            + [(end+' malt apron',target) for end in ('Front','Back')
               for target in ('hand','Open linen shirt','plum breeches')],
    '212': [('Spiral tail',target) for target in
            ('Canvas seat','Hardware belt','Central back strap and keepers','open vest','seat pocket')]
            + [('open vest',target) for target in
               ('pebbled arm','front brace','rear brace','Central back strap and keepers')]
            + [('grip','Line coil'),('grip','bellows pocket'),
               ('darned knee','bellows pocket'),('Line coil','bellows pocket')]
}

CONTACT = {
    '112': [('Front waist knot and tassels',side+' front waistcoat') for side in ('Left','Right')]
           + [('Left hip rope coil','Left front waistcoat')],
    '122': [(side+' rearing horse',side+' independent coat skirt') for side in ('Left','Right')]
           + [('Three chest frogs','Indigo underlap'),('Three chest frogs','Diagonal overlap')]
           + [('Fourth frog below the belt',side+' independent coat skirt') for side in ('Left','Right')],
    '132': [('Three ears of barley','Cropped waistcoat')]
           + [(side+' turned cuff',side+' '+limb) for side in ('Right','Left')
              for limb in ('forearm','loose sleeve')],
    '212': [('Spiral tail','Buttonhole welt'),('Central back strap and keepers','Hardware belt'),
            ('Line coil','Hardware belt')]
           + [(side+' front brace','Hardware belt') for side in ('Right','Left')]
           + [(side+' rear brace','Central back strap and keepers') for side in ('Right','Left')]
           + [(side+' front brace',side+' rear brace') for side in ('Right','Left')]
}


def inspect(code):
    path = ROOT/'blend'/(code+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    bpy.context.view_layer.update()
    children = {o.name:o for o in bpy.data.objects[code].children}
    cache = {}

    def tree(name):
        if name not in cache:
            parts = [children[name]] if name in children else [children[s+' '+name] for s in ['Left','Right']]
            cache[name] = mesh_tree(parts,Matrix.Identity(4))
        return cache[name]

    result = {'id':code}
    for test,pairs in [('clearance',CLEAR[code]),('attachment',CONTACT[code])]:
        result[test]=[{'sections':[a,b], 'intersecting_triangle_pairs':len(tree(a).overlap(tree(b)))}
                      for a,b in pairs]
    return result


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    errors=[]
    for code in ids:
        result=inspect(code)
        print('TRAVEL '+json.dumps(result),flush=True)
        for test in ('clearance','attachment'):
            for row in result[test]:
                if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                    errors.append((code,test,row))
    if errors:
        raise ValueError(errors)
