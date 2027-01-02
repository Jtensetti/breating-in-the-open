"""Re-import all three 123 LODs, capture deformed poses and compare projected silhouettes."""
from pathlib import Path
import math,sys,json,hashlib
import bpy
import numpy as np
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths={'10m':ROOT/'rigged/123.glb','40m':ROOT/'lod/40m/123.glb','120m':ROOT/'lod/120m/123.glb'}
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

def pommel_gauge(rig,objects,action,tier):
    # Reuse the production seat-marker gauge. No actual mount is claimed.
    # Consolidated tiers cannot expose the old mesh name. Use gold faces in
    # the exact close fastener zone; may include neighbouring gold placket,
    # making the subset a conservative closure-zone measurement.
    from mathutils.bvhtree import BVHTree
    for b in rig.pose.bones:b.matrix_basis.identity()
    rig.animation_data.action=None
    bpy.context.view_layer.update()
    selected={}
    for ob in objects:
        if tier=='10m':
            if ob.name!='Loop fastenings':continue
            selected[ob]=[tuple(f.vertices) for f in ob.data.loop_triangles]
        else:
            attr=ob.data.color_attributes.get('Color')
            if attr is None:continue
            tris=[]
            for f in ob.data.loop_triangles:
                p=sum((ob.matrix_world@ob.data.vertices[j].co for j in f.vertices),Vector())/3
                if not (abs(p.x)<.098 and -.150<p.y<-.082 and .770<p.z<.990):continue
                q=sum((Vector(attr.data[l].color[:3]) for l in f.loops),Vector())/3
                if q.x>.5 and q.y>.23 and q.z<.19:tris.append(tuple(f.vertices))
            if tris:selected[ob]=tris
    assert selected,tier
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    gaps=[]
    for frame in range(round(action.frame_range[1])+1):
        bpy.context.scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        center=rig.matrix_world@rig.pose.bones['Seat'].head+Vector((0,-.220,.170))
        best=float('inf')
        for ob,tris in selected.items():
            ev=ob.evaluated_get(graph)
            coords=[ev.matrix_world@v.co for v in ev.data.vertices]
            tree=BVHTree.FromPolygons(coords,tris,all_triangles=True)
            best=min(best,tree.find_nearest(center)[-1]-.035)
        gaps.append(round(best*1000,4))
    return {'samples':len(gaps),'radius_mm':35,'selection':
            'exact loop section' if tier=='10m' else 'conservative gold closure-zone surface subset',
            'triangles':sum(len(f) for f in selected.values()),'margin_mm_per_frame':gaps,
            'min_margin_mm':min(gaps),'max_margin_mm':max(gaps),'negative_samples':sum(x<0 for x in gaps)}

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
        records[label]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'poses':{},'pommel_gauge':pommel_gauge(rig,objects,actions['action_123_lean'],label)}
        for j,(clip,frame,angle) in enumerate([('idle-loop',18,0),('idle-loop',18,90),('idle-loop',18,180),('action_123_lean',32,0),('action_123_lean',32,90),('action_123_lean',32,180)]):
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
                copy.matrix_world=Matrix.Translation(((j*3+i-8.5)*.95,0,0))@matrix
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
    (out/'123-silhouettes.json').write_text(json.dumps(records,indent=2)+'\n')
    print('SILHOUETTES',json.dumps(records),flush=True)
    scene=bpy.context.scene
    setup(4800,460,17.4,.65,.045,8)
    scene.cycles.max_bounces=2
    render(out/'123-silhouettes.png')

if __name__=='__main__':review()
