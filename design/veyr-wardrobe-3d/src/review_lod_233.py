"""Re-import all three 233 LODs, capture deformed poses and compare projected silhouettes."""
from pathlib import Path
import math,sys,json,hashlib
import bpy
import numpy as np
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths={'10m':ROOT/'rigged/233.glb','40m':ROOT/'lod/40m/233.glb','120m':ROOT/'lod/120m/233.glb'}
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
        records[label]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'poses':{}}
        for j,(clip,frame,angle) in enumerate([('idle-loop',18,0),('idle-loop',18,90),('idle-loop',18,180),('action_233_thread',32,0),('action_233_thread',46,180),('action_233_thread',46,90)]):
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
                copy.matrix_world=Matrix.Translation(((i-1)*.92,0,(5-j)*1.01))@matrix
                pictures.append(copy)
            bounds=[[round(fn(p[k] for p in points),6) for k in (0,1,2)] for fn in (min,max)]
            records[label]['poses'][f'{clip}:{frame}:{angle}']={'bounds_m':bounds,'triangles':len(tris),'frame':frame,'yaw_deg':angle,'fov_deg':37}
            for d in (10,40,120):
                masks[label,f'{clip}:{frame}:{angle}',d]=mask(points,tris,d)
        for o in figs:bpy.data.objects.remove(o,do_unlink=True)
    for label in ('40m','120m'):
        for clip,info in records[label]['poses'].items():
            info['silhouette_iou']={}
            for d in (10,40,120):
                a=masks['10m',clip,d];b=masks[label,clip,d]
                info['silhouette_iou'][f'{d}m']=round(float((a&b).sum()/(a|b).sum()),5)
    (out/'233-silhouettes.json').write_text(json.dumps(records,indent=2)+'\n')
    print('SILHOUETTES',json.dumps(records),flush=True)
    scene=bpy.context.scene
    setup(1200,2260,6.1,2.96,0.,10)
    bpy.data.objects['Seamless stone'].hide_render=True
    scene.cycles.max_bounces=2
    render(out/'233-silhouettes.png')

if __name__=='__main__':review()
