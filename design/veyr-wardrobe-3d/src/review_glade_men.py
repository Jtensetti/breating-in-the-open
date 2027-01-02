"""Exercise exported Cloud Orchard adult clips and measure plate-specific movements."""
from math import *
from pathlib import Path
import itertools
import json
import sys
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_glade_men import IDS,UNIT,WINGS,SHOES,LABELS,APERTURES,LEGS,OrchardMen
from validate_rig import Glb

CLOTH=[
    ['padded sleeve','hand','side closures','Central ladder buckle','Centre back webbing','Dark saddle seat',
     'ochre flight trousers','Fringed scarf end','Rolled storm scarf'],
    ['arm','hand','split vest','side fastenings','saddle lilies','front lilies','Wind-curled brim','ochre flight trousers'],
    ['loose sleeve','turned cuff','hand','Pointed hide apron','Left hip knot','Press cloth ties','gathered breeches',
     'leather side toggles'],
    ['brocade sleeve','hand','Left leaf cape','Right bound shoulder','Right sash knot and fringed ends','side cinches',
     'striped voluminous trousers','Vented midnight coat']
]
TESTS={code:list(itertools.combinations(WINGS,2))+list(itertools.product(WINGS,CLOTH[k]))+
       [('Left '+SHOES[k],'Right '+SHOES[k])] for k,code in enumerate(IDS)}
TESTS['312']+=[('hand','Pouch lid and fastening'),('hand','Front pouch'),('hand','Fringed scarf end'),
               ('Left ochre flight trousers','Right ochre flight trousers')]
TESTS['322']+=[('arm','side fastenings'),('hand','side fastenings'),('hand','split vest'),
               ('Left ochre flight trousers','Right ochre flight trousers')]
TESTS['332']+=[('Press cloth ties','Pointed hide apron'),('Left hip knot','Pointed hide apron'),('gathered breeches','Pointed hide apron'),('hand','Pointed hide apron'),('hand','Press cloth ties'),('hand','Left hip knot'),
               ('leg and foot','Pointed hide apron'),('Left gathered breeches','Right gathered breeches')]
TESTS['342']+=[('hand','Right sash knot and fringed ends'),('Left leaf cape','reinforced wing apertures'),
               ('Left striped voluminous trousers','Right striped voluminous trousers')]


def measure(code,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    def near(part,points):return 1000*min(tree(part).find_nearest(p)[-1] for p in points)
    chest=movement('chest')
    k=IDS.index(code)
    for s,side,d in ((1,'Left ','.L'),(-1,'Right ','.R')):
        slot=side+APERTURES[k]
        sample('slot drift',1000*max(((chest@a)-b).length for a,b in zip(rest[slot],cloud[slot])))
        for j,label in enumerate(LABELS):
            root=position(('fore_root' if not j else 'hind_root')+d)
            sample('socket mm',near(slot,[root]))
            if code=='342':sample('cape mm',near('Left leaf cape',cloud[side+label]))
        if not work:continue
        if code=='322':
            flowers=[p for label in ('saddle lilies','front lilies') for p in cloud[side+label]]
            low=min(position(part+'_root'+d).z for part in ('fore','hind'))
            sample('below hinge mm',1000*(low-max(p.z for p in flowers)))
            sample('arm lift mm',1000*position('hand'+d).z)
            sample('fastener mm',min(near(side+'side fastenings',cloud[side+part]) for part in LABELS))
        if code=='342':
            sample('floor mm',1000*min(p.z for p in cloud[side+SHOES[k]]))
    if not work:return
    if code in ('312','342'):
        sample('fore span mm',1000*(position('fore_tip.L')-position('fore_tip.R')).length)
        sample('hind span mm',1000*(position('hind_tip.L')-position('hind_tip.R')).length)
    if code=='312':
        key='Central ladder buckle'
        sample('buckle drift',1000*max(((chest@a)-b).length for a,b in zip(rest[key],cloud[key])))
        hand=cloud['Right hand']
        sample('lid mm',near('Pouch lid and fastening',hand))
        if frame==36:
            local_lid=[chest.inverted()@v/unit for v in cloud['Pouch lid and fastening']]
            sample('lid reach y',min(p.y for p in local_lid))
        sample('bag mm',near('Front pouch',hand))
        if frame==36:
            local=[chest.inverted()@v/unit for v in hand]
            point=max(local,key=lambda a:a.x)
            for axis,v in zip('xyz',point):sample('fingertip '+axis,v)
    if code=='332':
        key='Left hip knot'
        hip=movement('hips')
        sample('knot drift',1000*max(((hip@a)-b).length for a,b in zip(rest[key],cloud[key]) if a.z>549*unit))
        sample('ankle mm',position('foot.R').z*1000)
        sample('knee mm',position('shin.R').z*1000)
        key='Pointed hide apron'
        sample('tip lift mm',1000*max((hip.inverted()@b).z-a.z for a,b in zip(rest[key],cloud[key]) if a.z<345*unit and a.y<0))
    if code=='342':
        key='Left leaf cape'
        sample('cape lift mm',1000*max((chest.inverted()@b).z-a.z for a,b in zip(rest[key],cloud[key]) if a.x>90*unit))


def check(code,work,fit,errors):
    if max(fit['slot drift'])>.1:errors.append('slot drift')
    if not work:return
    if code=='312' and max(fit['buckle drift'])>.1:errors.append('buckle drift')
    if code=='322' and min(fit['below hinge mm'])<0:errors.append('stitch height')
    if code=='332' and max(fit['knot drift'])>.1:errors.append('knot drift')
    if code=='342' and max(fit['cape lift mm'])<10:errors.append('cape movement')


def arrange(scene,shots,dest,code):
    from build import setup,render
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(snapshot,angle) in enumerate(shots):
        x=(i-(len(shots)-1)*.5)*1.75
        transform=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    setup(2450,546,12.58,1.027,.046,16)
    scene.cycles.max_bounces=2
    scene.cycles.samples=3
    render(dest/(code+'.png'))


def inspect(plate):
    peak=(36,36,32,20)[IDS.index(plate)]
    k=IDS.index(plate)
    unit=UNIT[k]
    path=ROOT/'rigged'/(plate+'.glb')
    g=Glb(str(path))
    assert len(g.get('materials'))<=3
    assert sum(1 for m in g.get('materials') if m.get('alphaMode')=='BLEND' and m.get('doubleSided'))==1
    assert len(g.get('images'))==1
    count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            if m['name'].split('.')[0] not in WINGS:assert 'COLOR_0' in a
            indices=[i for i, in g.accessor(p['indices'])]
            uv=g.accessor(a['TEXCOORD_0'])
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            for i in range(0,len(indices),3):
                (a,b),(c,d),(e,f)=[uv[j] for j in indices[i:i+3]]
                assert (c-a)*(f-b)!=(d-b)*(e-a),(m['name'],i)
            count+=len(indices)//3
    assert count<=18000
    print('EXPORT',plate,count,len(g.get('skins')[0]['joints']),flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[ob for ob in scene.objects if ob.type=='ARMATURE']
    parts={o.name:o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig}
    rest={key:[o.matrix_world@v.co for v in o.data.vertices] for key,o in parts.items()}
    tris={key:[tuple(t.vertices) for t in o.data.loop_triangles] for key,o in parts.items()}
    toes=[side+' '+name for side in ('Left','Right') for name in [SHOES[k]]]
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+OrchardMen.verbs[k]]
    for name,pick_frame in zip(clips,(18,15,7,15,peak)):
        action=actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        end=round(action.frame_range[1])
        work=name.startswith('action_')
        contacts={a+' / '+b:[] for a,b in TESTS[plate]}
        floor=[]
        claws=[]
        fit={}
        def sample(label,value):
            fit.setdefault(label,[]).append(value)
        for frame in range(end+1):
            scene.frame_set(frame)
            deps=bpy.context.evaluated_depsgraph_get()
            mesh={key:obj.evaluated_get(deps) for key,obj in parts.items()}
            cloud={key:[ob.matrix_world@v.co for v in ob.data.vertices] for key,ob in mesh.items()}
            cache={}
            def tree(key):
                if key not in cache:
                    targets=[key] if key in cloud else ['Left '+key,'Right '+key]
                    verts=[]
                    faces=[]
                    for part in targets:
                        n=len(verts)
                        verts.extend(cloud[part])
                        faces.extend(tuple(n+i for i in tri) for tri in tris[part])
                    cache[key]=BVHTree.FromPolygons(verts,faces,all_triangles=True)
                return cache[key]
            for a,b in TESTS[plate]:
                hits=tree(a).overlap(tree(b))
                if hits:contacts[a+' / '+b].append([frame,len(hits)])
            claws.append(min(p.z for part in toes for p in cloud[part]))
            floor.append(min(p.z for pts in cloud.values() for p in pts))
            if floor[-1]<-.0001:
                print('LOW',frame,[(key,round(min(p.z for p in pts)*1000,3)) for key,pts in cloud.items() if min(p.z for p in pts)<-.0001])
            def position(bone):
                return rig.matrix_world@rig.pose.bones[bone].head
            def movement(bone):
                part=rig.pose.bones[bone]
                return rig.matrix_world@part.matrix@part.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            measure(plate,unit,frame,work,cloud,rest,tris,tree,position,movement,sample)
            if frame==pick_frame:
                snap=[(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy()) for o in mesh.values()]
                snapshots.append(snap)
        def mm(values):return [round(min(values),4),round(max(values),4)]
        print('FIT',plate,name,'floor m',mm(floor),{q:mm(v) for q,v in fit.items()},flush=True)
        print('POSE',plate,name,{q:[len(v),v[0][0],v[-1][0]] for q,v in contacts.items() if v},flush=True)
        records[name]=dict(last_frame=end,render_frame=pick_frame,lowest_sole_m=mm(claws),crossings=contacts)
        if any(contacts.values()):errors.append(name+' surfaces')
        if min(floor)<-.0001:errors.append(name+' floor')
        check(plate,work,fit,errors)
    assert sum(r['last_frame']+1 for r in records.values())==227
    dest=ROOT/'production'/'poses'
    (dest/(plate+'.json')).write_text(json.dumps(records,indent=2)+'\n')
    if '--measure' not in sys.argv and not errors:
        shots=list(zip(snapshots+snapshots[-1:]*2,(-17,-52,82,-13,0,90,180)))
        arrange(scene,shots,dest,plate)
    return errors


if __name__=='__main__':
    bad={}
    for code in sys.argv[sys.argv.index('--')+1:]:
        if not code.startswith('-'):
            failures=inspect(code)
            if failures:bad[code]=failures
    if bad:raise ValueError(bad)
