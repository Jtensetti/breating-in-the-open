"""Blender inspection of actual reimported, same-pose source dye and exact
palette partitions. Diagnostic colors are not Veyr game colors and this is not
a render of the Godot weather shader."""
from pathlib import Path
import sys,json,hashlib
import bpy
from mathutils import Matrix,Vector
ROOT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT=Path(sys.argv[sys.argv.index('--')+2]).resolve()
SRC=Path(sys.argv[sys.argv.index('--')+3]).resolve()
sys.path.insert(0,str(SRC))
from build import setup,render
specs=json.loads((ROOT/'materials/optional/palettes.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30
def solid(name,col):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.62
 return m
materials={n:solid(n,c) for n,c in {'linen':(.055,.18,.73),'scale':(.045,.65,.16),'leather':(.85,.25,.035),'ceramic':(.58,.12,.8),'composite':(.27,.29,.30),'skin':(.68,.27,.12),'eye':(.20,.75,.93)}.items()}
for row,code in enumerate(['321','541','941','V303','V406']):
 path=ROOT/'rigged'/f'{code}.glb';spec=specs[code]['slots']
 assert hashlib.sha256(path.read_bytes()).hexdigest()==specs[code]['sha256']
 names=[n for n in spec if n in ('Portrait','Joined chest and wing roots')]
 before=set(sc.objects);acts=set(bpy.data.actions)
 bpy.ops.import_scene.gltf(filepath=str(path))
 figs=set(sc.objects)-before
 rig,=[o for o in figs if o.type=='ARMATURE']
 rig.animation_data.action=None
 for track in rig.animation_data.nla_tracks:track.mute=True
 a=next(a for a in set(bpy.data.actions)-acts if a.name.startswith('idle-loop'))
 rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];sc.frame_set(18)
 graph=bpy.context.evaluated_depsgraph_get();pieces=[]
 for o in figs:
  if o.type=='MESH' and o.name in names:
   ev=o.evaluated_get(graph);m=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
   pieces.append((o.name,m,ev.matrix_world.copy()))
 assert len(pieces)==len(names),(code,names,[n for n,m,w in pieces])
 coords=[w@v.co for _,m,w in pieces for v in m.vertices]
 centre=Vector([(min(v[k] for v in coords)+max(v[k] for v in coords))/2 for k in range(3)])
 zspan=max(v.z for v in coords)-min(v.z for v in coords)
 widths=[]
 for yaw in (0,.78):
  rotated=[Matrix.Rotation(yaw,3,'Z')@(v-centre) for v in coords]
  widths.append(max(v.x for v in rotated)-min(v.x for v in rotated))
 fit=min(1.3/zspan,1.37/max(widths))
 # Four columns: source front, mask front, source 45-degree, mask 45-degree.
 for col,(yaw,diagnosis) in enumerate([(0,False),(0,True),(.78,False),(.78,True)]):
  transform=Matrix.Translation(((col-1.5)*1.58,0,(4-row)*1.62+1.0))@Matrix.Scale(fit,4)@Matrix.Rotation(yaw,4,'Z')@Matrix.Translation(-centre)
  for n,m,w in pieces:
   mesh=m.copy();s=spec[n]
   if diagnosis:
    attr=mesh.color_attributes.get('Color')
    if not attr:attr=mesh.color_attributes.active_color
    assert attr
    indices={}
    for fam in ('main','accent','third'):
     if fam in s:
      mesh.materials.append(materials[s[fam]]);indices[fam]=len(mesh.materials)-1
    counts={'main':0,'accent':0,'third':0}
    def near(rgb,tones):return any(max(abs(rgb[k]-t[k]) for k in range(3))<.008 for t in tones)
    for f in mesh.polygons:
     if 'Dyed surfaces' not in mesh.materials[f.material_index].name:continue
     labels=[]
     for li in f.loop_indices:
      index=li if attr.domain=='CORNER' else mesh.loops[li].vertex_index
      c=attr.data[index].color
      labels.append('third' if s.get('third_linear') and near(c,s['third_linear']) else 'accent' if near(c,s['test_linear']) else 'main')
     assert len(set(labels))==1,(n,labels)
     f.material_index=indices[labels[0]]
     counts[labels[0]]+=len(f.vertices)-2
    assert counts['accent']==s['accent_triangles'] and counts['third']==s.get('third_triangles',0) and sum(counts.values())==s['triangles'],(n,counts,s)
   ob=bpy.data.objects.new(n+' preview',mesh);sc.collection.objects.link(ob);ob.matrix_world=transform@w
 for o in figs:bpy.data.objects.remove(o,do_unlink=True)
setup(1728,2220,8.5,4.24,0,12)
sc.cycles.max_bounces=2
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=93
render(OUT)
