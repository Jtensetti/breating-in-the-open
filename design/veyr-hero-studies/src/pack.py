"""Pack a lit V417 Blender scene. Pass the GLB and output directory after --."""
import sys
from pathlib import Path
prog=Path(__file__).with_name('proof.py')
args=sys.argv[sys.argv.index('--')+1:]
if len(args)!=2:raise ValueError('Expected source.glb and output directory')
sys.argv.extend(['1400','48'])
exec(compile(prog.read_text(),str(prog),'exec'))
for arm in bpy.data.armatures:arm.pose_position='POSE'
for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
    a=ob.animation_data
    if a and a.nla_tracks.get('action_V417_breeze'):
        a.action=a.nla_tracks['action_V417_breeze'].strips[0].action
sc.frame_start=0
sc.frame_end=51
sc.frame_set(0)
sc.render.resolution_y=1400
sc.render.resolution_x=776
sc.render.filepath='//V417-preview.png'
sc.render.resolution_percentage=100
a=math.radians(12)
center=Vector((0,0,.922))
camera.location=center+Vector((math.sin(a),-math.cos(a),-.02))*4
aim(camera,center)
cam.ortho_scale=1.98
cam.passepartout_alpha=.93
camera.name='Winter Guest'
sc.name='Winter Guest from the Cinderweald'
for ob in bpy.data.objects:
    ob.select_set(False)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=8.
            space.region_3d.view_distance=2.3
            space.region_3d.view_location=center
            space.shading.type='MATERIAL'
            space.shading.use_scene_lights=True
            space.shading.use_scene_world=True
bpy.ops.file.pack_all()
assert len([i for i in bpy.data.images if i.packed_file])==3
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((out/'V417.blend').resolve()),compress=True)
