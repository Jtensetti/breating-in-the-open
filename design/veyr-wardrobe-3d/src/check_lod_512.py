"""Actual re-imported pose/section contact checks for the 512 Snow Clearer.
All sixteen original named clearance pairs plus bilateral head scan, collar elevation and rear cape tip. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/512-motion.json'
PAIRS=[(p,q) for p in ('ridged horn','Forks of grey beard') for q in ('Upturned collar','pointed rain cape','shoulder piece','front harness')]+[(p,q) for p in ('weathered hand','forearm','red breeches','knee patch') for q in ('long storm flap','pointed rain cape')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts

def probe(tier,path):
    scene,rig,parts=load(path)
    mapping={};rest={}
    for ob in parts:
        current={};mapping[ob.name]=current
        tag=ob.data.attributes.get('_SECTION')
        labels=json.loads(ob['source_sections']) if tag else {}
        for face in ob.data.loop_triangles:
            idx=tuple(face.vertices)
            if tag:
                values={round(tag.data[i].value) for i in idx}
                assert len(values)==1,(tier,ob.name,idx,values)
                name=labels[str(values.pop())]
            else:name=ob.name.split('.')[0]
            for k in GROUPS:
                if name==k or name in ('Left '+k,'Right '+k):current.setdefault(k,[]).append(idx)
    compact={}
    rest={k:[] for k in GROUPS};resttris={k:[] for k in GROUPS}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            off=len(rest[k]);resttris[k].extend(tuple(i+off for i in t) for t in compact[ob.name,k][1]);rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    result={}
    from mathutils import Matrix
    pivot=Vector((0,-.013,1.651));T=Matrix.Translation(pivot)
    arc=[]
    for lift in (0,.012,.02):
        stationary=BVHTree.FromPolygons([p+Vector((0,0,lift)) for p in rest['Upturned collar']],resttris['Upturned collar'],all_triangles=True)
        for degrees in range(-90,91,10):
            turn=T@Matrix.Rotation(math.radians(degrees),4,'Z')@T.inverted()
            horn=[turn@p for p in rest['ridged horn']]
            moving=BVHTree.FromPolygons(horn,resttris['ridged horn'],all_triangles=True)
            gap=min(stationary.find_nearest(p)[-1] for p in horn)*1000
            arc.append({'degrees':degrees,'lift_mm':lift*1000,'overlaps':len(moving.overlap(stationary)),'horn_vertex_gap_mm':gap})
    rear_gap=1000*(min(v.z for v in rest['knee patch'])-min(v.z for v in rest['pointed rain cape']))
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in GROUPS}
            for a,b in PAIRS:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def gap(a,b):
                return 1000*min(min(trees[b].find_nearest(p)[-1] for p in ps[a]),min(trees[a].find_nearest(p)[-1] for p in ps[b]))
            head=rig.pose.bones['head'];chest=rig.pose.bones['chest']
            # Remove armature-space rest bases and project the relative facing
            # direction onto the world XY plane, avoiding local-bone Euler axes.
            def delta(b):return (rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_quaternion()
            v=delta(chest).inverted()@delta(head)@Vector((0,-1,0))
            yaw=math.degrees(math.atan2(v.x,-v.y))
            col=rig.pose.bones['collar'].matrix_basis.to_quaternion().angle
            cape=min(p.z for p in ps['pointed rain cape']);knee=min(p.z for p in ps['knee patch'])
            row={'frame':frame,'floor_mm':1000*floor,'relative_head_scan_degrees':yaw,
                 'collar_local_angle_degrees':math.degrees(col),'cape_tip_below_knee_patch_mm':1000*(knee-cape),
                 'horn_collar_gap_mm':gap('ridged horn','Upturned collar'),
                 'beard_collar_gap_mm':gap('Forks of grey beard','Upturned collar')}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_512_collar':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'rigid_horn_arc':arc,'rest_cape_tip_below_knee_patch_mm':rear_gap}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/512.glb' if tier=='10m' else f'lod/{tier}/512.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
