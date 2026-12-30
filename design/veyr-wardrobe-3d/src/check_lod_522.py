"""Actual re-imported pose/section contact checks for the 522 Stallion Handler.
Union of named static and animation clearances, bilateral reins reach, cropped hem, seat and elevated rear flower visibility. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/522-motion.json'
PAIRS=list(dict.fromkeys([(p,q) for p in ('Cropped jacket','Jacket hem and collar','saddle flower') for q in ('Leather belt','Palmette buckle')]+[('hand','Leather belt'),('hand','laced breeches'),('ram horn','Jacket hem and collar'),('ram horn','sleeve'),('ram horn','vine cuff'),('hand','Cropped jacket'),('Left hand','Right hand')]))
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left saddle flower','Right saddle flower','Riding breeches seat'}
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
            left,right=pos('GripL'),pos('GripR');hem=min(p.z for k in ('Cropped jacket','Jacket hem and collar') for p in ps[k]);belt=max(p.z for p in ps['Leather belt'])
            seat=min(p.z for p in ps['Riding breeches seat'])-max(pos('shin.R').z,pos('shin.L').z)
            flower_span=(sum(ps['Left saddle flower'],Vector())/len(ps['Left saddle flower'])-sum(ps['Right saddle flower'],Vector())/len(ps['Right saddle flower'])).length
            row={'frame':frame,'floor_mm':1000*floor,'jacket_above_belt_mm':1000*(hem-belt),'seat_above_knees_mm':1000*seat,'both_grips_forward_mm':1000*min(-left.y,-right.y),'grip_span_mm':1000*(left-right).length,'grip_height_mm':500*(left.z+right.z),'flower_span_mm':1000*flower_span}
            # Geometric visibility proxy from the elevated rear viewing direction.
            # Cast rays outward from triangle interior centroids; count projected
            # area only when another surface does not block the camera ray.
            if action.name=='action_522_reins' and frame in (0,16,24,32,40,48,64):
                direction=Vector((0,math.cos(math.radians(26)),math.sin(math.radians(26))))
                allp=[];alltri=[]
                for ob in parts:
                    ev=ob.evaluated_get(graph);start=len(allp);allp.extend(ev.matrix_world@v.co for v in ev.data.vertices);alltri.extend(tuple(start+i for i in t.vertices) for t in ev.data.loop_triangles)
                tree=BVHTree.FromPolygons(allp,alltri,all_triangles=True)
                for n in ('Left saddle flower','Right saddle flower'):
                    projected=visible=0.;samples=0
                    for t in fs[n]:
                        a,b,c=(ps[n][i] for i in t);area=abs((b-a).cross(c-a).dot(direction))*.5
                        if area<1e-10:continue
                        projected+=area;samples+=1;origin=(a+b+c)/3
                        hit=tree.ray_cast(origin+direction*.0006,direction,4.)[0]
                        if hit is None:visible+=area
                    row[n+'_visible_projected_mm2']=round(visible*1e6,4);row[n+'_visibility_ratio']=round(visible/max(projected,1e-10),5)
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame' and 'visibility' not in k and 'visible_projected' not in k]
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_522_reins':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'visibility_method':'centroid camera ray test over projected triangles, 26-degree elevated rear, seven actual rein-action poses; not a texture/colour coverage or horse occlusion test'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/522.glb' if tier=='10m' else f'lod/{tier}/522.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
