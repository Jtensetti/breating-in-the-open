"""Actual re-imported pose/section contact checks for 812 Skeld Watch spruce guide.
Map-pocket contact and four shoulder-to-hem runoff trajectories. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
OUT=ROOT/'lod/evidence/812-motion.json'
from check_bear_actions import CLOTH
from lod_812 import cape_point
PAIRS=CLOTH['812']
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'welted boot','paw','Hemp rope coil','layered sleeve','Short brush'}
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
    # Four shoulder-to-hem trajectories. Independently sample every surface
    # at corresponding retained ring landmarks; evaluate each posed trip.
    cp=rest['Waxed cape and rain points'];paths=[]
    for side in (-1,1):
        for rear in (False,True):
            ids=[]
            for ri,angle in ((8,2),(6,2),(4,1),(2,1 if rear else 0),(0,1 if rear else 0)):
                a=math.pi*angle/8
                a=(math.pi-a if rear else a)*side
                target=Vector(cape_point(ri,a))*2.168/900
                j=min(range(len(cp)),key=lambda j:(cp[j]-target).length)
                assert (cp[j]-target).length<.035,(tier,(cp[j]-target).length)
                ids.append(j)
            paths.append(ids)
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
            row['left_boot_lift_mm']=1000*pos('foot.L').z
            row['left_knee_height_mm']=1000*pos('shin.L').z
            cloth=ps['Waxed cape and rain points'];cases=trees['map case']
            row['smallest_downhill_step_mm']=1000*min(cloth[i].z-cloth[j].z for track in paths for i,j in zip(track,track[1:]))
            row['drip_hits']=sum(cases.ray_cast(cloth[path[-1]],Vector((0,0,-1)),cloth[path[-1]].z)[0] is not None for path in paths)
            row['cape_case_gap_mm']=1000*min(cases.find_nearest(p)[3] for p in cloth)
            row['paw_case_overlap_pairs']=len(trees['paw'].overlap(cases))
            row['rope_sleeve_overlap_pairs']=len(trees['Hemp rope coil'].overlap(trees['layered sleeve']))
            row['tail_cape_overlap_pairs']=len(trees['Short brush'].overlap(trees['Waxed cape and rain points']))
            row['head_forward_mm']=1000*pos('head').y
            row['head_height_mm']=1000*pos('head').z
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name.startswith('action_'):clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; sole grounding, runoff and secondary grazing contact diagnostics; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/812.glb' if tier=='10m' else f'lod/{tier}/812.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
