"""Evaluate the exported Birdfolk at all 227 keyed frames. No stair mesh enters a GLB.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_bird_women.py -- V106 V206 V306 V406 --every-frame --fast
"""
from math import *
from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bird_women import UNIT,IDS,VERBS,TREAD,RISE,TOES,LENS,BORE,EYE,PIN
from check_bird_women import TESTS,TAIL,UPPER,LOWER,BILL,SKIRT,CAPE
from validate_rig import Glb

TESTS['V206']=TESTS['V206']+[('riding skirt',LOWER)]
import form


def inspect(plate):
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
    if k==0:
        def circle(key,center,normal,radii):
            # One vertex per position. Ignore repeated glTF seam and colour splits.
            unique={}
            for i,p in enumerate(rest[key]):
                v=p/unit-center
                if abs(v.dot(normal))>.4 or not radii[0]<=v.length<=radii[1]:continue
                unique[tuple(round(x,3) for x in v)]=i
            return list(unique.values())
        bill=[circle(BILL,V((0,-38,819)),V((0,1,0)),(15,20)),
              circle(BILL,V((0,-72,807)),V((0,1,0)),(12,15))]
        camera_rings=[circle('Thermal camera',LENS+t*BORE,BORE,(r-.5,r+.5)) for t,r in ((1,16),(33,12))]
        assert all(len(indices)==14 for indices in bill),list(map(len,bill))
        assert all(len(indices)==16 for indices in camera_rings),list(map(len,camera_rings))
    if k==2:
        ids=[i for i,p in enumerate(rest[SKIRT]) if p.z<236*unit]
        assert len(ids)>=48
        p0=rest[SKIRT][ids[0]]
        span=[(rest[SKIRT][i]-p0).length for i in ids]
    if k==3:
        folds=[i for i,p in enumerate(rest[CAPE]) if (p-unit*PIN).length<8*unit]
        assert folds
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+VERBS[k]]
    for name,pick_frame in zip(clips,(18,15,7,15,(16,64,40,32)[k])):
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
            if k==0:
                def axis_between(key,ring_pair):
                    a,b=[sum((cloud[key][i] for i in ring),V())/len(ring) for ring in ring_pair]
                    return (b-a).normalized()
                axis=axis_between('Thermal camera',camera_rings)
                ridge=axis_between(BILL,bill)
                sample('bore_deg',degrees(atan2(axis.cross(ridge).length,axis.dot(ridge))))
                sample('scan_yaw_deg',degrees(atan2(axis.x,-axis.y)))
                sample('mount_mm',(position('camera')-movement('head')@(LENS*unit)).length*1000)
            if k==1:
                cap=min(p.z for i,p in enumerate(cloud['Crescent']) if rest['Crescent'][i].z>872*unit)
                sample('finial_margin_mm',1000*(cap-max(p.z for i,p in enumerate(cloud['Turquoise crown']) if rest['Turquoise crown'][i].z<=865*unit)))
                if work and frame in (0,end):
                    direction=V((0,-1,0))
                    pts=cloud['Signal yellow']
                    clear=sum(tree(UPPER).ray_cast(p,direction)[0] is None for p in pts)
                    sample('unobstructed_front' if frame==0 else 'unobstructed_rear',clear)
                    sample('tested_bib_vertices',len(pts))
            if k==2:
                p0=cloud[SKIRT][ids[0]]
                shape=max(abs((cloud[SKIRT][idx]-p0).length-ref) for idx,ref in zip(ids,span))
                sample('rim_drift_mm',1000*shape)
                if work:
                    def level(p):
                        return int(-p.y>87*unit)+int(-p.y>(87+TREAD)*unit)
                    gap=min(p.z-level(p)*RISE*unit for pts in cloud.values() for p in pts)
                    sample('step_gap_mm',gap*1000)
                    for side in ('Left','Right'):
                        sample(side+'_rear_mm',min(p.z for p in cloud[side+' hallux'])*1000)
                    if frame==end:sample('landing_mm',claws[-1]*1000)
            if k==3:
                gap=max((cloud[CAPE][i]-movement('pin')@rest[CAPE][i]).length for i in folds)
                sample('pin_drift_mm',1000*gap)
                sample('outer_left_mm',1000*max(p.x for i in range(5) for p in cloud['Left fan '+str(i)]))
                sample('cloth_tail_mm',1000*min(tree(key).find_nearest(p)[-1] for key in TAIL
                                              for p in cloud[CAPE][::3]))
            if frame==pick_frame:
                snapshots.append([(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy())
                                  for o in mesh.values()])
        def mm(values):return [round(min(values),4),round(max(values),4)]
        print('FIT',plate,name,'floor m',mm(floor),{q:mm(v) for q,v in fit.items()},flush=True)
        print('POSE',plate,name,{q:[len(v),v[0][0],v[-1][0]] for q,v in contacts.items() if v},flush=True)
        records[name]=dict(last_frame=end,render_frame=pick_frame,lowest_sole_m=mm(claws),crossings=contacts)
        if any(contacts.values()):errors.append(name+' surfaces')
        if min(floor)<-.0001:errors.append(name+' floor')
        if k==0 and max(fit['bore_deg'])>.1:errors.append('optical axis')
        if k==1 and work and max(fit['unobstructed_rear']):errors.append('yellow bib')
        if k==2 and max(fit['rim_drift_mm'])>.1:errors.append('rim')
        if k==2 and work and min(fit['step_gap_mm'])<-.1:errors.append('stair')
        if k==3 and max(fit['pin_drift_mm'])>.1:errors.append('pin')
    assert sum(r['last_frame']+1 for r in records.values())==227
    dest=ROOT/'production'/'poses'
    (dest/(plate+'.json')).write_text(json.dumps(records,indent=2)+'\n')
    if '--measure' not in sys.argv and not errors:
        import review_export as review
        for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
        for i,(snapshot,angle) in enumerate(zip(snapshots+snapshots[-1:]*2,(-17,-52,82,-13,0,90,180))):
            if k==1 and i>=4:angle+=180
            center=V(((i-3)*1.61,0,0))
            turn=Matrix.Rotation(radians(angle),4,'Z')
            shift=V((0,TREAD*unit,0)) if k==2 and i>=4 else V()
            transform=Matrix.Translation(center)@turn@Matrix.Translation(shift)
            for data,world in snapshot:
                copy=bpy.data.objects.new('Review',data)
                scene.collection.objects.link(copy)
                copy.matrix_world=transform@world
            if k==2 and i>=4:
                for n in range(2):
                    high=(n+1)*RISE*unit
                    run=TREAD*unit
                    at=V((0,-87*unit-run*(n+.5),high*.5))
                    bpy.ops.mesh.primitive_cube_add(size=1,location=transform@at)
                    box=bpy.context.object
                    box.scale=(.53,run,high)
                    box.rotation_euler.z=radians(angle)
                    box.data.materials.append(form._material('665d54'))
        size=12.02 if k==2 else 11.31
        review.setup(2660,610,size,1.127 if k==2 else 1.07,.043,16)
        if '--fast' in sys.argv:
            scene.render.resolution_percentage=80
            scene.cycles.samples=6
            scene.cycles.max_bounces=2
        review.render(dest/(plate+'.png'))
    return errors


def herd():
    """Render a 40 m perspective crop at five points in the rider's half-turn."""
    import review_export as review
    import build
    src=ROOT/'src'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(src.parent/'rigged/V206.glb'))
    rig,=[o for o in sc.objects if o.type=='ARMATURE']
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=act=bpy.data.actions['action_V206_rider_turn']
    rig.animation_data.action_slot=act.slots[0]
    meshes=[o for o in sc.objects if o.type=='MESH' and o.find_armature()==rig]
    snaps=[]
    for i in [0,24,32,40,64]:
        sc.frame_set(i)
        graph=bpy.context.evaluated_depsgraph_get()
        snaps.append([(bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph),o.matrix_world.copy()) for o in meshes])
    for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
    for i,snap in enumerate(snaps):
        for mesh,mat in snap:
            ob=bpy.data.objects.new('Review',mesh)
            sc.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(((i-2)*1.6,0,0))@mat
    review.setup(3840,2160,9.,1.1,.03,16)
    sc.cycles.samples=6
    sc.cycles.max_bounces=2
    camera=sc.camera
    camera.location=(0,-40,1.5)
    camera.data.type='PERSP'
    camera.data.sensor_fit='VERTICAL'
    camera.data.angle_y=radians(60)
    build.look(camera,(0,0,1.12))
    sc.render.use_border=True
    sc.render.use_crop_to_border=True
    sc.render.border_min_x=.44
    sc.render.border_max_x=.56
    sc.render.border_min_y=.467
    sc.render.border_max_y=.533
    print('FOV',degrees(camera.data.angle_y),'distance',-camera.location.y)
    review.render(ROOT/'production'/'poses'/'V206-herd.png')


if __name__=='__main__':
    bad={}
    for code in sys.argv[sys.argv.index('--')+1:]:
        if not code.startswith('-'):
            failures=inspect(code)
            if failures:bad[code]=failures
    if bad:raise ValueError(bad)
    if '--herd' in sys.argv:herd()
