"""Re-import baking outfit and independently skinned hood. Test all original selected contacts and action seat props."""
from pathlib import Path
import bpy,sys,json,hashlib,itertools,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/433-motion.json'
PAIRS=[('Right ash clog','Left ash clog'),('Shell mask','Folded kerchief'),('Shell mask','Folding hood'),('Shell mask','open hand'),('Left open hand','Right open hand'),('open hand','Apron knot'),('open hand','Folded sash'),('open hand','Front apron'),('open hand','Rear apron'),('Front apron','baker breeches'),('Rear apron','baker breeches'),('Front apron','ash clog'),('Flour scatter','open hand'),('Flour scatter','baker breeches'),('Left ash clog','Right baker breeches'),('Right ash clog','Left baker breeches')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))
U=1.235/910
def box(c,r):
    vs=[(Vector(c)+Vector((i*r[0],j*r[1],k*r[2])))*U for i in (-1,1) for j in (-1,1) for k in (-1,1)]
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
    stool=box((0,-249,63.5),(227,126,63.5));stop=box((0,-249,63.25),(227,126,63.25))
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
                 'left_sole_mm':1000*min(p.z for p in ps['Left ash clog']),
                 'right_sole_mm':1000*min(p.z for p in ps['Right ash clog'])}
            if action.name=='action_433_climb':
                row.update(lean_deg=math.degrees(math.atan2(up.y,up.z)),
                    left_sole_y_mm=1000*min(p.y for p in ps['Left ash clog']),
                    right_sole_y_mm=1000*min(p.y for p in ps['Right ash clog']),
                    front_apron_knee_gap_mm=gap('Front apron',ps['baker breeches']),
                    rear_apron_knee_gap_mm=gap('Rear apron',ps['baker breeches']),
                    front_apron_step_gap_mm=1000*min(stool.find_nearest(v)[3] for v in ps['Front apron']),
                    front_apron_step_crossings=len(stool.overlap(trees['Front apron'])),
                    rear_apron_step_crossings=len(stool.overlap(trees['Rear apron'])),
                    foot_penetrations=len(stop.overlap(trees['ash clog'])))
            # Same original rear sash-vs-apron radial ordering in the hip frame.
            hip=pos('hips');hb=rig.pose.bones['hips'];basis=(rig.matrix_world@hb.matrix@hb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()
            sample=[]
            for i in range(27,46):
                a=math.tau*i/72;dr=basis@Vector((math.sin(a),-math.cos(a),0))
                for dz in (73,79,85):
                    origin=hip+dr*(U*166)+Vector((0,0,dz*U))
                    seam=trees['Folded sash'].ray_cast(origin,-dr,U*116)[3]
                    fabric=trees['Rear apron'].ray_cast(origin,-dr,U*116)[3]
                    if seam is not None and fabric is not None:sample.append(1000*(fabric-seam))
            row.update(rear_sash_samples=len(sample),rear_sash_occluded_samples=sum(x<0 for x in sample),rear_sash_order_min_mm=min(sample) if sample else None)
            rows.append(row)
        keys=[k for k in rows[0] if k not in ('frame','rear_sash_order_min_mm')]
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        clips['rear_sash']={'total_samples':sum(r['rear_sash_samples'] for r in rows),'occluded_samples':sum(r['rear_sash_occluded_samples'] for r in rows),'order_min_mm':min((r['rear_sash_order_min_mm'] for r in rows if r['rear_sash_order_min_mm'] is not None),default=None)}
        if action.name=='action_433_climb':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned hood' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned hood','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/433.glb' if tier=='10m' else f'lod/{tier}/433.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
