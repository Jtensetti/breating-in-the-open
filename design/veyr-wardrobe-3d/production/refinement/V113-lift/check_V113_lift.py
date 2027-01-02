"""Blender measurement of original and additive V113 rail lift, no writes to the assets.
Pass the 3D wardrobe root and an output path after --. Optional third argument is a tier.
"""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from V113_lift_preview import correct_lift, strength
args=sys.argv[sys.argv.index('--')+1:]
ROOT=Path(args[0]).resolve()
OUT=Path(args[1]).resolve()
sys.path.insert(0,str(ROOT/'src'))
from check_lod_V113 import load, PAIRS as original_pairs
PAIRS=original_pairs.copy()
for side in ('Left','Right'):
    for a,b in [('hand','knee guard'),('cuff','knee guard'),('gauntlet scales','leg'),
                ('cuff','leg'),('wrist pivot','leg'),('gauntlet scales','knee guard'),
                ('wrist pivot','knee guard'),('arm','battery pocket'),('arm','leg')]:
        PAIRS.append((side+' '+a,side+' '+b))
    PAIRS.append((side+' hand','Long central plait'))
    PAIRS.append((side+' hand',side+' side plait'))
GROUPS={k for pair in PAIRS for k in pair}
def probe(tier,path,preview):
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
        lift=action.name=='action_V113_rail_lift'
        frames=list(range(round(action.frame_range[1])+1))
        if lift:
            frames=sorted(frames+[i/4 for i in range(17,152) if i%4])
        for frame in frames:
            scene.frame_set(int(frame),subframe=frame-int(frame))
            def socket(name):
                return rig.matrix_world@rig.pose.bones[name].matrix
            if lift:
                base={n:socket(n) for n in ('GripL','GripR')}
                if preview:
                    correct_lift(rig,frame)
                    bpy.context.view_layer.update()
                offset=Vector((0,-.099*strength(frame),0)) if preview else Vector((0,0,0))
                err=1000*max((socket(n).translation-m.translation-offset).length for n,m in base.items())
                axiserr=max((socket(n).to_3x3()-m.to_3x3())[i].length for n,m in base.items() for i in range(3))
                assert err<.001 and axiserr<.00001,(frame,err,axiserr)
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
                if lift:
                    row[side+' leg_gap_mm']=1000*min(trees[side+' leg'].find_nearest(v)[-1] for v in ps[side+' hand'])
            if lift:
                row.update(socket_error_mm=err,socket_basis_error=axiserr)
            rows.append(row)
        keys=sorted(set(rows[0])-{'frame'})
        controls={k:[min(r[k] for r in rows),max(r[k] for r in rows)] for k in keys}
        assert min(r['floor_mm'] for r in rows if isinstance(r['frame'],int))>-.01
        for side in ('Left','Right'):
            assert controls[side+' wrist_origin_error_mm'][1]<.001
            assert controls[side+' pivot_transverse_midpoint_mm'][1]<.1
        data={'frames':len(rows),'contact':{k:v for k,v in record.items() if v['overlap_frames']}}
        if lift:
            integer={r['frame']:r for r in rows if isinstance(r['frame'],int)}
            assert len(integer)==65
            span=max(abs(integer[i]['grip_span_mm']-542.084) for i in range(24,65))
            height=integer[56]['grip_height_mm']-integer[24]['grip_height_mm']
            assert span<.001 and height>610
            data.update(max_rail_span_error_mm=round(span,6),rise_mm=round(height,5),
                controls={k:[round(v,8) for v in val] for k,val in controls.items()})
        result[action.name]=data
    assert len(result)==5 and sum(c['frames'] for c in result.values())==329
    return result

def verify(tier):
    path=ROOT/('rigged/V113.glb' if tier=='10m' else f'lod/{tier}/V113.glb')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    reference=json.loads((ROOT/'lod/evidence/V113-motion.json').read_text())[tier]
    assert digest==reference['sha256']
    before=probe(tier,path,False)
    after=probe(tier,path,True)
    lift='action_V113_rail_lift'
    assert after[lift]['controls']['floor_mm']==before[lift]['controls']['floor_mm']
    for name in before:
        for pair,contact in reference['clips'][name]['contact'].items():
            actual=before[name]['contact'].get(pair,{'overlap_frames':[]})
            assert [i for i in actual['overlap_frames'] if isinstance(i,int)]==contact['overlap_frames']
        assert not after[name]['contact'],(tier,name,after[name]['contact'])
    for side in ('Left','Right'):
        for part in ('cuff','hand','wrist pivot'):
            key=side+' '+part+'_case_gap_mm'
            assert after[lift]['controls'][key][0]>=before[lift]['controls'][key][0]-.001
    return dict(sha256=digest,pairs=['/'.join(p) for p in PAIRS],baseline=before,preview=after)

for tier in args[2:] or ['10m','40m','120m']:
    data=verify(tier)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/('V113-'+tier+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('PASS',tier,len(PAIRS),'pairs on 329 poses per variant')
