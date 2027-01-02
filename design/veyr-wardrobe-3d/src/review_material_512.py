"""Matched Blender CPU material proxy (not a Godot GPU performance capture).
Render the exact 512 close GLB with the old and source-reviewed material roster.
Uses the same packed maps/roughness/dye coefficients as the Godot library.
"""
from pathlib import Path
import math,sys,re,json
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render,look
from check_lod_512 import load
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

if __name__=='__main__':
 source,oldlib,newlib,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
 for label,library in [('linen-before',oldlib),('leather-after',newlib)]:
  scene,rig,parts=load(source);cache={};images={};modified=0
  profiles=json.loads((library/'profiles.json').read_text())['profiles']
  meshes=json.loads((library/'bindings/close-5.json').read_text())['assets']['512']['meshes']
  for ob in parts:
   rows=meshes[ob.name]
   for slot,r in zip(ob.material_slots,rows):
    if r[3]=='preserve-authored' or not r[2]:continue
    slot.material=material(slot.material,r[1],r[2]);modified+=1
  assert modified>30
  setup(600,680,1.3,1.27,0,20);scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
  a=bpy.data.actions['idle-loop'];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];scene.frame_set(18)
  for key,angle in [('front',-25),('back',155)]:
   target=Vector((0,0,1.27));yaw=math.radians(angle)
   scene.camera.location=target+Vector((3*math.sin(yaw),-3*math.cos(yaw),.08));look(scene.camera,target)
   render(out/f'{key}-{label}.jpg')
  print(label,modified,flush=True)
