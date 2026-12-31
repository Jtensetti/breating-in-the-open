"""Actual re-imported pose/section contact checks for the S202 Northern Fire Lookout.
Union of static and exported-animation named clearances, tail reach below ribbons, coat opening and independently hinged fan drops. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/S202-motion.json'
PAIRS=[('Grasping tail','ribbon'),('Grasping tail','coat point'),('Grasping tail','Belt'),
 ('Left drop 0','Left drop 1'),('Left drop 1','Left drop 2'),('Right drop 0','Right drop 1'),
 ('Right drop 1','Right drop 2'),('drop 2','eye'),('drop 2','sleeve')]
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
            local=(rig.matrix_world@rig.pose.bones['hips'].matrix).inverted()
            tail_tip=pos('tail_9')
            row['tail_tip_reach_mm']=1000*(tail_tip.y-pos('tail_0').y)
            row['tail_tip_height_mm']=1000*tail_tip.z
            row['ribbon_tail_clearance_mm']=1000*min(trees['ribbon'].find_nearest(v)[-1] for v in ps['Grasping tail'])
            row['coat_tail_clearance_mm']=1000*min(trees['coat point'].find_nearest(v)[-1] for v in ps['Grasping tail'])
            for side in ('L','R'):
                for j in range(3):
                    name='drop'+str(j)+'.'+side
                    row[name+'_flex_deg']=math.degrees(rig.pose.bones[name].matrix_basis.to_quaternion().angle)
            row['ribbon_L_flex_deg']=math.degrees(rig.pose.bones['ribbon.L'].matrix_basis.to_quaternion().angle)
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; tail reach below ribbons, coat opening and independently hinged fan drops; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/S202.glb' if tier=='10m' else f'lod/{tier}/S202.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
    for tier in records:
        for clip,result in records[tier]['clips'].items():
            for pair,contact in result['contact'].items():assert not contact['overlap_frames'],(tier,clip,pair)
        ctl=records[tier]['clips']['action_S202_reach_below_ribbons']['controls']
        assert ctl['tail_tip_reach_mm'][1]-ctl['tail_tip_reach_mm'][0]>100
        assert min(ctl['drop'+str(j)+'.'+side+'_flex_deg'][1] for j in range(3) for side in ('L','R'))>10
    # All actual named intersection results are retained.
    OUT.write_text(json.dumps(records,indent=2)+'\n')
