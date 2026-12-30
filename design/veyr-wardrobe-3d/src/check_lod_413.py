"""Re-import school outfit and independently skinned hood. Test all original selected contacts and action seat props."""
from pathlib import Path
import bpy,sys,json,hashlib,itertools,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/413-motion.json'
PAIRS=[('Right boot and bindings','Left boot and bindings'),('Shell mask','Shoulder wrap'),('Shell mask','Sun pin'),('Shell mask','Folding hood'),('Shell mask','mitten'),('Chest satchel','mitten'),('Chest lock','mitten'),('Rear satchel','mitten'),('Rear lock','mitten'),('Rear satchel','blue sleeve'),('Left mitten','Right mitten'),('knee repair','snow gaiter'),('Blue snow coat','knee repair'),('Snow coat border','mitten')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Joined seat and gathered legs'}
PROPS=[((0,233,112),(258,137,112)),((0,373,275),(258,11,65))]
def box(spec):
    c,r=spec
    vs=[(Vector(c)+Vector((i*r[0],j*r[1],k*r[2])))*(1.22/910) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    return BVHTree.FromPolygons(vs,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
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
    mapping={};rest={k:[] for k in GROUPS}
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
                if name==k or (name.endswith(k)):current.setdefault(k,[]).append(idx)
    # Compact per-section indexing avoids duplication and nearest distance to irrelevant vertices.
    compact={}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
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
            def gap(k,pts):return 1000*min(trees[k].find_nearest(p)[-1] for p in pts)
            chest=rig.pose.bones['chest']
            m=rig.matrix_world@chest.matrix@chest.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            up=m.to_3x3()@Vector((0,0,1))
            row={'frame':frame,'floor_mm':round(1000*floor,5),'hip_z_mm':1000*pos('hips').z,
                 'hood_mask_gap_mm':gap('Folding hood',ps['Shell mask']),
                 'left_sole_mm':1000*min(p.z for p in ps['Left boot and bindings']),
                 'right_sole_mm':1000*min(p.z for p in ps['Right boot and bindings'])}
            if action.name=='action_413_sledge':
                seats=[box(p) for p in PROPS]
                def sg(n,tree):return 1000*min(tree.find_nearest(v)[3] for v in ps[n])
                row.update(lean_deg=math.degrees(math.atan2(up.y,up.z)),
                    bag_backrest_gap_mm=min(sg(n,seats[1]) for n in ('Rear satchel','Rear lock')),
                    coat_seat_gap_mm=sg('Blue snow coat',seats[0]),
                    seat_gap_mm=sg('Joined seat and gathered legs',seats[0]),
                    seat_crossings=sum(len(ob.overlap(trees[n])) for ob in seats for n in ('Rear satchel','Rear lock','Chest satchel','Blue snow coat','Joined seat and gathered legs')))
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_413_sledge':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned hood' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned hood','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/413.glb' if tier=='10m' else f'lod/{tier}/413.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
