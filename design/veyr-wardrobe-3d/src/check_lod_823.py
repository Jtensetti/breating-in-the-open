"""Actual re-imported pose/section contact checks for the 823 The First Riding Lesson.
Union of static and exported-animation named clearances, front sash height compression and lateral knot clearance. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/823-motion.json'
PAIRS=[('Short tawny tail','riding skirt'),('Short tawny tail','red horse'),('Oak toggle 495','Side knot'),('Oak toggle 563','Side knot'),('Oak toggle 495','Short tie'),('paw','riding skirt'),('paw','Riding pocket'),('Left cup ear','Cloth riding cap'),('Right cup ear','Cloth riding cap')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Cloth girdle'}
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
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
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
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def movement(b):
                part=rig.pose.bones[b]
                return rig.matrix_world@part.matrix@part.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            row={'frame':frame,'floor_mm':1000*floor}
            inv=movement('hips').inverted()
            localbelt=[inv@v for v in ps['Cloth girdle']]
            front=[v for v in localbelt if abs(v.x)<.09 and v.y<-.105]
            rear=[v for v in localbelt if abs(v.x)<.09 and v.y>.105]
            row['front_belt_height_mm']=1000*(max(v.z for v in front)-min(v.z for v in front))
            row['rear_belt_height_mm']=1000*(max(v.z for v in rear)-min(v.z for v in rear))
            row['waist_fold_scale']=rig.pose.bones['WaistFold'].matrix_basis.to_scale().y
            row['knot_offset_mm']=1000*min(abs((inv@v).x)for v in ps['Side knot'])
            row['knot_toggle_495_gap_mm']=1000*min(trees['Oak toggle 495'].find_nearest(v)[-1] for v in ps['Side knot'])
            row['knot_toggle_563_gap_mm']=1000*min(trees['Oak toggle 563'].find_nearest(v)[-1] for v in ps['Side knot'])
            row['short_tie_toggle_495_gap_mm']=1000*min(trees['Oak toggle 495'].find_nearest(v)[-1] for v in ps['Short tie'])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    action=result['action_823_lean']['frame_samples']
    assert min(r['waist_fold_scale'] for r in action)<.63,tier
    assert min(r['front_belt_height_mm'] for r in action)<.85*max(r['front_belt_height_mm'] for r in action),tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; front sash height compression and lateral knot clearance; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/823.glb' if tier=='10m' else f'lod/{tier}/823.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    if set(records)=={'10m','40m','120m'}:
        for tier in ('40m','120m'):
            for clip,row in records[tier]['clips'].items():
                for pair,rec in row['contact'].items():
                    prior=records['10m']['clips'][clip]['contact'][pair]
                    if pair in ('Short tawny tail/riding skirt','Short tawny tail/red horse','Oak toggle 495/Side knot','Oak toggle 563/Side knot','Oak toggle 495/Short tie','Left cup ear/Cloth riding cap','Right cup ear/Cloth riding cap','paw/riding skirt','paw/Riding pocket'):
                        assert set(rec['overlap_frames'])<=set(prior['overlap_frames']),(tier,clip,pair)
                        assert rec['overlap_max_pairs']<=prior['overlap_max_pairs'],(tier,clip,pair)
                        assert not rec['overlap_frames'],(tier,clip,pair)

    OUT.write_text(json.dumps(records,indent=2)+'\n')
