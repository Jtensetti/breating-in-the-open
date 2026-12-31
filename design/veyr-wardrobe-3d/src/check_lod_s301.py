"""Actual re-imported pose/section contact checks for the S301 Blue Dyer.
Union of static and exported-animation named clearances, bell swing, rosette attachment and profile visibility. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/S301-motion.json'
PAIRS=[('Left bell','Right bell'),('Left bell','Rosette'),('Right bell','Rosette'),('Left bell','Slit skirt'),('Right bell','Slit skirt'),('Left bell','Left hand'),('Right bell','Right hand'),('Braided hair','Striped sash'),('Silk brush','Striped sash'),('Sash tails','Left hand'),('Sash tails','Right hand'),('Slit skirt','Left leg'),('Slit skirt','Right leg')]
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
            # Rosette is attached to hips in the accepted rig; measure actual world-space deformation against that transform.
            hips=rig.pose.bones['hips'];tr=rig.matrix_world@hips.matrix@hips.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            rosette_drift=max(1000*(tr@a-b).length for a,b in zip(rest['Rosette'],ps['Rosette']))
            row={'frame':frame,'floor_mm':1000*floor,'rosette_mount_drift_mm':rosette_drift,
                 'rosette_lateral_offset_mm':1000*((sum(ps['Rosette'],Vector())/len(ps['Rosette']))-pos('hips')).x,
                 'bell_span_mm':1000*(max(p.x for p in ps['Left bell'])-min(p.x for p in ps['Right bell'])),
                 'left_bell_angle_deg':math.degrees(rig.pose.bones['bell.L'].matrix_basis.to_quaternion().angle),
                 'right_bell_angle_deg':math.degrees(rig.pose.bones['bell.R'].matrix_basis.to_quaternion().angle)}
            if action.name=='action_S301_bell_swing' and frame%6==0:
                gg=[];tt=[]
                for ob in parts:
                    ev=ob.evaluated_get(graph);off=len(gg);gg.extend(ev.matrix_world@v.co for v in ev.data.vertices)
                    tt.extend(tuple(off+i for i in t.vertices) for t in ev.data.loop_triangles)
                body=BVHTree.FromPolygons(gg,tt,all_triangles=True)
                for label,origin in [('left_profile',Vector((3.5,0,1.08))),('right_profile',Vector((-3.5,0,1.08)))]:
                    vv=ps['Rosette'];nn=0
                    for tri in fs['Rosette']:
                        target=sum((vv[i] for i in tri),Vector())/3
                        ray=target-origin;hit=body.ray_cast(origin,ray.normalized(),ray.length-.002)
                        nn+=int(hit[0] is None)
                    row[label+'_rosette_visible_fraction']=nn/len(fs['Rosette'])
            rows.append(row)
        keys=[k for k in set().union(*(r.keys() for r in rows)) if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows if k in r),5),round(max(r[k] for r in rows if k in r),5)] for k in keys}}
        if action.name=='action_S301_bell_swing':clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'scope':'named clearances through actual exported clips; rosette/hips mount drift, bell angles, skirt/limb clearances and profile rosette centroid-ray visibility; not a live solver'}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/S301.glb' if tier=='10m' else f'lod/{tier}/S301.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    # All measured contact results are retained; report baseline and tier-by-tier, not a continuous cloth solver.
    OUT.write_text(json.dumps(records,indent=2)+'\n')
