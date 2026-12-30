"""Reimport a delivered Birdfolk GLB and inspect every clip at 30 Hz."""
from math import *
from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bird_alarm import Bird,UNIT,IDS,TOES
from check_bird_alarm import TESTS,TAIL,FANS,BEACON,CASE
from validate_rig import Glb


def alarm_frame(plate,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    left,right=[side+' '+CASE for side in ('Left','Right')]
    sample('case_height_mm',abs(position('case.L').z-position('case.R').z)*1000)
    drift=max((p-movement('hips')@q).length for part in (left,right)
              for p,q in zip(cloud[part],rest[part]))
    sample('case_drift_mm',1000*drift)
    if not work:return
    clearance=min(tree(CASE).find_nearest(p)[-1] for part in TAIL for p in cloud[part])
    sample('tail_case_mm',1000*clearance)
    span=[p.x for side in ('Left','Right') for part in FANS for p in cloud[side+' '+part]]
    sample('wings_mm',1000*(max(span)-min(span)))
    sample('forward_claw_mm',-1000*min(p.y for side in ('Left','Right') for p in cloud[side+' toe']))
    # Directional visibility. The non-luminous mounting plates are occluders.
    points=[]
    faces=[]
    for part,vertices in cloud.items():
        if part.endswith(BEACON):continue
        n=len(points)
        points.extend(vertices)
        faces.extend(tuple(n+i for i in tri) for tri in tris[part])
    solid=BVHTree.FromPolygons(points,faces,all_triangles=True)
    for elevation in (28,60):
        a=radians(elevation)
        ray=V((0,cos(a),sin(a)))
        for key in (BEACON,'Left '+BEACON,'Right '+BEACON):
            count=sum(solid.ray_cast(p,ray)[0] is None for p in cloud[key])
            sample(key+' '+str(elevation)+' visible',count)


def alarm_check(plate,work,fit,errors):
    if max(fit['case_height_mm']+fit['case_drift_mm'])>.1:errors.append('case mounting')
    if work and any(min(v)==0 for key,v in fit.items() if key.endswith('visible')):
        errors.append('obscured light')


def arrange(scene,shots,dest,plate,beacon=False):
    import review_export as review
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(snapshot,angle) in enumerate(shots):
        x=(i-(len(shots)-1)*.5)*(2.39 if beacon else 1.74)
        transform=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    fast='--fast' in sys.argv
    review.setup(2160 if fast else 2690,533 if fast else 664,12.95,1.08,.043,16)
    if fast:
        scene.cycles.max_bounces=2
        scene.cycles.samples=6
    if beacon:
        from build import look
        scene.camera.location=(0,-8,8.1)
        look(scene.camera,(0,0,1.11))
        for light in bpy.data.lights:light.energy*=.055
        scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.021
    review.render(dest/(plate+('-alarm' if beacon else '')+'.png'))


def inspect(plate,model=Bird,tests=TESTS,inspect_frame=alarm_frame,check=alarm_check,peak=30):
    k=IDS.index(plate)
    unit=UNIT[k]
    path=ROOT/'rigged'/(plate+'.glb')
    g=Glb(str(path))
    assert len(g.get('materials'))<=(3 if k==0 else 2)
    if k==0:
        lamp,=[m for m in g.get('materials') if m.get('emissiveFactor',[0,0,0])[2]>.5]
        assert lamp['name']==BEACON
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
    overhead=[]
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+model.verbs[k]]
    for name,pick_frame in zip(clips,(18,15,7,15,peak)):
        action=actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        end=round(action.frame_range[1])
        work=name.startswith('action_')
        contacts={a+' / '+b:[] for a,b in tests[plate]}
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
            for a,b in tests[plate]:
                hits=tree(a).overlap(tree(b))
                if hits:contacts[a+' / '+b].append([frame,len(hits)])
            claws.append(min(p.z for part in toes for p in cloud[part]))
            floor.append(min(p.z for pts in cloud.values() for p in pts))
            def position(bone):
                return rig.matrix_world@rig.pose.bones[bone].head
            def movement(bone):
                part=rig.pose.bones[bone]
                return rig.matrix_world@part.matrix@part.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            inspect_frame(plate,unit,frame,work,cloud,rest,tris,tree,position,movement,sample)
            if frame==pick_frame or (work and k==0 and frame in (0,15,30,45,64)):
                snap=[(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy()) for o in mesh.values()]
                if frame==pick_frame:snapshots.append(snap)
                if work and k==0:overhead.append((snap,180))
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
        if k==0:arrange(scene,overhead,dest,plate,True)
    return errors


if __name__=='__main__':
    bad=inspect('S106')
    if bad:raise ValueError(bad)
