"""V113 Rail Breaker: actual exported animation cuff/pivot and battery pocket clearances.
Named BVH samples, not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/V113-motion.json'
PAIRS=[]
for side in ('Left','Right'):
 for a,b in [('cuff','battery pocket'),('hand','battery pocket'),('gauntlet scales','battery pocket'),('wrist pivot','battery pocket'),('horn','arm'),('side plait','cuff'),('hand','leg'),('battery pocket','knee guard')]:PAIRS.append((side+' '+a,side+' '+b))
PAIRS.extend([('Left hand','Right hand'),('Left shoe','Right shoe'),('Long central plait','Left cuff'),('Long central plait','Right cuff'),('Striped work vest','Left hand'),('Striped work vest','Right hand')])
for side in ('Left','Right'):
 for n in ('horn','cuff'):
  PAIRS.append((side+' '+n,'Striped work vest'))
GROUPS=set(sum((list(p)for p in PAIRS),[]))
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
    mapping={}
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
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in sorted(GROUPS)}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in sorted(GROUPS)};fs={k:[] for k in sorted(GROUPS)}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in sorted(GROUPS)}
            for a,b in PAIRS:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            row={'frame':frame,'floor_mm':1000*floor,'hands_gap_mm':1000*(pos('hand.L')-pos('hand.R')).length}
            left,right=pos('GripL'),pos('GripR')
            row.update(grip_span_mm=1000*(left-right).length,grip_height_mm=500*(left.z+right.z),
                       grip_level_error_mm=1000*abs(left.z-right.z))
            for side in ('Left','Right'):
                suffix='.'+side[0]
                origin=pos('bearing'+suffix)
                row[side+' wrist_origin_error_mm']=1000*(origin-pos('hand'+suffix)).length
                # Express deformed bearing-stack vertices about the current
                # wrist centre. A circular stack is axially centred when the
                # transverse extents have equal positive and negative radii.
                axis=(rig.matrix_world @ rig.pose.bones['bearing'+suffix].matrix).to_3x3().inverted()
                local=[axis@(v-origin) for v in ps[side+' wrist pivot']]
                row[side+' pivot_transverse_midpoint_mm']=500*math.hypot(*(
                    max(v[i] for v in local)+min(v[i] for v in local) for i in (0,2)))
                for n in ('cuff','hand','wrist pivot'):
                    row[side+' '+n+'_case_gap_mm']=1000*min(trees[side+' battery pocket'].find_nearest(v)[-1] for v in ps[side+' '+n])
            rows.append(row)
        keys=sorted(set(rows[0])-{'frame'})
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named cuff/pivot/hand/pocket/rail-lift contacts in sampled exported skeletal clips, not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/V113.glb' if tier=='10m' else f'lod/{tier}/V113.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    if set(records)=={'10m','40m','120m'}:
        for tier,data in records.items():
            for clip,values in data['clips'].items():
                assert len(values['contact'])==26
                for pair,contact in values['contact'].items():
                    frames=set(contact['overlap_frames'])
                    if pair in ('Left hand/Left leg','Right hand/Right leg'):
                        allowed=records['10m']['clips'][clip]['contact'][pair]['overlap_frames']
                        assert frames.issubset(allowed),(tier,clip,pair,frames-set(allowed))
                    else:
                        assert not frames,(tier,clip,pair,frames)
                controls=values['controls']
                assert controls['floor_mm'][0]>-.01,(tier,clip)
                for side in ('Left','Right'):
                    assert controls[side+' wrist_origin_error_mm'][1]<.001,(tier,clip,side)
                    assert controls[side+' pivot_transverse_midpoint_mm'][1]<.1,(tier,clip,side)
            lift=data['clips']['action_V113_rail_lift']['frame_samples']
            assert len(lift)==65
            assert all(abs(q['grip_span_mm']-542.084)<.001 for q in lift[24:])
            assert lift[56]['grip_height_mm']-lift[24]['grip_height_mm']>610
        OUT.write_text(json.dumps(records,indent=2)+'\n')
