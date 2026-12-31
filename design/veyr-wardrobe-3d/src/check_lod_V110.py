"""Actual re-imported pose/section contact checks for the V110 Lift Mechanic.
Exported-animation named clearances, exact piston endpoints, axial coil clearance, satchel reach, and tail excursion. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/V110-motion.json'
TAIL='Prehensile tail';BAG='Vermilion tool satchel'
PAIRS=[('return spring','trouser leg'),('return spring','red toe boot'),('return spring','piston'),
 ('return spring','upper stop'),('return spring','lower stop'),(TAIL,'trouser leg'),(TAIL,'red toe boot'),(TAIL,BAG),
 ('Left forearm and digits',BAG),('Right hand',BAG),('Rolled sleeve',BAG),('Leather goggle harness','Smile and eyes'),
 ('Right hand','return spring'),('Left forearm and digits','return spring')]
GROUPS=set(sum((list(p) for p in PAIRS),[])+[s+' '+k for s in ('Left','Right') for k in ('piston','red toe boot','return spring')])
from finish_v110 import U,TURNS,WIRE,STROKE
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
    tips=[i for i,v in enumerate(rest['Right hand']) if v.z<321*U]
    assert tips,(tier,'no fingertips')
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
            local=(rig.matrix_world@rig.pose.bones['hips'].matrix).inverted()
            tail_tip=local@min(ps[TAIL],key=lambda v:v.z)
            row={'frame':frame,'floor_mm':1000*floor,'tail_tip_lateral_mm':1000*tail_tip.x,
                 'tail_tip_height_mm':1000*min(v.z for v in ps[TAIL]),
                 'minimum_tail_trouser_gap_mm':1000*min(trees['trouser leg'].find_nearest(v)[-1] for v in ps[TAIL]),
                 'minimum_hand_bag_gap_mm':1000*min(trees[BAG].find_nearest(v)[-1] for v in ps['Right hand']),
                 'minimum_fingertip_bag_gap_mm':1000*min(trees[BAG].find_nearest(ps['Right hand'][i])[-1] for i in tips)}
            for side,dot in [('Left','.L'),('Right','.R')]:
                a,b=(pos(k+dot) for k in ('capA','capB'));line=(b-a).normalized()
                span=(b-a).length;rod=ps[side+' piston'];coord=[(v-a).dot(line) for v in rod]
                caps=[]
                for c in (min(coord),max(coord)):
                    vv=[v for v,t in zip(rod,coord) if abs(t-c)<.00001]
                    caps.append(sum(vv,vv[0]*0)/len(vv))
                row[side+'_span_mm']=1000*span
                row[side+'_end_error_mm']=1000*max((a-caps[0]).length,(b-caps[1]).length)
                row[side+'_axial_turn_space_mm']=1000*(span*.64/TURNS-2*WIRE*U)
                row[side+'_boot_floor_mm']=1000*min(v.z for v in ps[side+' red toe boot'])
                row[side+'_spring_piston_gap_mm']=1000*min(trees[side+' piston'].find_nearest(v)[-1] for v in ps[side+' return spring'])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearance and spring compression and fingertip reach in sampled exported skeletal clips, not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/V110.glb' if tier=='10m' else f'lod/{tier}/V110.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
