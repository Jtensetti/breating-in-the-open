"""Check the four fledglings after importing their exported clips, including plate contacts."""
from math import *
from pathlib import Path
import sys
import json
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_rook import IDS,UNIT,FANS,TAIL,KNOTS,SKIRTS,LEGS,Bird
from validate_rig import Glb

GROUND=[['middle toe','inner toe','outer toe','hallux'],['scaled foot'],
        ['toes']+['hooked claw '+str(j) for j in range(1,5)],['web','hallux']]
HEMS=[['Quilted mantle'],['notched vest','linen fall','golden sprig'],SKIRTS,['Back vented hem']]
TESTS={code:[(wing,tail) for wing in FANS for tail in TAIL]+[(part,hem) for part in TAIL+FANS
        for hem in HEMS[k]]+[(p,LEGS[k]) for p in FANS]+[('Left '+name,'Right '+name)
        for name in GROUND[k]] for k,code in enumerate(IDS)}
TESTS['613']+=[(p,garment) for p in FANS+['wing'] for garment in ('Blue braces','knee patch')]+[
    ('knee patch','ribbed cuff'),('knee patch','Quilted mantle'),('Lower bill','Stand collar')]
TESTS['623']+=[(p,q) for p in TAIL for q in (LEGS[1],'wing')]+[
    ('Bound collar','Lower bill'),('wing',LEGS[1])]+[(p,k) for p in FANS for k in KNOTS]
TESTS['633']+=[(p,q) for p in FANS+['wing'] for q in ['Two fringed falls']]+[
    (SKIRTS[0],SKIRTS[1])]+[(skirt,p) for skirt in SKIRTS for p in GROUND[2]+['wing']]
TESTS['643']+=[(p,q) for p in FANS+['wing'] for q in ['Quay flap','Reef knot','Front vented hem']]+[
    ('Lower bill','Neck wrap'),('web','rolled knicker'),('web','Front vented hem'),('web','Back vented hem')]


def measure(code,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    if not work:return
    def near(part,points):return 1000*min(tree(part).find_nearest(p)[-1] for p in points)
    if code=='613':
        edge=-206.7*unit
        step=187*unit
        for key,data in cloud.items():
            depth=1000*max(min(edge-p.y,step-p.z) for p in data)
            if depth>.1:print('RISER',frame,key,round(depth,2))
            sample('overall depth',depth)
        for key in ['Left knee patch','Left middle toe','Right middle toe',LEGS[0]]:
            data=cloud[key]
            sample(key+' depth',1000*max(min(edge-p.y,step-p.z) for p in data))
            if frame in (19,38,64):
                sample(key+' at '+str(frame),1000*max(min(edge-p.y,step-p.z) for p in data))
        sample('final_height_mm',position('hips').z*1000)
    if code=='623':
        for j,key in enumerate(KNOTS):
            anchor=movement('chest' if j==0 else 'spine').inverted()
            sample(key+' depth',1000*max((anchor@q).y-p.y for p,q in zip(rest[key],cloud[key])))
            # Three small pads along the practice pommel. Use their static
            # centres so the animated cloth must actually reach the fixture.
            point=V(((16,-146.5,485),(-12,-113,453),(-33,-77,382))[j])*unit
            sample(key+' pad mm',near(key,[point])-8000*unit)
            if frame==36:
                p=min(cloud[key],key=lambda v:v.y)
                sample(key+' x',p.x/unit)
                sample(key+' y',p.y/unit)
                sample(key+' z',p.z/unit)
        hips=movement('hips').inverted()
        sample('swing_mm',1000*max((hips@p).z-q.z for part in TAIL for p,q in zip(cloud[part],rest[part]) if q.z<unit*275))
        sample('socket',sum(len(tree('Feather socket').overlap(tree(q))) for q in TAIL))
    if code=='633':
        tail=[v for part in TAIL for v in cloud[part]]
        sample('stride_mm',abs(position('foot.L').y-position('foot.R').y)*1000)
        sample('tier_gap_mm',near(SKIRTS[1],cloud[SKIRTS[0]][::4]))
        for skirt in SKIRTS:sample(skirt+' tail_mm',near(skirt,tail))
    if code=='643':
        web=cloud['Left web']
        area=0
        for i,j,k in tris['Left web']:
            a,b,c=web[i],web[j],web[k]
            if max(a.z,b.z,c.z)<.00025:area+=abs((b-a).cross(c-a).z)*.5
        sample('web_area_mm2',1e6*area)
        sample('web_lift_mm',1000*min(p.z for p in web))
        sample('front_clearance_mm',near('Front vented hem',web))
        if frame in (25,49):
            sample('load_'+str(frame),position('hips').x*1000)
            sample('patch_'+str(frame),area*1e6)


def check(code,work,fit,errors):
    if not work:return
    if code=='613':
        if max(fit['overall depth'])>.1:errors.append('step penetration')
        for q in ('Left knee patch at 19','Left middle toe at 38','Right middle toe at 64'):
            if abs(min(fit[q]))>.25:errors.append('missed contact '+q)
    if code=='623':
        if any(abs(min(fit[key+' pad mm']))>3 for key in KNOTS):errors.append('saddle contact')
        if min(fit['socket'])==0:errors.append('tail root')
    if code=='643' and min(fit['patch_25'])<1000:errors.append('web area')
    if code=='633' and max(fit['stride_mm'])<225:errors.append('short stride')


def arrange(scene,shots,dest,code):
    from build import setup,render
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    for i,(snapshot,angle) in enumerate(shots):
        x=(i-(len(shots)-1)*.5)*1.13
        transform=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        if code=='613' and i==5:
            # Show the stair in profile only. The step is outside the wardrobe GLB.
            u=UNIT[0]
            bpy.ops.mesh.primitive_cube_add(size=1)
            step=bpy.context.object
            step.matrix_world=transform@Matrix.Translation((0,-328*u,93.5*u))@Matrix.Diagonal((.42,242.6*u,187*u,1))
            mat=bpy.data.materials.new('Stair')
            mat.diffuse_color=(.21,.17,.13,1)
            step.data.materials.append(mat)
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    setup(2160,533,8.35,.677,.046,16)
    scene.cycles.max_bounces=2
    scene.cycles.samples=6
    render(dest/(code+'.png'))


def inspect(plate):
    peak=(19,36,33,49)[IDS.index(plate)]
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
    toes=[side+' '+name for side in ('Left','Right') for name in GROUND[k]]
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
