"""Exercise exported Cloud Orchard clips and measure plate-specific movements."""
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
from finish_glade_young import IDS,UNIT,WINGS,SHOES,LABELS,UPPER,LOWER,Orchard
from validate_rig import Glb

CLOTH=[
    [UPPER,LOWER,'Dropped hood','Hood braid','side fasteners','flaring coat panel',
     'snowflake mitten','fingers','keeper cord','Split under hem'],
    [UPPER,LOWER,'saddle skirt','meadow embroidery','waist straps','fingers','Hat band and trailing ribbons'],
    ['festival sleeve','hand','side clasps','side straps','Gathered skirt','Petticoat','back embroidery'],
    [UPPER,'storm cuff','fingers','Dropped hood','Storm flap','Split rain skirt','Side closures','rolled trouser']
]
TESTS={code:list(itertools.combinations(WINGS,2))+list(itertools.product(WINGS,CLOTH[k]))+
       [('Left '+SHOES[k],'Right '+SHOES[k])] for k,code in enumerate(IDS)}
TESTS['313']+=[('Split under hem','flaring coat panel'),(LOWER,'flaring coat panel'),(LOWER,'Split under hem'),('Left snowflake mitten','Right snowflake mitten'),('snowflake mitten','flaring coat panel'),
               ('fingers','snowflake mitten'),('keeper cord','fingers'),('fingers','side fasteners')]
TESTS['323']+=[(LOWER,'saddle skirt'),(LOWER,'meadow embroidery'),('fingers','saddle skirt'),('saddle skirt','boot and bindings')]
TESTS['333']+=[('ribbed stocking','Gathered skirt'),('ribbed stocking','Petticoat'),('hand','bound slot'),('hand','side clasps'),('hand','mustard jacket'),('ankle boot','Gathered skirt'),('hand','Gathered skirt')]
TESTS['343']+=[('rolled trouser','Split rain skirt'),('bound slot','Dropped hood'),('fingers','Side closures'),('Split rain skirt','deck boot')]


def measure(code,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    def near(part,points):return 1000*min(tree(part).find_nearest(p)[-1] for p in points)
    chest=movement('chest')
    for s,side,d in ((1,'Left ','.L'),(-1,'Right ','.R')):
        slot=side+'bound slot'
        sample('slot drift',1000*max(((chest@a)-b).length for a,b in zip(rest[slot],cloud[slot])))
        for j,label in enumerate(LABELS):
            root=position(('fore_root' if not j else 'hind_root')+d)
            sample('socket mm',near(slot,[root]))
            if code=='343':sample('hood mm',near('Dropped hood',cloud[side+label]))
        if not work:continue
        if code=='313':
            fingers=cloud[side+'fingers']
            opening=position('glove'+d)
            wrist=position('hand'+d)
            if frame in (0,59,64):
                sample('cuff mm '+str(frame),1000*(wrist-opening).length)
                sample('glove gap '+str(frame),near(side+'snowflake mitten',fingers))
            # The proposed sleeve cord is a separate polyline, traced from
            # wrist to wrist through the two bending elbow and shoulder axes.
            path=[position(part+d) for part in ('hand','forearm','upper_arm')]
            sample('sleeve route mm',1000*sum((a-b).length for a,b in zip(path,path[1:])))
        if code=='323':
            inv=movement('hips').inverted()
            sample('embroidery reach mm',1000*max(abs((inv@p).x) for p in cloud[side+'meadow embroidery']))
            sample('seat drop mm',1000*(452*unit-position('hips').z))
        if code=='333':
            key=side+'side clasps'
            hardware=[q for p,q in zip(rest[key],cloud[key]) if p.z<566*unit]
            sample('lowest clasp '+side,near(side+'hand',hardware))
            if frame==36:sample('at peak '+side,near(side+'hand',hardware))
        if code=='343':
            sample('floor mm',1000*min(p.z for p in cloud[side+SHOES[3]]))
    if work and code=='313':
        route=[position(part+'.L') for part in ('hand','forearm','upper_arm')]+[
               position(part+'.R') for part in ('upper_arm','forearm','hand')]
        sample('whole cord mm',1000*sum((a-b).length for a,b in zip(route,route[1:])))


def check(code,work,fit,errors):
    if max(fit['slot drift'])>.1:errors.append('slot drift')
    if work and code=='333' and any(min(fit['lowest clasp '+side])>3 for side in ['Left ','Right ']):
        errors.append('missed clasp')


def arrange(scene,shots,dest,code):
    from build import setup,render
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(snapshot,angle) in enumerate(shots):
        x=(i-(len(shots)-1)*.5)*1.24
        transform=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    setup(2240,536,8.94,.706,.046,16)
    scene.cycles.max_bounces=2
    scene.cycles.samples=3
    render(dest/(code+'.png'))


def inspect(plate):
    peak=(58,36,36,35)[IDS.index(plate)]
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
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+Orchard.verbs[k]]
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
