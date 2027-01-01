"""Render 4 s from the imported GLB animation, with a slow camera arc."""
import sys,os,math,bpy
from pathlib import Path
from mathutils import Vector
character=Path(sys.argv[sys.argv.index('--')+1]).resolve()
is_o=character.stem=='Orrek'
root=Path(__file__).resolve().parent
out=Path.cwd()/('o' if is_o else 'v'); out.mkdir(exist_ok=True); os.chdir(out)
if is_o:
    os.environ.update(BINARY=str(character),SPP='6',SIZE='674')
    s=(root/'src/orrek_camera.py').read_text().split('for which in sys.argv')[0]
    exec(compile(s,'orrek_camera.py','exec'))
    obj=cam
else:
    sys.argv=['proof.py','--',str(character),'.','700','6']
    s=(root/'src/proof.py').read_text().split('for name in argv[4:]')[0]
    exec(compile(s,'proof.py','exec'))
    obj=camera
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.data.pose_position='POSE'
    anim=rig.animation_data
    anim.use_nla=False
    anim.action=None
sc.cycles.max_bounces=2
sc.cycles.use_adaptive_sampling=False
sc.cycles.sample_clamp_indirect=2
sc.render.use_persistent_data=True
sc.render.resolution_y=664
sc.render.resolution_x=714 if is_o else 414
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
clip='Draw' if is_o else 'action_V417_breeze'
action=next(a for a in bpy.data.actions if a.name.startswith(clip) and a.id_root=='OBJECT')
anim.action=action
for key in bpy.data.shape_keys:
    if key.animation_data:
        for track in key.animation_data.nla_tracks:
            if track.name.startswith(clip) and track.strips:
                key.animation_data.action=track.strips[0].action
                key.animation_data.use_nla=False
                break
for i in range(int(os.getenv('START','0')),int(os.getenv('END','80'))):
    u=i/80
    fr=action.frame_range[0]+(action.frame_range[1]-action.frame_range[0])*(u if is_o else (4*u/(64/30))%1)
    sc.frame_set(int(fr),subframe=fr-int(fr))
    if is_o:
        a=math.radians(-38+60*u)
        targetpoint=Vector((0,-.05,3.04))
        obj.location=targetpoint+14.2*Vector((math.sin(a),-math.cos(a),-.065))
        obj.data.lens=64
    else:
        a=math.radians(25+330*(u-math.sin(math.tau*u)/math.tau))
        targetpoint=Vector((0,0,.92))
        obj.location=targetpoint+4*Vector((math.sin(a),-math.cos(a),-.015))
        obj.data.ortho_scale=1.987
        for light,(x,y,z) in lights:
            light.location=x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z
            aim(light,(0,0,1.2))
    obj.rotation_euler=(targetpoint-obj.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(Path('%03d.png'%i).resolve())
    bpy.ops.render.render(write_still=True)
