"""Render identical review captures from actual GLBs in Blender 5.3."""
from pathlib import Path
import bpy, sys, math, os
sys.path.insert(0,str(Path(__file__).parent))
import coat
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
folder=Path(args[0]);out=Path(args[1]);ids=args[2:]
def studio(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=10 if 'test' in out.name else 24;s.cycles.use_denoising=True
    s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=16;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.render.resolution_x=820 if 'test' in out.name else 1200;s.render.resolution_y=s.render.resolution_x;s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.import_scene.gltf(filepath=str(folder/(code+'.glb')))
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    if rig.animation_data:
        for t in rig.animation_data.nla_tracks:t.mute=True
        idle=next(a for a in bpy.data.actions if "idle" in a.name.lower())
        rig.animation_data.action=idle
        rig.animation_data.action_slot=idle.slots[0]
        s.frame_set(int(idle.frame_range[0]+.33*(idle.frame_range[1]-idle.frame_range[0])))
    bpy.context.view_layer.update()
    for m in bpy.data.materials:
        if m.name.startswith('Combed fibres'):
            bs=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if bs:bs.inputs['Specular IOR Level'].default_value=.22
    objs=[o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
    h=max((o.matrix_world@v.co).z for o in objs for v in o.data.vertices)
    target=Vector((0,0,h*.84))
    if code in ('711','611','V116','111','V110','312','411','512','V108'):
        target.z={'711':1.521,'V116':1.91,'611':1.61,'111':1.515,'V110':.98,'312':1.47,'411':1.38,'512':1.57,'V108':1.84}[code]
    deps=bpy.context.evaluated_depsgraph_get()
    eyes=[o for o in objs if any(k in o.name.lower() for k in ('gaze','eyes and brows','brows and mouth','inlaid lenses','eyes and pollen','smile and eyes'))]
    if eyes:
        ev=eyes[0].evaluated_get(deps)
        center=ev.matrix_world@(sum([Vector(pt) for pt in ev.bound_box],Vector())/8)
        target=Vector((center.x,center.y+.045,center.z-h*.069))
    if os.environ.get('STUDIO','0')!='1':
        h=1.81
        target=Vector((.0101,-.0547,1.5043))
    world=bpy.data.worlds.new('Nordic skylight');s.world=world;world.use_nodes=True
    bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.24,.32,.49,1);bg.inputs['Strength'].default_value=.5
    def area(name,pt,color,watts,size):
        light=bpy.data.lights.new(name,'AREA');light.energy=watts;light.color=color;light.shape='DISK';light.size=size
        ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=target+Vector(pt)
        ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
    area('Sun through veil',(-1.3,-1.7,1.7),(1,.78,.57),117,1.17)
    area('Snow fill',(1.45,-1.1,.42),(.55,.79,1),44,1.23)
    area('Amber rim',(.52,.9,.72),(1,.55,.29),85,.45)
    area('Edge',(-1,.64,.04),(.58,.8,1),55,.5)
    cam=bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'));s.collection.objects.link(cam);s.camera=cam
    cam.location=target+Vector((.37,-1.38,.115))*h/1.82
    cam.data.lens=72;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=7,location=target+Vector((0,1.95,0)),rotation=(math.pi/2,0,0))
    mat=bpy.data.materials.new('Slate backdrop');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.046,.072,.097,1);bs.inputs['Roughness'].default_value=.91
    bpy.context.object.data.materials.append(mat)
    s.render.filepath=str(out/(code+'.png'));s.render.image_settings.file_format='PNG'
    if os.environ.get('STUDIO','0')=='1':
        coat.scene(s,rig,cam,target,out,folder/(code+'.glb'))
    bpy.ops.render.render(write_still=True)
out.mkdir(parents=True,exist_ok=True)
for code in ids:studio(code)
