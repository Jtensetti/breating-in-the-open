"""V101 Rooftop Cartographer. Named-part distance cuts, with fitted grip and knee contact geometry."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V101.glb';EXPECTED='5afde9eddae4da71f4a435907c7e43c427da5126bc5b2956cb55468f927b9df6'
# Specifically budget the creases and independently articulated measuring map and tool.
MID={'Back map fold':32,'Brows and mouth':140,'Cheek paint':36,'Cheeks and nose bridge':256,'Combed hair':126,'Crown':210,'Detachable map':220,'Ivory crossing fold':128,'Joined seat and folded trousers':480,'Nape':46,'Right belt pouch':56,'Right folded ochre':134,'Right temple strings':74,'Shoulders and continuous sleeves':530,'Standing lapels':90,'Left arm band':44,'Left measuring tool':190,'Left instrument straps':140,'Left wrist joint':90,'Left hand':65,'Right hand':110}
FAR={'Back map fold':12,'Brows and mouth':16,'Cheek paint':0,'Cheeks and nose bridge':44,'Combed hair':0,'Crown':58,'Detachable map':54,'Ivory crossing fold':35,'Joined seat and folded trousers':104,'Nape':12,'Right belt pouch':12,'Right folded ochre':38,'Right temple strings':12,'Shoulders and continuous sleeves':98,'Standing lapels':24,'Left arm band':0,'Left measuring tool':52,'Left instrument straps':22,'Left wrist joint':16,'Left hand':12,'Right hand':22}
for side in ('Left','Right'):
 for section,mid,far in [('ankle binding',42,12),('belt wing',36,10),('folded shoulder',28,14),('long ear',65,18),('pocket crease',56,0),('shoe',124,30),('waist hinge',40,8),('waistcoat fold',200,48),('wrist bands',44,8)]:
  MID[side+' '+section]=mid;FAR[side+' '+section]=far
for digit in ('index','little','middle','ring','thumb'):
 MID['Left '+digit]=38;FAR['Left '+digit]=12
# At 120m preserve five separate mechanical finger bones; no mitten collapse.
# Retopologize the two instrument belts on the V101 trouser's actual drafting rings,
# preserving the two straps, not the original buckle screw topology.
FAR.update({'Left thumb':12,'Crown':42,'Detachable map':0,'Brows and mouth':12,'Left waistcoat fold':42,'Right waistcoat fold':42,'Left folded shoulder':8,'Right folded shoulder':8,'Right belt pouch':6,'Cheeks and nose bridge':40,'Shoulders and continuous sleeves':92,'Left instrument straps':0,'Left waist hinge':0,'Right waist hinge':0,'Left wrist bands':0,'Right wrist bands':0,'Right temple strings':0})
def shells(f,d):
 if d!=120:return
 u=1830/900
 # Keep all seven longitudinal crease stations and the center fold. Transfer
 # original vertex-exact skin weights instead of averaging across the shell.
 def mappt(t,v,back=0):
  return Vector((-51+70*v+18*t,-70-15*t-5*sin(pi*v)+4*sin(tau*t)+back,540-136*t-33*(1-v)*t))*u
 rows=[[mappt(t,v,b) for v,b in [(0,0),(.5,0),(1,0),(1,1.6),(.5,1.6),(0,1.6)]] for t in (0,1/6,1/3,.5,2/3,5/6,1)]
 source=f.byname['Detachable map'];rail=source.copy();rail.data=source.data.copy();rail.name='Map edge reinforcement';bpy.context.scene.collection.objects.link(rail)
 bm=bmesh.new();bm.from_mesh(rail.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
 seen=set();groups=[]
 for v in bm.verts:
  if v in seen:continue
  q=[v];seen.add(v)
  for p in q:
   for e in p.link_edges:
    w=e.other_vert(p)
    if w not in seen:seen.add(w);q.append(w)
  groups.append(q)
 chosen=next(g for g in groups if len(g)==20 and .91<min((rail.matrix_world@v.co).z for v in g)<.94)
 bmesh.ops.delete(bm,geom=[v for g in groups if g is not chosen for v in g],context='VERTS');bm.to_mesh(rail.data);bm.free();rail.data.update();rail.data.calc_loop_triangles()
 fit=rail.vertex_groups.new(name='rail_contact_fit')
 for v in rail.data.vertices:
  p=rail.matrix_world@v.co;dist=(p-Vector((.05766,-.180086,.95677))).length
  fit.add([v.index],min(1,max(0,(.05-dist)/.04)),'REPLACE')
 mod=rail.modifiers.new('Fitted fold budget','DECIMATE');mod.ratio=12/len(rail.data.loop_triangles);mod.use_collapse_triangulate=True;mod.vertex_group=fit.name;mod.vertex_group_factor=100;mod.invert_vertex_group=True
 bpy.context.view_layer.objects.active=rail;bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name);rail.vertex_groups.remove(rail.vertex_groups['rail_contact_fit']);normalize(rail);rail['source_section']='Detachable map';f.parts.append(rail)
 components(source,largest_only=True); exact=[]
 for i,row in enumerate(rows):
  for j,p in enumerate(row):
   candidates=[v for v in source.data.vertices if abs((source.matrix_world@v.co).x*1000-p.x)<.01 and abs((source.matrix_world@v.co).z*1000-p.z)<.01];assert len(candidates)==2,(i,j,len(candidates));v=(min if j<3 else max)(candidates,key=lambda v:(source.matrix_world@v.co).y);rows[i][j]=source.matrix_world@v.co*1000;exact.append({source.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
 f.grid('Detachable map shell','Detachable map',rows,lambda i,j:(.855,.744,.597) if j in (0,1) else (.694,.509,.322),True,True,explicit=exact)
 for z,w,h in ((327,49,61),(394,45,55)):
  x=66-20*max(0,(z-265)/135);y=-6*cos((z-274)*.023)
  f.grid('Instrument belt '+str(z),'Left instrument straps',[[Vector(((x+(w+6)*sin(tau*j/6))*u,(y-(h+6)*cos(tau*j/6))*u,(z+a)*u)) for j in range(6)]for a in (-5,5)],(.120,.066,.037),True,False)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 shells(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    if d==120 and n=='Crown':
     # Continuous blue-grey swept crest rather than disconnected decimated hair shards.
     hull(o,rig)
    components(o,limit=.008 if d==120 and n not in ('Brows and mouth','Detachable map','Left measuring tool','Left index','Left little','Left middle','Left ring','Left thumb') else .002, largest_only=d==120 and (n=='Detachable map' or n in ('Left index','Left middle','Left ring','Left little','Left thumb')))
    anchors={'Joined seat and folded trousers':(.1231,-.1398,.6196),'Left index':(.3193,-.0799,.8004),'Left thumb':(.3025,-.0924,.8200),'Left middle':(.3193,-.0523,.7882),'Left little':(.3051,-.0177,.7842),'Left ring':(.3193,-.0433,.7943)}
    if d==120 and n in anchors:
     # Preserve the exact load-bearing knee and mechanical grip-pad vertices.
     # Blender decimation prioritizes collapse in the complement of weighted vertices.
     group=o.vertex_groups.new(name='knee_fit')
     for v in o.data.vertices:
      p=o.matrix_world@v.co;dist=(p-Vector(anchors[n])).length
      radius=.12 if n.startswith('Joined') else .015
      group.add([v.index],min(1,max(0,(radius-dist)/(.83*radius))),'REPLACE')
     mod=o.modifiers.new('Fitted polygon budget','DECIMATE');mod.ratio=cap/len(o.data.loop_triangles);mod.use_collapse_triangulate=True;mod.vertex_group=group.name;mod.vertex_group_factor=100;mod.invert_vertex_group=True
     bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name);o.vertex_groups.remove(o.vertex_groups["knee_fit"])
    else:reduce(o,cap)
    normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V101 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V101.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
