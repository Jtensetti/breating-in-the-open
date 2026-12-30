"""Actual re-imported pose/section contact checks for the 532 At the Forge.
Union of static and exported-animation named clearances, hammer strike and swept grip, apron and tied fringe. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/532-motion.json'
PAIRS=list(dict.fromkeys([(p,q) for p in ('Soot apron','Tucked knot and fringe') for q in ('hammer glove','gathered breeches','Rust jacket','riveted vambrace')]+[('Soot apron','Tucked knot and fringe'),('ridged horn','High split collar'),('Bound plait','Rust jacket'),('Bound plait','High split collar'),('riveted vambrace','hammer sleeve'),('riveted vambrace','Checked sash'),('ridged horn','hammer sleeve'),('ridged horn','riveted vambrace'),('hammer glove','Checked sash'),('Soot apron','protective boot'),('Forged hammer','riveted vambrace'),('Forged hammer','ridged horn'),('Forged hammer','Bound plait'),('Forged hammer','Soot apron'),('Forged hammer','Left hammer glove'),('Forged hammer','gathered breeches'),('Forged hammer','Tucked knot and fringe')]))
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Right hammer glove','Left riveted vambrace','Right riveted vambrace'}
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
            tool=rig.matrix_world@rig.pose.bones['hammer'].tail
            elbow=min(trees[side+' riveted vambrace'].find_nearest(pos('forearm.'+side[0]))[3] for side in ('Left','Right'))
            cord=(sum(ps['Tucked knot and fringe'],Vector())/len(ps['Tucked knot and fringe'])-pos('hips')).length
            grip=min(min(trees['Right hammer glove'].find_nearest(p)[-1] for p in ps['Forged hammer']),min(trees['Forged hammer'].find_nearest(p)[-1] for p in ps['Right hammer glove']))
            row={'frame':frame,'floor_mm':1000*floor,'hammer_height_mm':1000*tool.z,'hammer_forward_mm':-1000*tool.y,'elbow_to_guard_mm':1000*elbow,'knot_center_to_hips_mm':1000*cord,'grip_nearest_vertex_mm':1000*grip,'hammer_right_glove_attachment_pairs':len(trees['Forged hammer'].overlap(trees['Right hammer glove']))}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_532_strike':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances and grip attachment samples through actual exported clips; no physical anvil or live impacts'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/532.glb' if tier=='10m' else f'lod/{tier}/532.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
