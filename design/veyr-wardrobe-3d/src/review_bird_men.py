"""Evaluate the exported Birdfolk at all 227 keyed frames. No rail mesh enters a GLB.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_bird_men.py -- V114 V314 V414 --every-frame --fast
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
from finish_bird_men import UNIT,IDS,VERBS,TOES,ANCHORS
from check_bird_men import TESTS,TAIL,UPPER,LOWER,BILL,FLIGHT,CORNERS,LINING,CELL,MEDALS
from validate_rig import Glb
import form

TESTS['V114']+= [('Battery vent',part) for part in TAIL]
TESTS['V314']+= [('Back tuck',part) for part in TAIL]
TESTS['V414']+= [('back fringe',part) for part in TAIL]+[('Fringe',CORNERS),('back fringe',CORNERS)]

# A round rail parallel to X. Review dimensions in drawing units.
RAIL_Y=-258.83544
RAIL_Z=425.56383
RAIL_R=26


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
    if k==1:
        hems={}
        adjacent={}
        for side in ('Left','Right'):
            key=side+' '+LINING
            hems[key]=[i for i,p in enumerate(rest[key]) if p.z<203*unit]
            assert hems[key]
            adjacent[key]=[set(tuple(rest[key][i]) for i in tri) for tri in tris[key]]
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    records={}
    errors=[]
    clips=['idle-loop','walk-loop','run-loop','turn','action_'+plate+'_'+VERBS[k]]
    for name,pick_frame in zip(clips,(18,15,7,15,36 if k==2 else 32)):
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
                chest=movement('chest')
                drift=max((p-chest@q).length for p,q in zip(cloud[CELL],rest[CELL]))
                sample('battery_drift_mm',1000*drift)
                buckle=max((new-movement('hips')@p).length
                           for new,p in zip(cloud['Right gaiter'],rest['Right gaiter']) if p.z>490*unit)
                sample('buckle_drift_mm',1000*buckle)
                if work:
                    tails=[p.x for fan in TAIL for p in cloud[fan]]
                    sample('fan_span_mm',1000*(max(tails)-min(tails)))
                    wing=min(p.z for part in FLIGHT for side in ('Left','Right') for p in cloud[side+' '+part])
                    sample('wing_tip_mm',1000*wing)
                    clearance=min(tree(CORNERS).find_nearest(p)[-1] for f in FLIGHT+TAIL
                                  for part in ([f] if f in TAIL else ['Left '+f,'Right '+f]) for p in cloud[part])
                    sample('wing_tail_to_coat_mm',clearance*1000)
            if k==1:
                for key in hems:
                    faces=adjacent[key]
                    if any(i<j and faces[i].isdisjoint(faces[j]) for i,j in tree(key).overlap(tree(key))):
                        errors.append(key+' self-crossing '+name+' '+str(frame))
            if k==1 and work:
                belt=position('spine').z
                for key,idx in hems.items():
                    sample(key+'_mean_below_waist_mm',1000*(belt-sum(cloud[key][i].z for i in idx)/len(idx)))
                clearance=min(tree(LINING).find_nearest(p)[-1] for fan in FLIGHT
                              for side in ('Left','Right') for p in cloud[side+' '+fan])
                sample('lining_to_wings_mm',1000*clearance)
            if k==2 and work:
                # Every triangle intersecting the rail's height band lies on
                # or behind the tangent plane at the forwardmost award vertex.
                near=(RAIL_Y+RAIL_R)*unit
                low=(RAIL_Z-RAIL_R)*unit
                high=(RAIL_Z+RAIL_R)*unit
                for label,pts in cloud.items():
                    lowest=min(p.z for p in pts)
                    if lowest>high or max(p.z for p in pts)<low:continue
                    margin=min(p.y for p in pts)-near
                    if margin<0:
                        margin=min((min(pts[idx].y for idx in face)-near for face in tris[label]
                                    if min(pts[idx].z for idx in face)<=high and
                                    max(pts[idx].z for idx in face)>=low),default=100)
                    sample('tangent_margin_mm',1000*margin)
                for j,pin in enumerate(ANCHORS):
                    sample('medal_pin_drift_mm',1000*(movement('chest')@(pin*unit)-position('medal'+str(j))).length)
                if frame==pick_frame:
                    p=min(cloud[MEDALS[-1]],key=lambda v:v.y)
                    assert abs(p.x)<.635
                def signed(pts):
                    return 1000*(sqrt(min((p.y-RAIL_Y*unit)**2+(p.z-RAIL_Z*unit)**2 for p in pts))-RAIL_R*unit)
                sample('longest_to_rail_mm',signed(cloud[MEDALS[-1]]))
                sample('shorter_to_rail_mm',min(signed(cloud[m]) for m in MEDALS[:-1]))
                sample('body_to_rail_mm',min(signed(pts) for label,pts in cloud.items() if label not in MEDALS))
            if frame==pick_frame:
                snapshots.append([(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy())
                                  for o in mesh.values()])
        def mm(values):return [round(min(values),4),round(max(values),4)]
        print('FIT',plate,name,'floor m',mm(floor),{q:mm(v) for q,v in fit.items()},flush=True)
        print('POSE',plate,name,{q:[len(v),v[0][0],v[-1][0]] for q,v in contacts.items() if v},flush=True)
        records[name]=dict(last_frame=end,render_frame=pick_frame,lowest_sole_m=mm(claws),crossings=contacts)
        if any(contacts.values()):errors.append(name+' surfaces')
        if min(floor)<-.0001:errors.append(name+' floor')
        if k==0 and max(fit['buckle_drift_mm'])>.1:errors.append('belt buckle')
        if k==0 and max(fit['battery_drift_mm'])>.1:errors.append('battery mounting')
        if k==1 and work and max(min(values) for key,values in fit.items() if 'waist' in key)>350:
            errors.append('hem lift')
        if k==2 and work:
            gaps=fit['longest_to_rail_mm']
            contact=gaps.index(min(gaps))
            print('RAIL',plate,'nearest frame',contact,flush=True)
            if contact!=pick_frame or abs(gaps[contact])>.001:errors.append('rail contact')
            if min(fit['tangent_margin_mm'])<-.001:errors.append('rail penetration')
            if max(fit['medal_pin_drift_mm'])>.1:errors.append('medal mounting')
    assert sum(r['last_frame']+1 for r in records.values())==227
    dest=ROOT/'production'/'poses'
    (dest/(plate+'.json')).write_text(json.dumps(records,indent=2)+'\n')
    if '--measure' not in sys.argv and not errors:
        import review_export as review
        for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
        for i,(snapshot,angle) in enumerate(zip(snapshots+snapshots[-1:]*2,(-17,-52,82,-13,0,90,180))):
            center=V(((i-3)*1.61,0,0))
            turn=Matrix.Rotation(radians(angle),4,'Z')
            transform=Matrix.Translation(center)@turn
            for data,world in snapshot:
                copy=bpy.data.objects.new('Review',data)
                scene.collection.objects.link(copy)
                copy.matrix_world=transform@world
            if k==2 and i>=4:
                at=V((0,RAIL_Y*unit,RAIL_Z*unit))
                bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=RAIL_R*unit,depth=1.27,location=transform@at,
                                                   rotation=(0,pi/2,radians(angle)))
                bpy.context.object.data.materials.append(form._material('806348'))
        review.setup(2660,610,12.13 if k==1 else 11.31,1.07,.043,16)
        if '--fast' in sys.argv:
            scene.render.resolution_percentage=80
            scene.cycles.samples=6
            scene.cycles.max_bounces=2
        review.render(dest/(plate+'.png'))
    return errors


if __name__=='__main__':
    bad={}
    for code in sys.argv[sys.argv.index('--')+1:]:
        if not code.startswith('-'):
            failures=inspect(code)
            if failures:bad[code]=failures
    if bad:raise ValueError(bad)
