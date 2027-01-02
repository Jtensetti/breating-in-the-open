"""Actual re-imported pose/section contact checks for the V106 Thermal Camera.
Actual exported-animation named clearances and measured optical ring alignment. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/V106-motion.json'
from bird_women import UNIT,TOES
from v106 import LENS,BORE
FANS=['fan '+str(i) for i in range(5)]
TAIL=['Tail fan '+str(i) for i in (-1,0,1)]
LOWER='Joined legs and scaled ankles'
PAIRS=[('Left '+tip,'Right '+tip) for tip in TOES]+[(name,LOWER) for name in FANS+TAIL]+[(wing,tail) for wing in FANS for tail in TAIL]+[('Thermal camera','Bill'),('Thermal camera','Plum storm collar'),('Bill','Plum storm collar'),('Swept copper crest','Plum storm collar'),('Thermal camera','Throat and head'),('cargo pocket','Hip harness'),('ankle armour','toe'),('ankle armour','hallux')]+[(fan,garment) for fan in FANS for garment in ('cargo pocket','Hip harness')]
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
    def circle(key,center,normal,radii):
        unique={}
        for i,p in enumerate(rest[key]):
            v=p/UNIT[0]-center
            if abs(v.dot(normal))>.4 or not radii[0]<=v.length<=radii[1]:continue
            unique[tuple(round(x,3) for x in v)]=i
        assert len(unique)>=6,(tier,key,center,len(unique))
        return list(unique.values())
    bill=[circle('Bill',Vector((0,-38,819)),Vector((0,1,0)),(15,20)),circle('Bill',Vector((0,-72,807)),Vector((0,1,0)),(12,15))]
    camera=[circle('Thermal camera',LENS+t*BORE,BORE,(r-.5,r+.5)) for t,r in ((1,16),(33,12))]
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
            def axis_between(key,rings):
                a,b=[sum((ps[key][i] for i in ids),Vector())/len(ids) for ids in rings]
                return (b-a).normalized()
            axis=axis_between('Thermal camera',camera);ridge=axis_between('Bill',bill)
            head=rig.pose.bones['head'];tr=rig.matrix_world@head.matrix@head.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            mount=(rig.matrix_world@rig.pose.bones['camera'].head-tr@(LENS*UNIT[0])).length*1000
            wings=[p for k in FANS for p in ps[k]];tails=[p for k in TAIL for p in ps[k]]
            row={'frame':frame,'floor_mm':1000*floor,'bore_deg':math.degrees(math.atan2(axis.cross(ridge).length,axis.dot(ridge))),'scan_yaw_deg':math.degrees(math.atan2(axis.x,-axis.y)), 'mount_mm':mount,'wing_span_mm':1000*(max(v.x for v in wings)-min(v.x for v in wings)),'tail_span_mm':1000*(max(v.x for v in tails)-min(v.x for v in tails))}
            lens_center=sum((ps['Thermal camera'][i] for i in camera[1]),Vector())/len(camera[1]);origin=lens_center+axis*.005
            row['optical_ray_clear']=int(all(trees[key].ray_cast(origin,axis,.40)[0] is None for key in ('Bill','Plum storm collar','Throat and head','Swept copper crest')))
            # Measure actual camera to beak/collar nearest posed geometry from the full BVH.
            for key in ('Bill','Plum storm collar'):
                row['Camera/'+key+'_gap_mm']=1000*min(trees[key].find_nearest(v)[-1] for v in ps['Thermal camera'])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'actual camera/bill ring axis, camera head mounting, flight and tail span, and plate-specific named BVH pairs; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/V106.glb' if tier=='10m' else f'lod/{tier}/V106.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    # All actual named intersection results are retained.
    OUT.write_text(json.dumps(records,indent=2)+'\n')
