"""Actual deformed pose and section checks for 511 Anchor Workshop.
All 18 reviewed named pairs and five winch fixture contact checks.
Sampled authored clips, not continuous live collision."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/511-motion.json'
PAIRS=[('rolled horn','Brass ring harness'),('rolled horn','arm'),
       ('belt cases','thigh bellows pocket'),('belt cases','Broad torso'),
       ('belt cases','Ochre work blouse'),('belt cases','knee shell'),
       ('Pin punch and two driver handles','Broad torso'),('Pin punch and two driver handles','Ochre work blouse'),
       ('workshop hand','thigh bellows pocket'),('workshop hand','belt cases'),('workshop hand','knee shell'),
       ('workshop hand','voluminous trouser leg'),('Left knee shell','Right knee shell'),('Left laced boot','Right laced boot'),
       ('side kit','thigh bellows pocket'),('rear kit','thigh bellows pocket'),('side kit','Broad torso'),('rear kit','Broad torso')]
FIXTURE_PARTS=['Right workshop hand','Right arm','Right belt cases','Right thigh bellows pocket','Right knee shell']
GROUPS=set(sum((list(p) for p in PAIRS),[]))|set(FIXTURE_PARTS)|{"Left belt cases","Left thigh bellows pocket","Right belt cases","Right thigh bellows pocket"}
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
    sys.path.insert(0,str(ROOT/'src'))
    from review_forge_women import winch
    fixture=winch(0)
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
        if action.name=='action_511_winch':
            for k in FIXTURE_PARTS:record[k+'/Winch']={'overlap_frames':[],'overlap_max_pairs':0}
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
            if action.name=='action_511_winch':
                for k in FIXTURE_PARTS:
                    n=len(fixture.overlap(trees[k]));m=record[k+'/Winch']
                    if n:m['overlap_frames'].append(frame)
                    m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            low=min(ps['Left belt cases'],key=lambda v:v.z)
            pocket=sum(ps['Left thigh bellows pocket'],Vector())/len(ps['Left thigh bellows pocket'])
            row={'frame':frame,'floor_mm':1000*floor,
                'hip_height_m':pos('hips').z,'right_knee_m':pos('shin.R').z,
                'lowest_case_above_pocket_center_mm':1000*(low.z-pocket.z),
                'case_forward_of_pocket_mm':1000*(pocket.y-low.y),
                'case_gap_mm':min(gap(side+' belt cases','thigh bellows pocket') for side in ('Left','Right')),
                'belt_to_torso_mm':min(gap(side+' belt cases','Broad torso') for side in ('Left','Right')),
                'horn_harness_gap_mm':gap('rolled horn','Brass ring harness'),
                'right_grip_height_m':pos('GripR').z,
                'left_sole_mm':1000*min(v.z for v in ps['Left laced boot']),
                'right_sole_mm':1000*min(v.z for v in ps['Right laced boot'])}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_511_winch':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/511.glb' if tier=='10m' else f'lod/{tier}/511.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
