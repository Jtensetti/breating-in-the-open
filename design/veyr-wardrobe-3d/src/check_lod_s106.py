"""Actual re-imported pose/section contact checks for the S106 Alarm over Haldren.
Union of static and exported-animation named clearances, braking stroke, cyan rescue-light visibility and case stability. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/S106-motion.json'
FANS=['fan '+str(i) for i in range(5)]
TAIL=['Tail fan '+str(i) for i in (-1,0,1)]
TOES=('toe_inner','toe','toe_outer','hallux')
CASES=['Left rescue case','Right rescue case'];LIGHTS=['Cyan rescue lights','Left Cyan rescue lights','Right Cyan rescue lights']
PAIRS=[('Left rescue case','Right rescue case')]+[(case,tail) for case in CASES for tail in TAIL]+[(side+' rescue case',side+' '+fan) for side in ('Left','Right') for fan in FANS]+[('Left '+toe,'Right '+toe) for toe in TOES]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|set(LIGHTS)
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
                if name==k:current.setdefault(k,[]).append(idx)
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
            # Cases must keep their actual keyed rigid relation to hips.
            hips=rig.pose.bones['hips'];tr=rig.matrix_world@hips.matrix@hips.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            case_drift=max(1000*max((tr@a-b).length for a,b in zip(rest[n],ps[n])) for n in CASES)
            left=[p for k in FANS for p in ps['Left '+k]];right=[p for k in FANS for p in ps['Right '+k]]
            tails=[p for k in TAIL for p in ps[k]]
            row={'frame':frame,'floor_mm':1000*floor,'case_mount_drift_mm':case_drift,
                 'case_level_difference_mm':1000*abs(pos('case.L').z-pos('case.R').z),
                 'case_tail_clearance_mm':1000*min(trees[tail].find_nearest(p)[-1] for n in CASES for p in ps[n] for tail in TAIL),
                 'span_mm':1000*(max(p.x for p in left)-min(p.x for p in right)),
                 'tail_width_mm':1000*(max(p.x for p in tails)-min(p.x for p in tails))}
            # Cinematic line of sight from behind and above. Actual deformed geometry,
            # triangle centroids per named light and camera position; no GPU emission assertion.
            if action.name=='action_S106_braking_stroke' and frame%6==0:
                gg=[];tt=[]
                for ob in parts:
                    ev=ob.evaluated_get(graph);off=len(gg);gg.extend(ev.matrix_world@v.co for v in ev.data.vertices)
                    tt.extend(tuple(off+i for i in t.vertices) for t in ev.data.loop_triangles)
                body=BVHTree.FromPolygons(gg,tt,all_triangles=True)
                for label,origin in [('overhead',Vector((0,2,4.2))),('rear',Vector((0,3.8,1.8)))]:
                    for n in LIGHTS:
                        vv=ps[n];nn=0
                        for tri in fs[n]:
                            target=sum((vv[i] for i in tri),Vector())/3
                            ray=target-origin;hit=body.ray_cast(origin,ray.normalized(),ray.length-.002)
                            nn+=int(hit[0] is None)
                        row[label+'_'+n+'_visible_fraction']=nn/len(fs[n])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name=='action_S106_braking_stroke':clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; rigid case mount drift, case and tail clearance, wing span, centre-ray light visibility; no GPU emission; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/S106.glb' if tier=='10m' else f'lod/{tier}/S106.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    for tier,record in records.items():
        for clip,result in record['clips'].items():
            for pair,contact in result['contact'].items():assert not contact['overlap_frames'],(tier,clip,pair)
        ctl=record['clips']['action_S106_braking_stroke']['controls']
        assert ctl['case_mount_drift_mm'][1]<.01 and ctl['case_level_difference_mm'][1]<.01
        assert ctl['case_tail_clearance_mm'][0]>100 and ctl['span_mm'][1]>2000
        assert ctl['rear_Cyan rescue lights_visible_fraction'][0]>.5
    OUT.write_text(json.dumps(records,indent=2)+'\n')
