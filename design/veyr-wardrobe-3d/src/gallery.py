"""Stand all eight native sculpts on one stage without duplicating their mesh data."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import form as f
from build import setup,look,render,DIR,WORK,model
from math import sin,cos,pi

# Order groups the four pairs. No height normalisation.
cast=[
    ('V108','Bearfolk','Skeld Watch', 15),
    ('V110','Knytlings','Skeld Watch',-26),
    ('V207','Foxfolk','Stormkin',17),
    ('V214','Birdfolk','Stormkin',-21),
    ('V303','Wingfolk','Hearthbound',19),
    ('V304','Shadowfolk','Hearthbound',-12),
    ('142','Elves','Merefolk',22),
    ('V405','Hornfolk','Merefolk',-15)
]
test='proof' in sys.argv
local='standalone' in sys.argv
WORK.mkdir(exist_ok=True)
(DIR/'renders').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
if local:studies={code:model(code)[0] for code, *_ in cast}
f.reset()
stage=setup(928 if test else 2048,970 if test else 2144,5.04,2.211,.064,6 if test else 32)
bpy.data.objects['Seamless stone'].location.z=-.33
for key,p,power,size in [('Window',(-3.5,-4.4,6.6),925,4.6),('Silk',(3.4,-3.6,4.4),580,4.4),('Edge',(.6,1.08,5.55),290,3.8)]:
    o=bpy.data.objects[key];o.location=p;o.data.energy=power;o.data.size=size
    look(o,(0,.6,2.3))
sc.view_settings.exposure=.034
# The plinth ledges are just above shin level relative to the camera pitch.
figs=bpy.data.collections.new('Veyr • Eight studies')
sc.collection.children.link(figs)
bronze=f.mat('Brass trim','dba962',.52,.39)
stone=f.mat('Chalk stone','ddcdb6',0,.66)
ink=f.mat('Enamel','173033',.18,.5)
printmat=f._material('ffdfa0')
def label(txt,x,y,z,size):
    font=bpy.data.curves.new(txt,'FONT')
    font.body=txt;font.size=size;font.align_x='CENTER';font.align_y='CENTER'
    font.space_character=1.16;font.extrude=.0009;font.resolution_u=5
    obj=bpy.data.objects.new(txt,font);stage.objects.link(obj)
    obj.location=(x,y,z);obj.rotation_euler.x=pi/2
    obj.data.materials.append(printmat)
for j,(code,folk,faction,ang) in enumerate(cast):
    x=(j%4-1.5)*1.21
    y,z=(1.55,2.37) if j<4 else (0.,0.)
    if local:
        root=studies[code]
        group=root.users_collection[0]
        sc.collection.children.unlink(group)
        figs.children.link(group)
        root.location=(x,y,z)
        root.rotation_euler.z=math.radians(ang)
    else:
        with bpy.data.libraries.load(str(DIR/'blend'/(code+'.blend')),link=True) as (available,chosen):
            chosen.collections=[next(s for s in available.collections if s.startswith(code+' '))]
        group=chosen.collections[0]
        inst=bpy.data.objects.new(code+' '+folk,None)
        inst.instance_type='COLLECTION';inst.instance_collection=group
        inst.location=(x,y,z);inst.rotation_euler.z=math.radians(ang)
        inst.empty_display_size=.06
        figs.objects.link(inst)
    f.section('Exhibition')
    front=y-.61
    f.box((x,y+.175,z-.134),(1.208,1.57,.224),ink,.008)
    f.box((x,y+.175,z-.012),(1.209,1.57,.024),stone,.006)
    for dz in [-.034,-.228]:
        f.box((x,front-.002,z+dz),(1.199,.01,.006),bronze,.002)
    label(folk.upper(),x,front-.008,z-.093,.088)
    label(code+'   /   '+faction.upper(),x,front-.008,z-.172,.051)
    for sign in (-1,1):
        f.box((x+sign*.515,front-.009,z-.124),(.031,.01,.031),bronze,.002,(0,pi/4,0))
    # Thin recessed guide arches keep the silhouettes distinct.
    back=y+.956
    f.box((x,back+.026,z+(1.092 if j<4 else .98)),(1.21,.045,2.65 if j<4 else 2.29),stone)
    path=[(x-.557,back,z)]+[(x-.557*cos(i*pi/40),back,z+(1.573 if j<4 else 1.477)+.56*sin(i*pi/40)) for i in range(41)]+[(x+.557,back,z)]
    f.tube(path,.006,bronze,8)
    f.box((x+.604,back+.001,z+.97),(.018,.04,2.55 if j<4 else 2.26),stone,.004)
f.finish(stage)
for lib in bpy.data.libraries:lib.filepath='//blend/'+Path(lib.filepath).name
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=95
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.shading.type='SOLID';view.shading.color_type='MATERIAL'
            view.overlay.show_overlays=False
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_camera_zoom=7
            view.region_3d.view_distance=6.9;view.region_3d.view_location=(0,.7,2.1)
if not test:
    bpy.context.preferences.filepaths.save_version=0
    scene_path=WORK/'Veyr-Collection.blend' if local else DIR/'Veyr.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path),compress=True,relative_remap=False)
if 'save-only' not in sys.argv:
    render(WORK/'gallery.jpg' if test else DIR/'renders'/'collection.jpg')
