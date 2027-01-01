"""Headless Blender turntable and action QC on exported GLBs. No project imports."""
from pathlib import Path
import sys, os, math
import bpy
import numpy as np
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
size=int(os.getenv('SIZE',480))
samples=int(os.getenv('SPP',5))
names=args[1:] or [f.stem for f in sorted(Path('.').glob('*.glb'))]

def point(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()

def stage(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=samples
    s.cycles.max_bounces=3
    s.cycles.use_denoising=False
    s.render.resolution_x=s.render.resolution_y=size
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    s.view_settings.exposure=-.85
    s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('Slate')
    s.world.color=(.50,.56,.68)
    bpy.ops.import_scene.gltf(filepath=str(Path(name+'.glb').resolve()),bone_heuristic='BLENDER')
    arm=next(o for o in s.objects if o.type=='ARMATURE')
    obj=next(o for o in s.objects if o.type=='MESH' and o.find_armature()==arm)
    anim=arm.animation_data
    anim.use_nla=False
    anim.action=None
    bpy.context.view_layer.update()
    bound=np.array([obj.matrix_world@Vector(p) for p in obj.bound_box])
    mid=Vector((bound.min(0)+bound.max(0))/2)
    span=float(max(np.ptp(bound,axis=0)))
    bpy.ops.object.camera_add()
    cam=s.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.clip_end=300
    for loc,power,rgb,diameter in [((-3,-4,5),700,(1,.79,.60),3),((2,2,3),810,(1,.87,.61),2),
                                  ((3,-3,1),250,(.60,.79,1),4)]:
        bpy.ops.object.light_add(type='AREA',location=mid+span*Vector(loc))
        light=bpy.context.object
        light.data.energy=power*span*span
        light.data.color=rgb
        light.data.shape='DISK'
        light.data.size=diameter*span
        point(light,mid)
    yaw=float(os.getenv('YAW',{'Knellworm':55,'Pibble':22,'Orrek':21,'Stifling':26,'Gallopenny':57,'Orrumbel':48,'Bellowram':27,
                                'Vaskyr':21,'CradleRay':24,'Wickmoth':18}.get(name,38)))
    elevation=float(os.getenv('ELEV',{'Wickmoth':47,'CradleRay':39,'Vaskyr':32,
                                      'Copperjaw':32,'Ferryback':28,'Drellak':25}.get(name,12)))
    def camera(yaw):
        phi=math.radians(yaw)
        cam.location=mid+span*4*Vector((math.sin(phi),-math.cos(phi),math.tan(math.radians(elevation))))
        point(cam,mid)
    camera(yaw)
    bpy.context.view_layer.update()
    def pose(action,u):
        anim.action=action
        frame=action.frame_range[1]*u
        s.frame_set(int(frame),subframe=frame-int(frame))
    acts=list(bpy.data.actions)
    def get(label):
        return next(a for a in acts if a.name.split('_')[0]==label)
    selected=os.getenv('ACTION')
    if selected:
        actions=[get(selected)]
    else:
        actions=[get('Idle'),next(a for a in acts if not a.name.startswith(('Idle','Walk','Crawl','Rush')))]
    plan=[]
    if os.getenv('FRAMES'):
        steps=int(os.getenv('FRAMES'))
        plan=[(actions[-1],i/steps,'%03d'%i) for i in range(steps)]
    else:
        keys=[.31/1.95,.45/1.95,.60/1.95,.995] if name=='Stifling' else [.19,.47,.74,.995]
        plan=[(actions[0],0,'rest')]+[(actions[-1],u,f'key{i}') for i,u in enumerate(keys)]
    # Fit the projected, evaluated silhouette for all reviewed poses, using one fixed camera.
    uv=[]
    for action,u,_ in plan[::max(1,len(plan)//16)]:
        pose(action,u)
        ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xyz=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
        ob.data.vertices.foreach_get('co',xyz)
        mat=np.array(cam.matrix_world.inverted()@ob.matrix_world)
        uv.append(xyz.reshape(-1,3)@mat[:2,:3].T+mat[:2,3])
    uv=np.vstack(uv)
    center=(uv.min(0)+uv.max(0))*.5
    cam.location+=cam.rotation_euler.to_matrix()@Vector((*center,0))
    cam.data.ortho_scale=max(np.ptp(uv,axis=0))*1.15
    for action,u,key in plan:
        pose(action,u)
        s.render.filepath=str(out/(name+'-'+key+'.png'))
        bpy.ops.render.render(write_still=True)

for name in names: stage(name)
