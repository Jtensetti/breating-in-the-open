"""Actual re-imported pose/section contact checks for the 412 rope maker.
All fifteen reference motion contact pairs and exact mask-cowl clearances
are evaluated on each frame of each clip. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/412-motion.json'
PAIRS=[('Right buckle boot','Left buckle boot'),('Carved mask','Tucked cowl'),('Azure sockets','Tucked cowl'),
 ('Mask seat','Tucked cowl'),('Carved mask','crescent hand'),('Carved mask','bare arm'),
 ('Tucked cowl','crescent hand'),('Gusseted thigh pocket','crescent hand'),
 ('Flap and stud','crescent hand'),('Left crescent hand','Right crescent hand'),
 ('Gathered waist and fly','crescent hand'),('front brace','crescent hand'),
 ('open jerkin','crescent hand'),('billowed trouser','crescent hand'),('Y back brace','bare arm')]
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
                if name==k or name.endswith(k):current.setdefault(k,[]).append(idx)
    compact={}
    rest={k:[] for k in GROUPS}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    # Choose the actual front-most points on each source lens. The
    # head-bound forward ray then tests whether the folded cowl occludes
    # sight in the sampled rope pulling and gait poses.
    eye_indices=[]
    for sign in (-1,1):
        ids=[i for i,v in enumerate(rest['Azure sockets']) if sign*v.x>0]
        front=min(rest['Azure sockets'][i].y for i in ids)
        eye_indices.append([i for i in ids if rest['Azure sockets'][i].y<front+.006])
    assert all(eye_indices)
    result={}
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
            pb=rig.pose.bones['head']
            up=(rig.matrix_world@pb.matrix).to_3x3()@Vector((0,1,0))
            world=rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            direction=(world.to_3x3()@Vector((0,-1,0))).normalized()
            eye_rays=[]
            for ids in eye_indices:
                centre=sum((ps['Azure sockets'][i] for i in ids),Vector())/len(ids)
                eye_rays.append(trees['Tucked cowl'].ray_cast(centre,direction,.4)[0] is not None)

            row={'frame':frame,'floor_mm':round(1000*floor,5),
                'mask_pitch_degrees':math.degrees(math.atan2(-up.y,up.z)),
                'cowl_sightline_rays_blocked':sum(eye_rays),
                'hand_y_relative_hips_mm':1000*(.5*(pos('GripL')+pos('GripR')).y-pos('hips').y),
                'cowl_gap_mm':gap('Carved mask','Tucked cowl'),
                'sightline_socket_to_cowl_gap_mm':gap('Azure sockets','Tucked cowl'),
                'mask_seat_to_cowl_gap_mm':gap('Mask seat','Tucked cowl'),
                'cowl_min_above_waist_mm':1000*(min(v.z for v in ps['Tucked cowl'])-pos('spine').z),
                'left_sole_mm':1000*min(v.z for v in ps['Left buckle boot']),
                'right_sole_mm':1000*min(v.z for v in ps['Right buckle boot'])}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_412_pull':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/412.glb' if tier=='10m' else f'lod/{tier}/412.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
