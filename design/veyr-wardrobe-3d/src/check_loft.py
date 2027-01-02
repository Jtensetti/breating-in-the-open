"""Neutral tailoring checks and geometric rigid excursions before skinning."""
from pathlib import Path
import sys,bpy,json
from mathutils import Matrix,Vector
from math import radians
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=['Left','Right']
fit.CLEAR.update({
    'V111':[('Left chart pouch','Storm jacket'),('feelers','Pressure sight'),
            ('Vented collar','moustache'),('Vented collar','Crown knot'),('hand','leg straps')]
           +[(p,q) for p in ('fore wing','hind wing') for q in ('Left chart pouch','Right bell cuff','flight sleeve')],
    'V211':[('wing socket','side bindings'), ('Seat patch','Cropped vest'),('wing socket','Orange tree'),
            ('chest spray','sleeve'),('chest spray','side bindings'),('Seat patch','hand'),('feelers','Upturned collar')],
    'V311':[('hand','hop bell'),('hop bell','Hop panels'),('hop bell','Hop sprays')]
           +[('Right drawstring purse',q) for q in ('fore wing','hind wing','hand','hop bell')],
    'V411':[('chains','wing socket'),('Nape queue','Lace throat'),('Nape queue','Court coat'),
            ('hand','cuffs'),('Gilt bars','Ferry silk'),('Cross wrap','Ferry silk')]
           +[(p,q) for p in ('Post star','Cross wrap','Ferry silk') for q in ('hand','silver leg','wing socket')]
})
fit.CONTACT.update({
    'V111':[('Pressure sight','Brow cheek and chin'),('Vented collar','Storm jacket'),
            ('Folded bib','Diagonal closure'),('Left chart pouch','Left flight sleeve'),
            ('Left forearm plate','Left flight sleeve'),('Right bell cuff','Right flight sleeve')]
           +[(s+' vents','Vented collar') for s in sides],
    'V211':[('Seat patch','Breeches'),('Orange tree','Cropped vest'),('Upturned collar','Cropped vest')]
           +[(s+' '+k,'Cropped vest') for s in sides for k in ('chest spray','side bindings')]
           +[(s+' spur',s+' riding boot') for s in sides]+[(s+' feelers','Silver curls') for s in sides],
    'V311':[('Plaited knot','Saffron shirt'),('Hop clasp','Brushed silver'),('Right purse tie','Right drawstring purse'),
            ('Right purse tie','Hop panels'),('Braided sash','Hop panels')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('hand','arm'),('hop bell','hop embroidery'),
             ('calf bindings','field shoe'),('calf bindings','russet breeches')]],
    'V411':[('Post star','Ferry silk'),('Post star','Cross wrap'),('Gilt bars','Court coat')]
           +[(s+' chains','Court coat') for s in sides]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('chains','sleeve'),('cuffs','sleeve'),('high boot','silver leg')]]
})

def check(code):
    for s in sides:
        cloth={'V111':'Storm jacket','V211':'Cropped vest','V311':'Saffron shirt','V411':'Court coat'}[code]
        socket=s+' wing socket'
        fit.CONTACT[code].append((socket,cloth))
        for kind in (' fore wing',' hind wing'):
            fit.CONTACT[code].append((s+kind,socket))
    result=fit.inspect(code)
    ob={o.name:o for o in bpy.data.objects[code].children}
    failures=[]
    for group in ('clearance','attachment'):
        for r in result[group]:
            if bool(r['intersecting_triangle_pairs'])!=(group=='attachment'):failures.append(r)
    wings=[o for o in ob.values() if o.name.endswith(' wing')]
    body=fit.mesh_tree([o for o in ob.values() if not o.name.endswith((' wing',' wing socket'))],Matrix.Identity(4))
    sweep=[]
    for a in (0,10,20,30,40,50):
        moved={}
        for wing in wings:
            pivot=Matrix.Translation(wing.matrix_world@wing.data.vertices[6].co)
            rot=Matrix.Rotation(radians(a if wing.name.startswith('Right') else -a),4,'Y')
            tree=fit.mesh_tree([wing],pivot@rot@pivot.inverted())
            moved[wing.name]=tree
            n=len(tree.overlap(body))
            if n: failures.append((a,wing.name,n))
        hits=sum(len(i.overlap(j)) for i,j in combinations(moved.values(),2))
        sweep.append([a,hits,sum(len(t.overlap(body)) for t in moved.values())])
        if hits: failures.append((a,hits))
    result['wing_sweep']=sweep
    if code=='V411':
        stop=fit.mesh_tree(wings+[ob[s+' wing socket'] for s in sides],Matrix.Identity(4))
        samples=[]
        for side in sides:
            pivot=Matrix.Translation(Vector((0,-40,714))*1.901/907)
            for angle in range(-20,21,5):
                rot=Matrix.Rotation(radians(angle),4,'X')
                chain=fit.mesh_tree([ob[side+' chains']],pivot@rot@pivot.inverted())
                n=len(chain.overlap(stop))
                samples.append([side,angle,n])
                if n:failures.append(samples[-1])
        result['chain_sweep']=samples
    if failures:print('HITS',code,failures,flush=True)
    print('LOFT '+json.dumps(result),flush=True)
    return not failures and len(wings)==4

if __name__=='__main__':
    if not all([check(code) for code in sys.argv[sys.argv.index('--')+1:]]):
        raise ValueError('Check flight clearances')

