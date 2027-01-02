"""Re-import four evening outfits. Check every frame at 30 Hz and review the low angle."""
from math import *
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_wing_evening import IDS,UNIT,Evening,WING_LABELS as WINGS
from check_wing_evening import TESTS,UPPER,LOWER
from validate_rig import Glb

TESTS={code:list(pairs) for code,pairs in TESTS.items()}
TESTS['V119']+=[('hand','Orange ties')]
TESTS['V219']+=[('hand','Rib fasteners')]
TESTS['V319']+=[(LOWER,'Green pleats'),(LOWER,'pale cascade'),('Green pleats','pale cascade'),('Left shoe','Left pale cascade'),
                ('Right shoe','Right pale cascade')]
TESTS['V419']+=[(LOWER,'Coral wrap'),('Left shoe','Coral wrap'),('Right shoe','Coral wrap')]


def measure(code,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    def near(part,points):return 1000*min(tree(part).find_nearest(p)[-1] for p in points)
    chest=movement('chest')
    slot='Wing sockets'
    sample('slot drift',1000*max(((chest@a)-b).length for a,b in zip(rest[slot],cloud[slot])))
    if not work:return
    wings=[p for name in WINGS for p in cloud[name]]
    local=[chest.inverted()@p for p in wings]
    sample('wing span mm',1000*(max(v.x for v in local)-min(v.x for v in local)))
    if code=='V119':
        centres=[]
        for d in ('Left','Right'):
            bag=cloud[d+' pouch']
            centres.append(sum(p.z for p in bag)/len(bag))
        sample('level difference mm',1000*abs(centres[0]-centres[1]))
        sample('plait mm',near('Plait',wings))
        sample('hinge mm',near('Wing sockets',cloud['Plait']))
        sample('ankle span mm',1000*(position('foot.L')-position('foot.R')).length)
        sample('knee rise mm',1000*(position('shin.L')-position('thigh.L')).z)
    if code=='V219':
        sample('fan mm',near('Sun fan',wings))
        sample('brim mm',near('Brim',wings))
    if code=='V319':
        sample('floor mm',1000*min(v.z for side in ('Left','Right') for v in cloud[side+' shoe']))
        sample('pleat mm',near('Green pleats',wings))
        hip=movement('hips').inverted()
        for d in ('Left','Right'):
            label=d+' pale cascade'
            sample(d+' cascade mm',near(label,wings))
            sample(d+' lift mm',max(1000*((hip@v).z-q.z) for v,q in zip(cloud[label],rest[label])))
            sample(d+' reach mm',1000*max(abs((hip@v).x) for v in cloud[label]))
    if code=='V419':
        sample('spiral mm',near('Coral wrap',cloud['Leg spiral']))
        sample('stride mm',1000*(position('foot.L')-position('foot.R')).length)
        across=position('thigh.L')-position('thigh.R')
        sample('pivot degrees',degrees(atan2(across.y,across.x)))


def check(code,work,fit,errors):
    if max(fit['slot drift'])>.1:errors.append('slot drift')
    if not work:return
    if code=='V119':
        if max(fit['level difference mm'])>1:errors.append('pouch level')
        if max(fit['knee rise mm'])-min(fit['knee rise mm'])<90:errors.append('tuck')
    if code=='V219' and max(fit['wing span mm'])-min(fit['wing span mm'])<340:errors.append('spread')
    if code=='V319' and min(max(fit[d+' lift mm']) for d in ('Left','Right'))<80:errors.append('panel lift')
    if code=='V419':
        if max(fit['pivot degrees'])<48 or max(fit['stride mm'])<395:errors.append('stride')


def arrange(scene,shots,dest,code):
    from build import setup,render
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(snapshot,angle) in enumerate(shots):
        x=(i-(len(shots)-1)*.5)*2.1
        transform=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        if code=='V319' and i==6:
            pivot=Matrix.Translation((0,0,1.046))
            transform=transform@pivot@Matrix.Rotation(radians(-39),4,'X')@pivot.inverted()
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    setup(3200,525,17.05,1.072,.046,16)
    scene.cycles.max_bounces=2
    scene.cycles.samples=3
    render(dest/(code+'.png'))


def inspect(plate):
    peak=(43,33,36,44)[IDS.index(plate)]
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
    toes=[side+' '+name for side in ('Left','Right') for name in ['shoe']]
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+Evening.verbs[k]]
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
            if frame==pick_frame or work and frame==(18,12,10,26)[k]:
                snap=[(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy()) for o in mesh.values()]
                snapshots.append(snap)
        def mm(values):return [round(min(values),4),round(max(values),4)]
        print('FIT',plate,name,'floor m',mm(floor),{q:mm(v) for q,v in fit.items()},flush=True)
        print('POSE',plate,name,{q:[len(v),v[0][0],v[-1][0]] for q,v in contacts.items() if v},flush=True)
        records[name]=dict(last_frame=end,render_frame=pick_frame,lowest_sole_m=mm(claws),crossings=contacts)
        if work:
            records[name]['work_check']={key:mm(v) for key,v in fit.items()}
            records[name]['work_check']['early_pose']=(18,12,10,26)[k]
        if any(contacts.values()):errors.append(name+' surfaces')
        if min(floor)<-.0001:errors.append(name+' floor')
        check(plate,work,fit,errors)
    assert sum(r['last_frame']+1 for r in records.values())==227
    dest=ROOT/'production'/'poses'
    (dest/(plate+'.json')).write_text(json.dumps(records,indent=2)+'\n')
    if '--measure' not in sys.argv and not errors:
        angles={'V119':(8,89,180),'V219':(-22,81,173),'V319':(0,-6,177),'V419':(-59,29,116)}
        shots=list(zip(snapshots+snapshots[-1:]*2,(-17,-52,82,-13,4,*angles[plate])))
        arrange(scene,shots,dest,plate)
    return errors


if __name__=='__main__':
    bad={}
    for code in sys.argv[sys.argv.index('--')+1:]:
        if not code.startswith('-'):
            failures=inspect(code)
            if failures:bad[code]=failures
    if bad:raise ValueError(bad)
