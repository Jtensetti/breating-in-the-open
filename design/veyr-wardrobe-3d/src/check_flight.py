"""Neutral tailoring checks and geometric rigid excursions before skinning."""
from pathlib import Path
import sys,bpy,json
from mathutils import Matrix,Vector
from math import radians
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=['Left','Right']
torso='Shoulders and continuous sleeves'
tiers=[a+' storm collar' for a in ('Upper','Middle','Lower')]
fit.CLEAR.update({
    'V403':[('waterfall',a) for a in ('fore wing','hind wing','Bias train','hand')]
           + [('midnight bow','wing socket'),('Jewel pin','hand')],
    'V103':[('feelers','Smoke glasses'),('hand','Runway tail'),('hand','Chart pouch')]
           +[(a,b) for a in tiers for b in ('Rope bun','Combed hair','feelers','fore wing','hind wing')],
    'V203':[('cap streamer','wing socket'),('Black plait','wing socket'),('feelers','cap streamer'),
            ('Right cap streamer','Left cap streamer'),('hand','hip frogs'),('fore wing','Cropped vest'),('hind wing','Cropped vest')]
})
fit.CONTACT.update({
    'V403':[('Jewel pin','Violet hip wrap'),('Jewel pin','Bias train')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('brocade ankle','shoe'),
              ('waterfall','flounce'),('midnight bow','waterfall'),('midnight bow','flounce')]],
    'V103':[('Right patch pocket','Runway tail'),('Chart pouch','Joined seat and folded trousers'),
            ('Runway tail','Right lapel'),('Slider','Left lapel')]+[(a,'Collar stand') for a in tiers],
    'V203':[('Crossed frog closures',torso),('Black plait','Combed hair')]
           +[(s+' cap streamer','Wind cap') for s in sides]+[(s+' feelers','Wind cap') for s in sides]
           +[(s+' vest flower','Cropped vest') for s in sides]+[(s+' stirrup braid',s+' shoe') for s in sides]
})

def check(code):
    for s in sides:
        cloth={'V403':torso,'V103':s+' lapel','V203':'Cropped vest'}[code]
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
    if code=='V203':
        stop=fit.mesh_tree(wings+[ob[s+' wing socket'] for s in sides],Matrix.Identity(4))
        samples=[]
        for side in sides:
            pivot=Matrix.Translation(Vector((26 if side=='Left' else -26,23,863))*1.76/910)
            for axis in ['X','Z']:
                for angle in range(-25,26,5):
                    rot=Matrix.Rotation(radians(angle),4,axis)
                    streamer=fit.mesh_tree([ob[side+' cap streamer']],pivot@rot@pivot.inverted())
                    n=len(streamer.overlap(stop))
                    samples.append([side,axis,angle,n])
                    if n:failures.append(samples[-1])
        result['streamer_sweep']=samples
    if code=='V103':
        pivot=Matrix.Translation(Vector((0,0,782))*1.755/910)
        collars=[fit.mesh_tree([ob[k]],Matrix.Identity(4)) for k in tiers]
        samples=[]
        for yaw in (-45,-30,-15,0,15,30,45):
            for pitch in (0,5,10,15,20):
                rot=Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Rotation(radians(-pitch),4,'X')
                bun=fit.mesh_tree([ob['Rope bun']],pivot@rot@pivot.inverted())
                row=[yaw,pitch]+[len(bun.overlap(t)) for t in collars]
                if any(row[2:]):failures.append(row)
                samples.append(row)
        result['bun_sweep']=samples
    if failures:print('HITS',code,failures,flush=True)
    print('FLIGHT '+json.dumps(result),flush=True)
    return not failures and len(wings)==4

if __name__=='__main__':
    if not all([check(code) for code in sys.argv[sys.argv.index('--')+1:]]):
        raise ValueError('Check flight clearances')
