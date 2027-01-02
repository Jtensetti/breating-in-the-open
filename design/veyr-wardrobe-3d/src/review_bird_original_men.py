"""Evaluate the four original Birdfolk men after importing their exported clips."""
from math import *
from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bird_original_men import Bird
from bird_original_men import (IDS,UNIT,TOES,FANS,TAIL,LOWER,NECK,UPPER,BILL,VINE,LINING,
                               UP,DOWN,RING,LACE,APRON,LAPEL,JAW,ENDS,WRAP,COLLAR)
from review_bird_alarm import arrange
from validate_rig import Glb

TESTS={code:[('Left '+toe,'Right '+toe) for toe in TOES]+[(wing,tail) for wing in FANS for tail in TAIL]+
       [(part,item) for part in FANS+TAIL for item in (LOWER,WRAP)]+[(WRAP,LOWER),
       ('Left '+WRAP,'Right '+WRAP)] for code in IDS}
for code in IDS[:-1]:TESTS[code].append((BILL,COLLAR))
for code in ('612','632'):TESTS[code].extend([(NECK,COLLAR),('Nape feathers',COLLAR)])
for code in IDS[1:]:TESTS[code].extend((part,ENDS) for part in FANS+TAIL+[LOWER])
TESTS['612']+=[(part,item) for part in FANS for item in (UP,DOWN,LINING)]
TESTS['612']+=[(UP,DOWN),(LINING,UP),(LINING,DOWN),('ankle down','hallux'),(UP,WRAP),(DOWN,WRAP)]
TESTS['622']+=[(part,RING) for part in FANS+TAIL+[ENDS,LOWER]]+[('leg wraps','hallux'),(RING,WRAP),(ENDS,WRAP)]
TESTS['632']+=[(part,item) for part in FANS+TAIL for item in (LACE,APRON,'apron tie')]
TESTS['632']+=[(APRON,LOWER),(APRON,ENDS),(LACE,WRAP),('leg wraps','hallux')]
TESTS['642']+=[(part,VINE) for part in FANS+TAIL+[LOWER,ENDS,NECK,BILL,JAW,WRAP,'coverts']]
TESTS['642']+=[(part,LAPEL) for part in (NECK,BILL,JAW,'Swept crest')]+[(ENDS,WRAP)]


def measure(code,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    if not work:return
    tips=[p for side in ('Left','Right') for part in FANS for p in cloud[side+' '+part]]
    sample('span_mm',1000*(max(p.x for p in tips)-min(p.x for p in tips)))
    def near(part,points):return 1000*min(tree(part).find_nearest(p)[-1] for p in points)
    if code=='612':
        for s,side in ((1,'Left '),(-1,'Right ')):
            to_hip=movement('hips').inverted()
            for item in (DOWN,UP):
                key=side+item
                sample(item+'_gap_mm',near(key,tips))
                sample(item+'_release_mm',1000*max(s*((to_hip@q).x-p.x) for p,q in zip(rest[key],cloud[key])))
    if code=='622':
        for key in (RING,ENDS):
            sample(key+'_gap_mm',near(key,tips))
    if code=='632':
        for key in (APRON,LACE,'apron tie'):
            sample(key+'_gap_mm',near(key,tips))
        sample('lean_deg',degrees((position('neck')-position('spine')).angle(V((0,0,1)))))
        # An external drum with a circular rim 900 mm high. No mould in the GLB.
        axis=V((0,-.686,0))
        ring=[axis+V((.15*sin(tau*i/32),.15*cos(tau*i/32),z))
              for z in (.01,.9) for i in range(32)]
        faces=[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)]
        faces.extend([tuple(range(32,64)),tuple(reversed(range(32)))])
        drum=BVHTree.FromPolygons(ring,faces)
        sample('mould_crossings',sum(len(drum.overlap(tree(key))) for key in cloud))
        sample('apron_reach_mm',-1000*min(p.y for p in cloud[APRON]))
        sample('sash_reach_mm',-1000*min(p.y for p in cloud[ENDS]))
        tip=min(cloud[BILL],key=lambda p:p.y)
        sample('forward_bill_mm',-1000*tip.y)
        if frame==36:
            sample('bill_to_axis_mm',1000*sqrt(tip.x**2+(tip.y-axis.y)**2))
            sample('bill_over_rim_mm',1000*(tip.z-.9))
    if code=='642':
        sample('panel_gap_mm',near(VINE,tips))
        sample('lapel_gap_mm',near(LAPEL,cloud[NECK]))
        to_neck=movement('neck').inverted()
        band=[to_neck@q for p,q in zip(rest[NECK],cloud[NECK]) if 752*unit<p.z<757*unit]
        depth=1000*(max(p.x for p in band)-min(p.x for p in band))
        sample('throat_mm',depth)
        if frame in (0,25,53):sample('width_'+str(frame),depth)
        to_head=movement('head').inverted()
        sample('mandible_drop_mm',1000*max(p.z-(to_head@q).z for p,q in zip(rest[JAW],cloud[JAW])))


def check(code,work,fit,errors):
    if not work:return
    if code=='612':
        for key in (DOWN,UP):
            if max(fit[key+'_release_mm'])<20:errors.append(key+' stuck')
    if code=='632':
        if max(fit['lean_deg'])<34:errors.append('bend too shallow')
        if max(fit['mould_crossings']):errors.append('mould contact')
        if fit['bill_to_axis_mm'][0]>150:errors.append('bill outside opening')
    if code=='642' and fit['width_53'][0]-fit['width_25'][0]<5:errors.append('breath too shallow')


def inspect(plate):
    peak=(34,33,36,53)[IDS.index(plate)]
    k=IDS.index(plate)
    unit=UNIT[k]
    path=ROOT/'rigged'/(plate+'.glb')
    g=Glb(str(path))
    assert len(g.get('materials'))<=2
    count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'COLOR_0' in a
            indices=[i for i, in g.accessor(p['indices'])]
            uv=g.accessor(a['TEXCOORD_0'])
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            for i in range(0,len(indices),3):
                (a,b),(c,d),(e,f)=[uv[j] for j in indices[i:i+3]]
                assert (c-a)*(f-b)!=(d-b)*(e-a),m['name']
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
    toes=[side+' '+name for side in ('Left','Right') for name in TOES]
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+Bird.verbs[k]]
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
