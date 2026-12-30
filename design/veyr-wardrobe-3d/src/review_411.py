"""Re-import all three The Pass Guard LODs, capture deformed poses and compare projected silhouettes."""
from pathlib import Path
import math,sys,json,hashlib
import bpy
import numpy as np
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths={'10m':ROOT/'rigged/411.glb','40m':ROOT/'lod/40m/411.glb','120m':ROOT/'lod/120m/411.glb'}
out=ROOT/'lod/evidence';out.mkdir(exist_ok=True,parents=True)
def mask(points,triangles,dist):
    # Orthogonal approximation at the eye-level 1080p camera with 37 degree vertical FOV.
    scale=1080/(2*dist*math.tan(math.radians(37/2)))
    w=math.ceil(4.4*scale);h=math.ceil(2.3*scale)
    result=np.zeros((h,w),bool)
    pts=np.asarray([[p.x*scale+w/2,p.z*scale+.12*scale] for p in points])
    all_pts=pts[np.asarray(triangles)]
    lows=np.maximum(np.ceil(all_pts.min(axis=1)-.5).astype(int),0)
    highs=np.minimum(np.floor(all_pts.max(axis=1)-.5).astype(int),[w-1,h-1])
    for i in np.flatnonzero((highs>=lows).all(axis=1)):
        p=all_pts[i];low=lows[i];high=highs[i]
        X,Y=np.meshgrid(np.arange(low[0],high[0]+1)+.5,np.arange(low[1],high[1]+1)+.5)
        ab=p[1]-p[0];bc=p[2]-p[1];ca=p[0]-p[2]
        ax=ab[0]*(Y-p[0,1])-ab[1]*(X-p[0,0])
        bx=bc[0]*(Y-p[1,1])-bc[1]*(X-p[1,0])
        cx=ca[0]*(Y-p[2,1])-ca[1]*(X-p[2,0])
        result[low[1]:high[1]+1,low[0]:high[0]+1]|=((ax>=0)&(bx>=0)&(cx>=0))|((ax<=0)&(bx<=0)&(cx<=0))
    return result


def review():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    records={};pictures=[];masks={}
    # One sampled position from every clip and two additional seated bench action frames,
    # including front, back and both sides of the actual skinned meshes.
    samples=[('idle-loop',18),('walk-loop',15),('run-loop',7),('turn',15),
             ('action_411_bench',24),('action_411_bench',40),('action_411_bench',56)]
    sheet=[('idle-loop',18,0),('idle-loop',18,90),('idle-loop',18,180),('idle-loop',18,270),('action_411_bench',56,0),('action_411_bench',56,180),('action_411_bench',56,90)]
    for i,(label,path) in enumerate(paths.items()):
        before=set(bpy.context.scene.objects);acts=set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(path))
        figs=set(bpy.context.scene.objects)-before
        rig,=[o for o in figs if o.type=='ARMATURE']
        objects=[o for o in figs if o.type=='MESH' and o.find_armature()==rig]
        actions={a.name.split('.')[0]:a for a in set(bpy.data.actions)-acts}
        for track in rig.animation_data.nla_tracks:track.mute=True
        records[label]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'poses':{}}
        for clip,frame in samples:
            a=actions[clip];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
            bpy.context.scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            for angle in (0,90,180,270):
                key=f'{clip}@{frame}:{angle}'
                points=[];tris=[]
                rot=Matrix.Rotation(math.radians(angle),4,'Z')
                for ob in objects:
                    ev=ob.evaluated_get(graph);n=len(points)
                    matrix=rot@ev.matrix_world
                    points.extend(matrix@v.co for v in ev.data.vertices)
                    tris.extend(tuple(n+k for k in f.vertices) for f in ev.data.loop_triangles)
                    if (clip,frame,angle) in sheet:
                        j=sheet.index((clip,frame,angle))
                        mesh=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
                        copy=bpy.data.objects.new('LOD display',mesh)
                        bpy.context.scene.collection.objects.link(copy)
                        copy.matrix_world=Matrix.Translation(((i-1)*2.12,0,(6-j)*1.95))@matrix
                        pictures.append(copy)
                bounds=[[round(fn(p[k] for p in points),6) for k in (0,1,2)] for fn in (min,max)]
                records[label]['poses'][key]={'bounds_m':bounds,'triangles':len(tris),'frame':frame,'yaw_deg':angle,'fov_deg':37}
                for d in (40,120):
                    masks[label,key,d]=mask(points,tris,d)
        for o in figs:bpy.data.objects.remove(o,do_unlink=True)
    for label in ('40m','120m'):
        scores=[]
        for key,info in records[label]['poses'].items():
            info['silhouette_iou']={}
            for d in (40,120):
                a=masks['10m',key,d];b=masks[label,key,d]
                r=round(float((a&b).sum()/(a|b).sum()),5)
                info['silhouette_iou'][f'{d}m']=r
                if f'{d}m'==label:scores.append(r)
        records[label]['intended_distance_iou_min']=min(scores)
        records[label]['intended_distance_iou_mean']=sum(scores)/len(scores)
    (out/'411-silhouettes.json').write_text(json.dumps(records,indent=2)+'\n')
    print('SILHOUETTES', {k:(v.get('intended_distance_iou_min'),v.get('intended_distance_iou_mean')) for k,v in records.items()},flush=True)
    scene=bpy.context.scene
    # Reproduce the original 970×780×434 mm test bench in each of the three seated views.
    from form import _material
    for i in range(3):
        for j,degrees in ((4,0),(5,180),(6,90)):
            tr=Matrix.Translation(((i-1)*2.12,0,(6-j)*1.95))@Matrix.Rotation(math.radians(degrees),4,'Z')
            bpy.ops.mesh.primitive_cube_add(size=1,location=tr@Vector((0,.125+.78/2,.434/2)))
            block=bpy.context.object;block.rotation_euler.z=math.radians(degrees);block.scale=(.97,.78,.434)
            block.data.materials.append(_material('8f8683'))
    setup(1600,3200,14.4,6.65,0,8)
    scene.cycles.max_bounces=2
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=93
    render(out/'411-silhouettes.jpg')

if __name__=='__main__':review()
