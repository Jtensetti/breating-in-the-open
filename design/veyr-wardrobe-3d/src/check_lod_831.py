"""Actual re-imported pose/section contact checks for the 831 Hearthbound baker.
Union of static and exported-animation named clearances, sleeve and cuff height above moving palm-plane proxy. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/831-motion.json'
PAIRS=[('Left rounded ear','Blue kerchief'),('Right rounded ear','Blue kerchief'),('rounded ear','Gold flowers'),('rounded ear','Nape knot'),('gathered cuff','Striped apron'),('paw','Striped apron'),('baker sleeve','Striped apron')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left paw','Right paw','Left baker sleeve','Right baker sleeve','Left gathered cuff','Right gathered cuff'}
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
            for side,suffix in [('Left','.L'),('Right','.R')]:
                # Actual lowest paw sets the proxy worktop (no table asset).
                hand=ps[side+' paw']; sleeve=ps[side+' baker sleeve']; cuff=ps[side+' gathered cuff']
                plane=min(v.z for v in hand)
                row[side+'_palm_height_mm']=1000*plane
                row[side+'_sleeve_plane_gap_mm']=1000*(min(v.z for v in sleeve)-plane)
                row[side+'_cuff_plane_gap_mm']=1000*(min(v.z for v in cuff)-plane)
            for b in rig.pose.bones:
                if 'gather' in b.name.lower():row[b.name+'_travel_mm']=1000*b.matrix_basis.translation.length
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; sleeve and cuff height above moving palm-plane proxy; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/831.glb' if tier=='10m' else f'lod/{tier}/831.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    for tier in records:
        for clip,result in records[tier]['clips'].items():
            for pair,contact in result['contact'].items():assert not contact['overlap_frames'],(tier,clip,pair)
        samples=records[tier]['clips']['action_831_press']['frame_samples']
        for hand in ('Left','Right'):
            assert samples[32][hand+'_sleeve_plane_gap_mm']>0,(tier,hand)
        assert max(samples[32][k]for k in samples[32]if 'gather.' in k)>29,(tier,'gathers')
    # The infinite palm-plane proxy does not represent a finite worktop collider.
    OUT.write_text(json.dumps(records,indent=2)+'\n')
