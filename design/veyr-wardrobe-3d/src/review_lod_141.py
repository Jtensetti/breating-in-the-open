"""Re-import all three 141 LODs, capture deformed poses and compare projected silhouettes."""
from pathlib import Path
import math,sys,json,hashlib
import bpy
import numpy as np
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths={'10m':ROOT/'rigged/141.glb','40m':ROOT/'lod/40m/141.glb','120m':ROOT/'lod/120m/141.glb'}
out=ROOT/'lod/evidence';out.mkdir(exist_ok=True,parents=True)

def mask(points,triangles,dist):
    # Orthogonal approximation at the eye-level 1080p camera with 37 degree vertical FOV.
    scale=1080/(2*dist*math.tan(math.radians(37/2)))
    w=math.ceil(2.4*scale);h=math.ceil(2.3*scale)
    result=np.zeros((h,w),bool)
    pts=np.asarray([[p.x*scale+w/2,p.z*scale+.12*scale] for p in points])
    for tri in triangles:
        p=pts[list(tri)]
        low=np.maximum(np.floor(p.min(axis=0)).astype(int),0)
        high=np.minimum(np.ceil(p.max(axis=0)).astype(int),[w-1,h-1])
        if (high<low).any():continue
        X,Y=np.meshgrid(np.arange(low[0],high[0]+1)+.5,np.arange(low[1],high[1]+1)+.5)
        ab=p[1]-p[0];bc=p[2]-p[1];ca=p[0]-p[2]
        ax=ab[0]*(Y-p[0,1])-ab[1]*(X-p[0,0])
        bx=bc[0]*(Y-p[1,1])-bc[1]*(X-p[1,0])
        cx=ca[0]*(Y-p[2,1])-ca[1]*(X-p[2,0])
        result[low[1]:high[1]+1,low[0]:high[0]+1]|=((ax>=0)&(bx>=0)&(cx>=0))|((ax<=0)&(bx<=0)&(cx<=0))
    return result

def cutter_probe(rig,objects,action,tier):
    # Re-imported sampled mechanical tests on the tool and two major cloth
    # panels. Consolidated assets identify subsets by accepted section
    # colours and original weights. This is not a continuous collision test.
    from mathutils.bvhtree import BVHTree
    for b in rig.pose.bones:b.matrix_basis.identity()
    rig.animation_data.action=None
    bpy.context.view_layer.update()
    selected={k:{} for k in ('sickle','wrap','mantle','waist')}
    for ob in objects:
        if tier=='10m':
            n={'Reed sickle':'sickle','Wading wrap':'wrap','Indigo mantle':'mantle','Saffron waist':'waist'}.get(ob.name)
            if n:selected[n][ob]=[tuple(f.vertices) for f in ob.data.loop_triangles]
        else:
            attr=ob.data.color_attributes.get('Color')
            if attr is None:continue
            groups={g.index:g.name for g in ob.vertex_groups}
            for f in ob.data.loop_triangles:
                p=sum((ob.matrix_world@ob.data.vertices[j].co for j in f.vertices),Vector())/3
                q=sum((Vector(attr.data[l].color[:3]) for l in f.loops),Vector())/3
                w={}
                for j in f.vertices:
                    for g in ob.data.vertices[j].groups:w[groups[g.group]]=w.get(groups[g.group],0)+g.weight/3
                n=None
                if w.get('sickle',0)>.99:n='sickle'
                elif q.x<.065 and q.y<.065 and .065<q.z<.14:n='mantle'
                elif .16<p.z<1.064 and q.x>.55 and q.y>.47 and q.z>.28:n='wrap'
                elif .925<p.z<1.19 and q.x>.6 and .12<q.y<.43 and q.z<.045 and w.get('hips',0)>.99:n='waist'
                if n:selected[n].setdefault(ob,[]).append(tuple(f.vertices))
    assert all(selected.values()),{k:len(v) for k,v in selected.items()}
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    starts={};measures=[];first_haft=None;last=round(action.frame_range[1])
    for frame in range(last+1):
        bpy.context.scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        def joint(n):return rig.matrix_world@rig.pose.bones[n].matrix
        def chunk(name,bone=None):
            p=[];f=[]
            for ob,tris in selected[name].items():
                ev=ob.evaluated_get(graph);n=len(p)
                p.extend(ev.matrix_world@v.co for v in ev.data.vertices);f.extend(tuple(n+i for i in t) for t in tris)
            indices=sorted({j for tri in f for j in tri})
            if bone:
                inv=joint(bone).inverted()
                local=[inv@p[j] for j in indices]
                if name not in starts:starts[name]=local
                drift=max((a-b).length*1000 for a,b in zip(local,starts[name]))
            else:drift=None
            return BVHTree.FromPolygons(p,f,all_triangles=True),[p[j] for j in indices],drift
        blade,points,blade_drift=chunk('sickle','sickle')
        _,_,waist_drift=chunk('waist','hips')
        rec={'frame':frame,'sickle_local_max_drift_mm':round(blade_drift,5),'waist_local_max_drift_mm':round(waist_drift,5)}
        for part in ('mantle','wrap'):
            tree,_,_=chunk(part)
            rec[part+'_overlap_triangle_pairs']=len(blade.overlap(tree))
            rec[part+'_nearest_tool_vertex_mm']=round(1000*min(tree.find_nearest(p)[-1] for p in points),4)
        hand=joint('hand.R').translation;shoulder=joint('upper_arm.R').translation
        haft=joint('sickle').translation
        rec['wrist_to_shoulder_z_mm']=round((hand.z-shoulder.z)*1000,4)
        rec['haft_x_mm']=round(haft.x*1000,4)
        measures.append(rec)
    return {'samples':len(measures),'selection':'exact named close sections' if tier=='10m' else
            'sickle-rigid vertices, indigo main mantle, linen wrap and gold hip-rigid waist colour/weight subsets',
            'triangles':{k:sum(len(v) for v in d.values()) for k,d in selected.items()},'frames':measures,
            'sickle_local_max_drift_mm':max(r['sickle_local_max_drift_mm'] for r in measures),
            'waist_local_max_drift_mm':max(r['waist_local_max_drift_mm'] for r in measures),
            'wrist_to_shoulder_max_abs_mm_frames20_46':max(abs(r['wrist_to_shoulder_z_mm']) for r in measures[20:47]),
            'haft_x_span_mm':round(max(r['haft_x_mm'] for r in measures)-min(r['haft_x_mm'] for r in measures),4),
            'minimum_tool_vertex_gap_mantle_mm':min(r['mantle_nearest_tool_vertex_mm'] for r in measures),
            'minimum_tool_vertex_gap_wrap_mm':min(r['wrap_nearest_tool_vertex_mm'] for r in measures),
            'overlap_frames_mantle':sum(r['mantle_overlap_triangle_pairs']>0 for r in measures),
            'overlap_frames_wrap':sum(r['wrap_overlap_triangle_pairs']>0 for r in measures)}

def review():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    records={};pictures=[];masks={}
    for i,(label,path) in enumerate(paths.items()):
        before=set(bpy.context.scene.objects);acts=set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(path))
        figs=set(bpy.context.scene.objects)-before
        rig,=[o for o in figs if o.type=='ARMATURE']
        objects=[o for o in figs if o.type=='MESH' and o.find_armature()==rig]
        actions={a.name.split('.')[0]:a for a in set(bpy.data.actions)-acts}
        for track in rig.animation_data.nla_tracks:track.mute=True
        records[label]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'poses':{},'cutter_probe':cutter_probe(rig,objects,actions['action_141_reap'],label)}
        for j,(clip,frame,angle) in enumerate([('idle-loop',18,0),('idle-loop',18,90),('idle-loop',18,180),('action_141_reap',32,0),('action_141_reap',32,90),('action_141_reap',32,180)]):
            key=f'{clip} f{frame} yaw{angle}'
            a=actions[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
            bpy.context.scene.render.fps=30
            bpy.context.scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            points=[];tris=[]
            rot=Matrix.Rotation(math.radians(angle),4,'Z')
            for ob in objects:
                ev=ob.evaluated_get(graph);n=len(points)
                matrix=rot@ev.matrix_world
                points.extend(matrix@v.co for v in ev.data.vertices)
                tris.extend(tuple(n+k for k in f.vertices) for f in ev.data.loop_triangles)
                # Same-scale enlarged front and action profile side by side.
                mesh=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
                copy=bpy.data.objects.new('LOD display',mesh)
                bpy.context.scene.collection.objects.link(copy)
                copy.matrix_world=Matrix.Translation(((j*3+i-8.5)*1.48,0,0))@matrix
                pictures.append(copy)
            bounds=[[round(fn(p[k] for p in points),6) for k in (0,1,2)] for fn in (min,max)]
            records[label]['poses'][key]={'bounds_m':bounds,'triangles':len(tris),'frame':frame,'yaw_deg':angle,'fov_deg':37}
            for d in (10,40,120):
                masks[label,key,d]=mask(points,tris,d)
        for o in figs:bpy.data.objects.remove(o,do_unlink=True)
    for label in ('40m','120m'):
        for clip,info in records[label]['poses'].items():
            info['silhouette_iou']={}
            for d in (10,40,120):
                a=masks['10m',clip,d];b=masks[label,clip,d]
                info['silhouette_iou'][f'{d}m']=round(float((a&b).sum()/(a|b).sum()),5)
    (out/'141-silhouettes.json').write_text(json.dumps(records,indent=2)+'\n')
    print('SILHOUETTES',json.dumps(records),flush=True)
    scene=bpy.context.scene
    setup(5300,480,26.8,.89,.045,8)
    scene.cycles.max_bounces=2
    render(out/'141-silhouettes.png')

if __name__=='__main__':review()
