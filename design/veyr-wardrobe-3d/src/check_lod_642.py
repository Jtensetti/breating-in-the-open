"""Actual re-imported pose/section contact checks for the 642 Bell Singer.
Union of static and exported-animation named clearances, vocal throat, mandible, stole and folded wing clearance. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/642-motion.json'
FANS=['fan '+str(i) for i in range(5)]
TAIL=['Tail fan '+str(i) for i in (-1,0,1)]
TOES=('toe_inner','toe','toe_outer','hallux')
LOWER='Joined legs and scaled ankles';WRAP='coat hem';NECK='Throat and head';BILL='Bill';VINE='Reversible blue vine';JAW='Singing mandible';LAPEL='Crossed silk lapels';ENDS='Sash ribbons'
PAIRS=[('Left '+toe,'Right '+toe) for toe in TOES]+[(wing,tail) for wing in FANS for tail in TAIL]+[(part,item) for part in FANS+TAIL for item in (LOWER,WRAP)]+[(WRAP,LOWER),('Left '+WRAP,'Right '+WRAP)]+[(part,ENDS) for part in FANS+TAIL+[LOWER]]+[(part,VINE) for part in FANS+TAIL+[LOWER,ENDS,NECK,BILL,JAW,WRAP,'coverts']]+[(part,LAPEL) for part in (NECK,BILL,JAW,'Swept crest')]+[(ENDS,WRAP)]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{s+' '+k for s in ('Left','Right') for k in FANS}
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
            left=[p for k in FANS for p in ps['Left '+k]];right=[p for k in FANS for p in ps['Right '+k]]
            tails=[p for k in TAIL for p in ps[k]]
            def movement(b):
                bone=rig.pose.bones[b]
                return rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            unit=2.01/912
            neck=movement('neck').inverted();head=movement('head').inverted()
            band=[neck@q for p,q in zip(rest[NECK],ps[NECK]) if 752*unit<p.z<757*unit]
            assert band,(tier,'throat band')
            row={'frame':frame,'floor_mm':1000*floor,'panel_gap_mm':1000*min(trees[VINE].find_nearest(p)[-1] for p in left+right),'lapel_gap_mm':1000*min(trees[LAPEL].find_nearest(p)[-1] for p in ps[NECK]),'throat_mm':1000*(max(p.x for p in band)-min(p.x for p in band)),'mandible_drop_mm':1000*max(p.z-(head@q).z for p,q in zip(rest[JAW],ps[JAW])),'span_mm':1000*(max(p.x for p in left)-min(p.x for p in right))}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_642_sustain_note':
            clips['frame_samples']=rows
            clips['inhale_expansion_mm']=rows[53]['throat_mm']-rows[25]['throat_mm']
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; throat width, mandible drop, lapel and stole clearance; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/642.glb' if tier=='10m' else f'lod/{tier}/642.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    for tier,record in records.items():
        action=record['clips']['action_642_sustain_note']
        assert action['inhale_expansion_mm']>=5,(tier,action['inhale_expansion_mm'])
        assert not any(v['overlap_max_pairs'] for clip in record['clips'].values() for v in clip['contact'].values()),tier
    OUT.write_text(json.dumps(records,indent=2)+'\n')
