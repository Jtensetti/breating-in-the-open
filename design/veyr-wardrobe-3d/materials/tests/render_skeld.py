"""Blender offline visual proxy of the same PBR textures and coefficients.
Not a Godot GPU capture. Input is previous Skeld group scene; no geometry changed.
"""
import bpy,json,sys,re
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
library=Path(args[0]); output=Path(args[1])
profiles=json.loads((library/'profiles.json').read_text())['profiles']
roster={}
for f in library.glob('bindings/close-*.json'): roster.update(json.loads(f.read_text())['assets'])
cache={};images={};modified=0;missed=[]
def strip_suffix(s):return re.sub(r'\.\d{3}$','',s)
def material(original, family, repeats):
    global modified
    p=profiles[family]
    if repeats==0:return original
    key=(original.name,family,repeats)
    if key in cache:return cache[key]
    m=original.copy();m.name=f'VEYR/{family}/{repeats}/{original.name}'; m.use_nodes=True
    nd=m.node_tree.nodes; lk=m.node_tree.links; bs=next((x for x in nd if x.type=='BSDF_PRINCIPLED'),None)
    if not bs:return original
    # keep exact existing base color connection or constant
    input=bs.inputs['Base Color'];base=input.links[0].from_socket if input.is_linked else None
    original_color=tuple(input.default_value)
    img=images.get(p['map'])
    if img is None:
        img=bpy.data.images.load(str(library/'maps'/f"{p['map']}.png"),check_existing=True);img.colorspace_settings.name='Non-Color';img.alpha_mode='CHANNEL_PACKED';images[p['map']]=img
    uv=nd.new('ShaderNodeTexCoord');mul=nd.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=repeats;lk.new(uv.outputs['UV'],mul.inputs[0])
    tex=nd.new('ShaderNodeTexImage');tex.image=img;tex.extension='REPEAT';lk.new(mul.outputs['Vector'],tex.inputs['Vector'])
    mf=nd.new('ShaderNodeMath');mf.operation='MULTIPLY_ADD';mf.inputs[1].default_value=2*p['dye_variation'];mf.inputs[2].default_value=1-p['dye_variation'];lk.new(tex.outputs['Alpha'],mf.inputs[0])
    mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
    if base:lk.new(base,mix.inputs[1])
    else:mix.inputs[1].default_value=original_color
    lk.new(mf.outputs[0],mix.inputs[2]);lk.new(mix.outputs[0],input)
    sep=nd.new('ShaderNodeSeparateColor');lk.new(tex.outputs['Color'],sep.inputs[0])
    comb=nd.new('ShaderNodeCombineColor');lk.new(sep.outputs[0],comb.inputs[0]);lk.new(sep.outputs[1],comb.inputs[1]);comb.inputs[2].default_value=1.
    normal=nd.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=p['normal_strength'];lk.new(comb.outputs[0],normal.inputs['Color']);lk.new(normal.outputs[0],bs.inputs['Normal'])
    rm=nd.new('ShaderNodeMath');rm.operation='MULTIPLY_ADD';rm.inputs[1].default_value=.18;rm.inputs[2].default_value=p['roughness']-.09;lk.new(sep.outputs[2],rm.inputs[0]);lk.new(rm.outputs[0],bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value=p['metallic']
    cache[key]=m;return m
for o in bpy.context.scene.objects:
    if o.type!='MESH' or not o.parent or not o.parent.name.startswith('Preview '):continue
    code=o.parent.name.split(' ')[1]; name=o.name[len(code)+1:]; meshes=roster[code]['meshes']
    rows=meshes.get(name,meshes.get(strip_suffix(name)))
    if rows is None:
        missed.append(o.name);continue
    for i,slot in enumerate(o.material_slots):
        if slot.material is None:continue
        src=strip_suffix(slot.material.name)
        opts=[r for r in rows if r[0]==src]
        if len(opts)!=1:
            missed.append((o.name,src,rows));continue
        r=opts[0]
        if r[3]=='preserve-authored' or r[2]==0:continue
        slot.material=material(slot.material,r[1],r[2]);modified+=1
print('PROXY materials',modified,'missing',len(missed),missed[:8],flush=True)
sc=bpy.context.scene
sc.render.resolution_x=1440;sc.render.resolution_y=810
sc.cycles.samples=20
sc.render.filepath=str(output)
bpy.ops.render.render(write_still=True)
print('OUTPUT',output,flush=True)
# Close inspection: real fox and bird and bear (not manipulated topology).
cam=sc.camera
cam.location=(2.51,-4.90,1.66)
target=Vector((2.30,-.04,1.11));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=53
sc.render.resolution_x=1440;sc.render.resolution_y=1024
sc.render.filepath=str(output.with_name('Veyr-Material-Closeup.png'))
bpy.ops.render.render(write_still=True)
cam.location=(1.68,-2.62,1.49)
target=Vector((1.64,-.83,1.48));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=62
sc.render.resolution_x=1024;sc.render.resolution_y=1024
sc.render.filepath=str(output.with_name('Veyr-Foxfolk-Material-Detail.png'))
bpy.ops.render.render(write_still=True)
