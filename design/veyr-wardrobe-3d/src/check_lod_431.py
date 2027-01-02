"""Actual re-imported pose/section contact checks for the 431 Harvest Dancer.
All fifteen reference pairs plus fold and ankle travel through the lateral lunge.
Raised hood is the selected original resting state. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/431-motion.json'
PAIRS=[('Right dance slipper','Left dance slipper'),('Pearl mask with raised brow','Saffron neck wrap'),
 ('Pearl mask with raised brow','Raised hood'),('Long striped underskirt','leg'),
 ('Long striped underskirt','dance slipper'),('Long striped underskirt','Crossed and lifted overskirt'),
 ('Long striped underskirt','speckled wrist and hand'),('Crossed and lifted overskirt','leg'),
 ('Crossed and lifted overskirt','speckled wrist and hand'),('Hip knot and fringed ends','leg'),
 ('Hip knot and fringed ends','Crossed and lifted overskirt'),('Hip knot and fringed ends','speckled wrist and hand'),
 ('Hip knot and fringed ends','brocade cuff'),('Broad folded side sash','speckled wrist and hand'),('Jacket back flower','linen sleeve')]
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
    names=['Long striped underskirt','Crossed and lifted overskirt']
    landmark=Vector((.15,-.2,.51));indices={n:min(range(len(rest[n])),key=lambda i:(rest[n][i]-landmark).length) for n in names}
    anchor={}
    for n in names:
        tree=BVHTree.FromPolygons(rest[n],resttris[n],all_triangles=True)
        point,normal,index,distance=tree.find_nearest(landmark)
        ids=resttris[n][index];original=[rest[n][i] for i in ids]
        anchor[n]=(point,ids,original,distance)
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
            def gap(a,b):
                return 1000*min(min(trees[b].find_nearest(p)[-1] for p in ps[a]),min(trees[a].find_nearest(p)[-1] for p in ps[b]))
            mapped={n:barycentric_transform(anchor[n][0],*anchor[n][2],*[ps[n][i] for i in anchor[n][1]]) for n in names}
            row={'frame':frame,'floor_mm':round(1000*floor,5),
                'hip_z_m':pos('hips').z,
                'ankle_span_mm':1000*(pos('foot.L').x-pos('foot.R').x),
                'wrap_gap_mm':1000*min(trees[names[0]].find_nearest(p)[-1] for p in ps[names[1]]),
                'fold_landmark_span_mm':1000*(ps[names[0]][indices[names[0]]]-ps[names[1]][indices[names[1]]]).length,
                'surface_landmark_span_mm':1000*(mapped[names[0]]-mapped[names[1]]).length,
                'mask_hood_gap_mm':gap('Pearl mask with raised brow','Raised hood'),
                'left_sole_mm':1000*min(v.z for v in ps['Left dance slipper']),
                'right_sole_mm':1000*min(v.z for v in ps['Right dance slipper'])}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_431_lunge':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,'rest_landmark_distance_mm':{n:1000*anchor[n][3] for n in names},
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/431.glb' if tier=='10m' else f'lod/{tier}/431.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
