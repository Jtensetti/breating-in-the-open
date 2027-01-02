"""Blender background build and studio rendering for the wardrobe studies."""
from pathlib import Path
import math, sys, json, importlib
import bpy
from mathutils import Vector, Matrix
SRC=Path(__file__).resolve().parent
DIR=SRC.parent
WORK=DIR.parent/'work'
sys.path.insert(0,str(SRC))
import form
names={r['id']:r['title'] for r in json.loads(
    (DIR/'production'/'plates.json').read_text(encoding='utf-8'))}


def model(code):
    form.reset()
    script=code.lower() if code[0].isalpha() else 'm'+code
    importlib.import_module(script).build()
    name=code+' · '+names[code]
    group=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    compact = code in {"613","623","633","643","513","523","533","543","413","423","433","443","213","223","233","243","113","123","133","143","712","722","732","742","812","822","832","842","V115","V215","V315","V415","813","823","833","843","S107","V107","V307","V407","V116","V216","V316","V416","S108","V208","V308","V408","V125","V225","V325","V425","V124","V224","V324","V424","V101","V201","V301","V401","V113","V213","V313","V413","V210","V310","V410","V102","V202","V302","V402","V123","V223","V323","V423","V117","V217","V317","V417","V106","V206","V306","V406","V109","V209","V309","V409","V120","V220","V320","V420","V114","V314","V414","V118","V218","V318","V418","S106","S101","S301","S401","V122","V222","V322","V422","S102","S202","S402","S304","S404","V105","V205","V305","S103","S303"}
    if code in ("V121","V221","V321","V421"):compact=True
    if code=="V112":
        from surface import prepare
        prepare([o for o in parts if "turquoise" not in o.name.lower()])
    if code in ("V212","V312","V412"):compact=True
    if code=="V104":
        from surface import prepare
        prepare([o for o in parts if "smoke" not in o.name.lower()])
    if code in ("V204","V404"):compact=True
    if code in {"V119","V219","V319","V419","V111","V211","V311","V411","V103","V203","V403","313","323","333","343"}:
        # orchard_child models keep the two membrane opacities separate from the vertex-colour atlas.
        from surface import prepare
        prepare([o for o in parts if not o.name.endswith(" wing")])
    if compact:
        from surface import prepare
        if code in ('S103','S303'):
            from wing_cuts import bake
            wings=[o for o in parts if o.name.endswith(' wing')]
            assert len(wings)==4
            prepare([o for o in parts if o not in wings])
            for o in wings:o.data.uv_layers.new()
            bake(parts)
        else:
            prepare(parts)
        if code=='V204':
            from v204 import velvet
            velvet(parts)
        if code=='V118':
            from elf_river import patent
            patent(parts)
        if code=="S101":
            import s101
            s101.lights(parts)
        if code=="S102":
            import s102
            s102.lights(parts)
        if code=="S106":
            import s106
            s106.lights(parts)
        if code=="S108":
            import s108
            s108.lights(parts)
        if code=="V125":
            import v125
            v125.veil(parts)
        if code in ('V102','V402'):
            from knyt_women import sheer
            sheer(parts,code)
        if code in ('V123','V423'):
            from knyt_trade import clear_layer
            clear_layer(parts,code)
    root=bpy.data.objects.new(code,None)
    root.empty_display_size=.08
    root['plate']=code
    root['title']=names[code]
    group.objects.link(root)
    lo=min(p.co.z for o in parts for p in o.data.vertices)
    hi=max(p.co.z for o in parts for p in o.data.vertices)
    for o in parts:
        centre=sum((Vector(b) for b in o.bound_box),Vector())/8
        o.data.transform(Matrix.Translation(-centre))
        o.parent=root
        o.location=centre-Vector((0,0,lo))
    bpy.context.view_layer.update()
    if code in {"413","423","433","443"}:
        from nave_child import fit_hood
        fit_hood(parts)
    record=dict(code=code,title=names[code],height_m=round(hi-lo,4),
        vertices=sum(len(o.data.vertices) for o in parts),
        triangles=sum(len(o.data.loop_triangles) for o in parts),
        sections=[o.name for o in parts],materials=len(bpy.data.materials))
    print('GEOMETRY',json.dumps(record),flush=True)
    return root,parts,hi-lo,record


def look(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def setup(width,height,span,z,tilt=.075,samples=6):
    scene=bpy.context.scene
    rend=scene.render
    rend.engine='CYCLES'
    rend.resolution_percentage=100
    rend.resolution_x=width
    rend.resolution_y=height
    rend.image_settings.file_format='PNG'
    rend.image_settings.color_mode='RGB'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=4
    scene.cycles.diffuse_bounces=2
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.025
    scene.cycles.filter_width=1.95
    scene.cycles.use_light_tree=False
    if samples>=16 and bpy.app.version >= (5,0,0):
        # Blender 5 replaced the scene compositor. Denoise the Cycles pass directly.
        scene.cycles.use_denoising=True
        scene.cycles.denoiser='OPENIMAGEDENOISE'
    elif samples>=16:
        scene.use_nodes=True
        nt=scene.node_tree
        nt.nodes.clear()
        source=nt.nodes.new('CompositorNodeRLayers')
        filt=nt.nodes.new('CompositorNodeBilateralblur')
        filt.iterations=1
        filt.sigma_color=.19
        filt.sigma_space=1.32
        final=nt.nodes.new('CompositorNodeComposite')
        source.location=(-410,0)
        final.location=(270,0)
        nt.links.new(source.outputs[0],filt.inputs[0])
        nt.links.new(source.outputs[0],filt.inputs[1])
        nt.links.new(filt.outputs[0],final.inputs[0])
    scene.cycles.sample_clamp_indirect=3.
    scene.cycles.transparent_max_bounces=8
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.02
    world=bpy.data.worlds.new('Studio ambient')
    world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.68,.74,.85,1)
    world.node_tree.nodes.get('Background').inputs[1].default_value=.47
    scene.world=world
    lights=bpy.data.collections.new('Studio • excluded from GLB')
    scene.collection.children.link(lights)
    def light(name,pos,power,size,color):
        ld=bpy.data.lights.new(name,'AREA')
        ld.energy=power
        ld.shape='DISK'
        ld.color=color
        ld.size=size
        obj=bpy.data.objects.new(name,ld)
        lights.objects.link(obj)
        obj.location=pos
        look(obj,(0,0,z))
    light('Window',(-3.8,-4.5,5.6),610,3.8,(1,.86,.72))
    light('Silk',(3.6,-2.8,3.4),320,3.6,(.75,.87,1))
    light('Edge',(1.4,2.1,4.2),670,2.4,(1,.84,.64))
    cd=bpy.data.cameras.new('Orthographic')
    cd.type='ORTHO'
    cd.ortho_scale=span
    camera=bpy.data.objects.new('Wardrobe camera',cd)
    lights.objects.link(camera)
    camera.location=(0,-12,z+12*tilt)
    look(camera,(0,0,z))
    scene.camera=camera
    bpy.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.001))
    floor=bpy.context.object
    floor.name='Seamless stone'
    for c in list(floor.users_collection):c.objects.unlink(floor)
    lights.objects.link(floor)
    floor.data.materials.append(form._material('d5cebf'))
    return lights


def line(root,parts,h,angles,cell):
    roots=[root]
    for i,ang in enumerate(angles):
        if i:
            r=root.copy();root.users_collection[0].objects.link(r)
            for part in parts:
                obj=part.copy();obj.parent=r
                root.users_collection[0].objects.link(obj)
            roots.append(r)
        roots[i].rotation_euler.z=math.radians(ang)
        roots[i].location.x=(i-(len(angles)-1)/2)*cell
    bpy.context.view_layer.update()


def render(dest):
    bpy.context.scene.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)


def save(code,root,parts,h,record):
    for d in ('glb','blend','renders'):(DIR/d).mkdir(exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=root
    for o in [root]+parts:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(DIR/'glb'/f'{code}.glb'),export_format='GLB',use_selection=True,
                              export_yup=True,export_extras=True,export_animations=False,export_cameras=False,export_lights=False)
    bpy.ops.object.select_all(action='DESELECT')
    stage=setup(840,1080,h*1.14,h*.5,.07,24)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=root
    for s in bpy.data.screens:
        for a in s.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active
                sp.shading.type='SOLID';sp.shading.color_type='VERTEX' if parts[0].data.color_attributes else 'MATERIAL'
                sp.shading.light='STUDIO'
                sp.shading.show_cavity=True
                sp.shading.cavity_type='WORLD'
                sp.overlay.show_overlays=False
                v=sp.region_3d
                v.view_distance=h*1.55;v.view_location=(0,0,h*.5)
                v.view_rotation=Vector((.35,1,-.12)).to_track_quat('-Z','Y')
                v.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    stage.hide_viewport=True
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/'blend'/f'{code}.blend'),compress=True)
    stage.hide_viewport=False
    (WORK/(code+'.json')).write_text(json.dumps(record,indent=2))


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    code=args[0].upper();mode=args[1] if len(args)>1 else 'final'
    WORK.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root,parts,h,record=model(code)
    if mode=='proof' or mode=='study':
        line(root,parts,h,[-18,151] if mode=='proof' else [0,-90,180,90],.69*h)
        setup(900 if mode=='proof' else 1480,695 if mode=='proof' else 580,(1.40 if mode=='proof' else 2.8)*h,h*.504,.077,5)
        render(WORK/(code+('.png' if mode=='proof' else '-views.png')))
    elif mode=='asset':save(code,root,parts,h,record)
    else:
        if mode=='final':
            save(code,root,parts,h,record)
            for o in list(bpy.data.collections['Studio • excluded from GLB'].objects):bpy.data.objects.remove(o,do_unlink=True)
        line(root,parts,h,[0,-90,180,90],.678*h)
        setup(2120,840,h*2.744,h*.502,.046,28)
        render(DIR/'renders'/(code+'.png'))


if __name__=='__main__':main()

