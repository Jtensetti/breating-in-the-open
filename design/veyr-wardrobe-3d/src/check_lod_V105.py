"""Actual re-imported pose/section contact checks for the V105 On the Last Shift.
Actual exported-animation squat depth, coil compression, rigid case/hand/leg and horn clearances. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/V105-motion.json'
PAIRS=[('Left tool case','Left hand'),('Right tool case','Right hand'),('Left tool case','Left sleeve'),('Right tool case','Right sleeve'),('Left hand','Left leg'),('Right hand','Right leg'),('Left horn','Left sleeve'),('Right horn','Right sleeve'),('Left horn','Work collar'),('Right horn','Work collar'),('Left shoe','Right shoe'),('Left heel coil','Left leg'),('Right heel coil','Right leg'),('Left heel coil','Left tool case'),('Right heel coil','Right tool case'),('Left webbing','Left hand'),('Right webbing','Right hand'),('Left webbing','Left heel coil'),('Right webbing','Right heel coil'),('Left hand','Right hand'),('Fitted jacket','Left hand'),('Fitted jacket','Right hand'),('Orange vest','Left hand'),('Orange vest','Right hand'),('Left tool case','Left shoe'),('Right tool case','Right shoe')]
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
    coil_names=('Left heel coil','Right heel coil')
    face_keys={k:[{tuple(round(v,6) for v in rest[k][i]) for i in t} for t in resttris[k]] for k in coil_names}
    centers={k:[sum(rest[k][i].z for i in t)/3 for t in resttris[k]] for k in coil_names}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for k in coil_names:record[k+'/self']={'overlap_frames':[],'overlap_max_pairs':0}
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS};depth=-99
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
            for k in coil_names:
                # The far crossed-strip proxy intentionally intersects along the
                # same turn. Reject intersections between non-neighbouring turns.
                hits=sum(1 for i,j in trees[k].overlap(trees[k]) if j>i and face_keys[k][i].isdisjoint(face_keys[k][j]) and (tier!='120m' or abs(centers[k][i]-centers[k][j])>.009))
                r=record[k+'/self']
                if hits:r['overlap_frames'].append(frame)
                r['overlap_max_pairs']=max(r['overlap_max_pairs'],hits)
            pos=lambda b:rig.matrix_world@rig.pose.bones[b].head
            row={'frame':frame,'floor_mm':1000*floor,'hip_m':pos('hips').z}
            for name,d in (('Left','.L'),('Right','.R')):
                q=ps[name+' heel coil'];row[name+'_coil_height_mm']=1000*(max(v.z for v in q)-min(v.z for v in q))
                row[name+'_heel_floor_mm']=1000*min(v.z for i,v in enumerate(ps[name+' shoe']) if rest[name+' shoe'][i].y>0)
                axes=[rig.matrix_world.to_3x3()@rig.pose.bones[b+d].matrix.to_3x3()@Vector((0,1,0)) for b in ('thigh','shin')]
                row[name+'_knee_deg']=math.degrees(axes[0].angle(axes[1]))
            for x,y in PAIRS:
                row[x+'/'+y+'_gap_mm']=1000*min(trees[x].find_nearest(v)[-1] for v in ps[y])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'actual squat, knee flexion, separate skinned spring compression, heel floor, mechanical hand and rigid case; self-contact excludes rest-adjacent triangles and far intentionally crossed-strip neighboring faces; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/V105.glb' if tier=='10m' else f'lod/{tier}/V105.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    # All actual named intersection results are retained.
    OUT.write_text(json.dumps(records,indent=2)+'\n')
