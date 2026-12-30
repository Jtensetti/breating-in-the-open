"""Standstill tests for the four Knytling children. Distances sample vertices only."""
from pathlib import Path
import sys, json, bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit
from check_shaft import minimum

SIDES=['Left','Right']
CLEAR={
    '213':[('Spiral tail',p) for p in ('Mustard snow cape','Olive smock','snow breeches','round knee guard','gripping hand')]
        + [(p,q) for p in ('Hood welt','Drooping knit hood','Face ribbing') for q in ('amber eye','Pale jaw')]
        + [('Mustard snow cape',p) for p in ('under sleeve','Olive smock')],
    '223':[('Spiral tail',p) for p in ('Scarlet wrap jacket','Split linen shirt','quilted trousers','gripping hand','fern scroll')]
        + [('Tail socket',p) for p in ('Scarlet wrap jacket','Split linen shirt')]
        + [('Crushed felt',p) for p in ('amber eye','Round skull','Pale jaw')]
        + [(p+' brass button',q) for p in ('Low','High') for q in ('gripping hand','gathered sleeve')],
    '233':[('Curl',p) for p in ('Cream apron bow','divided apron','Seat','leggings','Waistcoat back')]
        + [('gripping hand','divided apron'),('Embroidered brim','amber eye')]
        + [(p+' toggle',q+' loop') for p in ('Lower','Middle','Upper') for q in ('Lower','Middle','Upper') if p!=q],
    '243':[('Port spiral',p) for p in ('Ferry bag','Satchel strap','gripping hand','divided coat','gathers','Tunic lining')]
        + [('gripping hand',p) for p in ('Ferry bag','Satchel strap','Three toggles','Ticket pocket')]
        + [('Three toggles','Satchel strap'),('Three toggles','Ticket pocket')]
        + [('Violet shoulder cape',p) for p in ('cap sleeve','under sleeve','divided coat')]
}
CONTACT={
    '213':[('Spiral tail','Tail socket'),('Cross belts','Diamond slides'),('Four hole fastener','Storm yoke')]
        + [(s+' round knee guard',s+' snow breeches') for s in SIDES],
    '223':[(p+' brass button','Scarlet wrap jacket') for p in ('Low','Lower middle','Upper middle','High')]
        + [(s+' fern scroll','Scarlet wrap jacket') for s in SIDES]
        + [('Spiral tail','Tail socket'),('Crushed felt','Hidden hat lining'),
           ('Crushed felt','Sun faded hatband'),('Hidden hat lining','Round skull')],
    '233':[('Curl','Tail socket'),('Cream apron bow','Waistcoat back'),('Cream apron bow','Apron waistband')]
        + [(p+' toggle',p+' loop') for p in ('Lower','Middle','Upper')],
    '243':[('Port spiral','Tail socket'),('Ferry bag','Satchel strap'),('Bough brooch','Folded hood'),
           ('Bough brooch','Violet shoulder cape'),('Vine border','Violet shoulder cape')]
        + [(s+' gripping hand',s+' under sleeve') for s in SIDES]
}
SAMPLES={
    '213':[('Spiral tail','Mustard snow cape'),('Spiral tail','Olive smock')],
    '223':[('Spiral tail','Scarlet wrap jacket'),('Tail socket','Split linen shirt')],
    '233':[('Curl','Cream apron bow'),('Curl','Waistcoat back')],
    '243':[('Port spiral','Ferry bag'),('Left gripping hand','Satchel strap'),
           ('Violet shoulder cape','Right cap sleeve'),('Three toggles','Satchel strap')]
}

if __name__=='__main__':
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else CLEAR:
        result=fit.inspect(code)
        parts={o.name:o for o in bpy.data.objects[code].children}
        result['sections_with_uv']=sum(bool(o.data.uv_layers.active) for o in parts.values())
        if result['sections_with_uv']!=len(parts):
            raise ValueError((code,'missing UVs'))
        for test in ('clearance','attachment'):
            for row in result[test]:
                if bool(row['intersecting_triangle_pairs'])!=(test=='attachment'):
                    raise ValueError((code,test,row))
        result['vertex_samples']=[minimum(parts,a,b) for a,b in SAMPLES[code]]
        print('PORT '+json.dumps(result),flush=True)
