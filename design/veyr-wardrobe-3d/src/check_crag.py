"""Reopen the four master files. Check fastening contacts and static ranges of motion."""
import sys,json,bpy
from pathlib import Path
from math import radians
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=['Left','Right']
body='Joined shoulders sleeves wrists and palms'
fit.CLEAR.update({
    '513':[('horn','Folded hood'),('mitten','pocket'),('mitten','split forepart'),('Toggle peg 5','Folded hood')],
    '523':[('Left vent panel','Right vent panel'),('flared sleeve','fingers'),('flared sleeve','vent panel'),
           ('vent panel','fingers'),('Standing cross collar','Curled crown'),('Standing cross collar','First felt disc')],
    '533':[('Copper ticking','short bell sleeve'),('Copper ticking','Joined seat and gathered legs'),
           ('Open bread pouch','fingers'),('Open bread pouch','First winter return'),('plait','Cropped fir jacket'),('plait','ear'),('plait','Gold grain on fir')],
    '543':[('Lift cape',p) for p in (body,'fingers','Curled crown','Fringed tails')]+[('Fringed tails','fingers')]
})
fit.CONTACT.update({
    '513':[(a,b) for n in '12345' for a,b in [('Toggle loop '+n,'Right split forepart'),
           ('Toggle peg '+n,'Left split forepart'),('Toggle loop '+n,'Toggle peg '+n)]]
           + [('mitten','sleeve'),('Folded hood','Coat back'),('Saddle webbing','Joined seat and gathered legs'),
              ('pocket','split forepart')],
    '523':[(s+' embroidered pony',s+' vent panel') for s in sides]+[(s+' crossed laces',s+' boot and bindings') for s in sides]
           +[(s+' flared sleeve',body) for s in sides]+[(a+' felt disc',body) for a in ('First','Second','Third')]
           +[('Fourth felt disc','Left vent panel'),('Standing cross collar','Cross placket')],
    '533':[('Copper ticking','First winter return'),('Copper ticking','Waist binding'),
           ('Copper ticking','Open bread pouch'),('Double bow and tails','Waist binding'),('Gold grain on fir','Cropped fir jacket')],
    '543':[('Lift cape',p) for p in ('Low shell clasp','Standing collar','Leaf binding')]+[('Fringed tails','Twisted sash'),
           ('Knotted jacket',body)]+[(s+' boot and bindings',s+' boot welt') for s in sides]
})

def test(code):
    fit.CONTACT[code].extend((s+' horn','Curled crown') for s in sides)
    r=fit.inspect(code)
    ob={o.name:o for o in bpy.data.objects[code].children}
    def tree(names,mat=Matrix.Identity(4)):
        return fit.mesh_tree([ob[n] for n in names],mat)
    for check in ('clearance','attachment'):
        for row in r[check]:
            if bool(row['intersecting_triangle_pairs']) != (check=='attachment'):
                raise ValueError((code,check,row))
    fixed={'513':['Folded hood'],'523':['Standing cross collar'],'533':['Cropped fir jacket'],
           '543':['Lift cape','Standing collar','Low shell clasp']}[code]
    guard=tree(fixed)
    r['guard']=fixed
    samples=r['rigid_samples']=[]
    pivot=Matrix.Translation(Vector((0,0,min((ob['Cheeks and nose bridge'].matrix_world @ v.co).z for v in ob['Cheeks and nose bridge'].data.vertices)+.027)))
    r['neck_pivot_z_mm']=round(pivot.translation.z*1000,3)
    if not .88 < pivot.translation.z < 1.15:raise ValueError((code,'Neck pivot outside expected height range'))
    clasp=tree(['Low shell clasp']) if code=='543' else None
    for yaw in range(-60,61,15):
        for pitch in [0,10,20]:
            pose=pivot @ Matrix.Rotation(radians(yaw),4,'Z') @ Matrix.Rotation(radians(pitch),4,'X') @ pivot.inverted()
            n=len(tree(['Left horn','Right horn'],pose).overlap(guard))
            row=dict(yaw_deg=yaw,nod_deg=pitch,horn_hits=n)
            if clasp:
                row['face_clasp_hits']=len(tree(['Cheeks and nose bridge'],pose).overlap(clasp))
            if n or row.get('face_clasp_hits'):
                raise ValueError((code,row))
            samples.append(row)
    if code=='533':
        k=1.23/910
        pouch=tree(['Open bread pouch','Copper ticking'])
        gap=min(pouch.find_nearest(Vector((0,-130,z))*k)[3] for z in range(535,446,-1))-25*k
        r.update(loaf_gap_mm=round(gap*1000,3),gauge_diameter_mm=round(50*k*1000,3),insertion_samples=89)
        if gap<=0:raise ValueError(gap)
    return r

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        print('CRAG '+json.dumps(test(code)),flush=True)
