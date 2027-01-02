"""Actual re-imported pose/section contact checks for the 612 Shaft Guard.
Union of static and exported-animation named clearances, folded wing clearance and both buckle releases. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/612-motion.json'
PAIRS=[('Left toe_inner', 'Right toe_inner'), ('Left toe', 'Right toe'), ('Left toe_outer', 'Right toe_outer'), ('Left hallux', 'Right hallux'), ('fan 0', 'Tail fan -1'), ('fan 0', 'Tail fan 0'), ('fan 0', 'Tail fan 1'), ('fan 1', 'Tail fan -1'), ('fan 1', 'Tail fan 0'), ('fan 1', 'Tail fan 1'), ('fan 2', 'Tail fan -1'), ('fan 2', 'Tail fan 0'), ('fan 2', 'Tail fan 1'), ('fan 3', 'Tail fan -1'), ('fan 3', 'Tail fan 0'), ('fan 3', 'Tail fan 1'), ('fan 4', 'Tail fan -1'), ('fan 4', 'Tail fan 0'), ('fan 4', 'Tail fan 1'), ('fan 0', 'Joined legs and scaled ankles'), ('fan 0', 'coat hem'), ('fan 1', 'Joined legs and scaled ankles'), ('fan 1', 'coat hem'), ('fan 2', 'Joined legs and scaled ankles'), ('fan 2', 'coat hem'), ('fan 3', 'Joined legs and scaled ankles'), ('fan 3', 'coat hem'), ('fan 4', 'Joined legs and scaled ankles'), ('fan 4', 'coat hem'), ('Tail fan -1', 'Joined legs and scaled ankles'), ('Tail fan -1', 'coat hem'), ('Tail fan 0', 'Joined legs and scaled ankles'), ('Tail fan 0', 'coat hem'), ('Tail fan 1', 'Joined legs and scaled ankles'), ('Tail fan 1', 'coat hem'), ('coat hem', 'Joined legs and scaled ankles'), ('Left coat hem', 'Right coat hem'), ('Bill', 'Storm collar'), ('Throat and head', 'Storm collar'), ('Nape feathers', 'Storm collar'), ('fan 0', 'upper latch'), ('fan 0', 'lower latch'), ('fan 0', 'inner fleece'), ('fan 1', 'upper latch'), ('fan 1', 'lower latch'), ('fan 1', 'inner fleece'), ('fan 2', 'upper latch'), ('fan 2', 'lower latch'), ('fan 2', 'inner fleece'), ('fan 3', 'upper latch'), ('fan 3', 'lower latch'), ('fan 3', 'inner fleece'), ('fan 4', 'upper latch'), ('fan 4', 'lower latch'), ('fan 4', 'inner fleece'), ('upper latch', 'lower latch'), ('inner fleece', 'upper latch'), ('inner fleece', 'lower latch'), ('ankle down', 'hallux'), ('upper latch', 'coat hem'), ('lower latch', 'coat hem')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{s+" "+k for s in ("Left","Right") for k in ("upper latch","lower latch",*["fan "+str(i) for i in range(5)])}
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
            tips=[p for side in ('Left','Right') for i in range(5) for p in ps[f'{side} fan {i}']]
            hip=rig.pose.bones['hips'];to_hip=(rig.matrix_world@hip.matrix@hip.bone.matrix_local.inverted()@rig.matrix_world.inverted()).inverted()
            row={'frame':frame,'floor_mm':1000*floor,'folded_wing_span_mm':1000*(max(p.x for p in tips)-min(p.x for p in tips))}
            for side,s in (('Left',1),('Right',-1)):
                for item in ('upper latch','lower latch'):
                    k=side+' '+item;k0=k.replace(' ','_')
                    row[k0+'_gap_mm']=1000*min(trees[k].find_nearest(p)[-1] for p in tips)
                    row[k0+'_release_mm']=1000*max(s*((to_hip@q).x-p.x) for p,q in zip(rest[k],ps[k]))
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_612_release_fleece':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; independently moving upper and lower latches and folded wing flight-vertex distance; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/612.glb' if tier=='10m' else f'lod/{tier}/612.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
