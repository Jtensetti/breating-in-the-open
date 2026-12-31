"""Flight Controller: individualized distance shells and four independently UV-skinned membranes."""
from pathlib import Path
import sys,math,json,hashlib,bmesh,bpy
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,tagpart,bounded_uv,membrane,ribbon
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips
from lod_211 import color
NEAR=ROOT/'rigged/S103.glb';EXPECTED='6aaf3c49a0c2713320052fbe1f9420d300f14d7743972b01199d94ea76b2edb5'
S=1772/900
P=lambda xyz:Vector(xyz)*S
C=lambda h:color(h)[:3]
PEARL=C('e5c4a4');MILK=C('ffe8c9');DARK=C('302530');BRASS=C('a27342');CYAN=C('46e1ef');SKIN=C('6f3927');HAIR=C('281722');BARK=C('573026')
MID={'Brows and mouth':155,'Centre seam':80,'Cheeks and nose bridge':270,'Cold light':210,'Collar':100,'Combed hair':130,'Crown':210,'Flight webbing':350,'Joined seat and folded trousers':550,'Nape':90,'Pollen':60,'Ribbed hip inset':100,'Shoulders and continuous sleeves':590,'Visor':180,'Wing sockets':160}
FAR={'Brows and mouth':0,'Centre seam':0,'Cheeks and nose bridge':42,'Collar':24,'Combed hair':0,'Crown':44,'Nape':16,'Pollen':0,'Wing sockets':0,'Shoulders and continuous sleeves':150,'Joined seat and folded trousers':140}
for side in ('Left','Right'):
 for n,mid in [('elbow plate',70),('greave',185),('hand',100),('shoe',175),('thigh inlay',70)]:MID[side+' '+n]=mid
 FAR[side+' hand']=24

def ring(f,n,rows,spokes,col):
 return f.grid(n,n,[[P((x+w*sin(a),y-h*cos(a),z)) for a in [tau*j/spokes for j in range(spokes)]] for z,w,h,x,y in rows],col,True,True)
def line(f,n,src,rows,w,col):
 return ribbon(f,n,src,[P(q) for q in rows],w*S,col)
def details(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' feelers'
  for j in range(3):
   a=Vector((s*(29+j*5),-30,851-j*8));b=Vector((s*(79+5*j),-27-9*j,889-j*31));steps=6 if d==40 else 3
   rows=[]
   for k in range(steps):
    t=k/(steps-1);q=a.lerp(b,t);q.z+=sin(t*pi)*(22+j*2);rows.append(q)
   line(f,n+str(j),n,rows,1.55,BRASS)
   if d==40:f.grid(n+' edge'+str(j),n,[[P(q+Vector((0,o,0))) for o in (-1.4,1.4)] for q in rows],BRASS)
 n='Power coil';steps=21 if d==40 else 7
 rows=[]
 for k in range(steps):
  j=60*k/(steps-1);a=j/60*pi;rows.append((-83-32*sin(a)+4*cos(j*1.76),-44-13*sin(a)+4*sin(j*1.76),538-146*j/60))
 line(f,n,n,rows,3.8,DARK)
 f.grid(n+' side',n,[[P(Vector(q)+Vector((0,o,0))) for o in (-4,4)] for q in rows],DARK)
 for j in (0,-1):
  q=Vector(rows[j]);f.make(n+' coupler'+str(j),n,[P(q+Vector(v)) for v in [(-7,0,-8),(7,0,-8),(7,0,8),(-7,0,8)]],[(0,1,2,3)],BRASS)
 if d!=120:return
 for s,side in ((1,'Left'),(-1,'Right')):
  n='Visor';lens=[(s*x,y,z) for x,y,z in [(0,-63,838),(22,-61,842),(44,-48,839),(35,-54,814),(21,-61,812),(11,-64,815),(3,-64,824)]]
  verts=[P(q) for q in lens+[(s*19,-67,829)]]
  f.make(n+side,n,verts,[(j,(j+1)%7,7) for j in range(7)],lambda j:C('619ab9' if j in (0,1,6) else '285778'))
  line(f,n+' temple'+side,n,[(s*44,-48,833),(s*49,-22,833),(s*48,4,829)],2.5,BRASS)
  n='Flight webbing';path=[(s*x,y,z) for x,y,z in [(44,-47,555),(55,-29,586),(68,-25,621),(75,-44,657),(71,-45,688),(63,-41,712),(62,-26,734),(58,0,744),(57,33,737),(51,56,724),(0,67,672)]]
  line(f,n+side,n,path[::2]+[path[-1]] if path[::2][-1]!=path[-1] else path[::2],10,DARK)
  n='Cold light';line(f,n+side,n,[(x,y+(-10 if y<0 else 10 if y>0 else 0),z+7) for x,y,z in path[4::2]],7,CYAN)
  n=side+' thigh inlay';f.grid(n,n,[[P((s*(46-21*(1-t)+u*(6+10*sin(t*pi))),-37-22*t,292+95*t+6*u)) for u in (-1,1)] for t in (0,.5,1)],DARK)
  n=side+' greave';ring(f,n,[(40,22,25,s*48,0),(105,26,29,s*48,0),(211,33,37,s*48,0),(245,32,36,s*48,0)],4,lambda i,j:BRASS if j in (0,3) else PEARL)
  line(f,n+' front plate',n,[(s*48,-32,62),(s*48,-44,153),(s*48,-45,236)],7,BARK)
  n=side+' shoe';ring(f,n,[(0,24,59,s*48,-32),(17,28,59,s*48,-31),(33,23,46,s*48,-19),(48,20,23,s*48,0)],4,lambda i,j:BARK if i==0 else BRASS)
  n='Ribbed hip inset';line(f,n+side,n,[(s*x,y,z) for x,y,z in [(83,-40,516),(50,-65,462),(18,-57,412)]],5,BARK)
 n='Flight webbing';line(f,n+' rear',n,[(0,67,672),(0,61,619),(0,72,506)],10,DARK)
 n='Cold light';line(f,n+' rear',n,[(0,75,678),(0,69,620),(0,67,573)],7.7,CYAN)
 n='Centre seam';line(f,n,n,[(0,-46,725),(0,-86,655),(0,-67,550),(0,-66,506)],1.9,BARK)
 # Retain exact connected source seat/sleeves at the far tier rather than
 # separate shells which opened a light leak across the crotch on the first cut.
 n='Wing sockets'
 for sign in (-1,1):
  for j in (0,1):
   x=sign*(44-18*j);y=83+21*j;z=715-15*j
   v=[P((x,y,z+10)),P((x+10,y-8,z)),P((x,y+3,z)),P((x-10,y-8,z)),P((x,y-23,z)),P((x,y,z-10))]
   f.make(n+str(sign)+str(j),n,v,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],BRASS,True)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);details(f,d);parts=f.parts;wings=[];caps=MID if d==40 else FAR
 skip={'Left feelers','Right feelers','Power coil'}
 if d==120:skip|={'Visor','Flight webbing','Cold light','Ribbed hip inset','Centre seam','Wing sockets'}|{side+' '+n for side in ('Left','Right') for n in ('shoe','greave','thigh inlay')}
 for o in old:
  name=o.name
  if name.endswith(' wing'):membrane(o,d);wings.append(o);continue
  if name in skip or not caps.get(name):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and name.endswith('hand'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and name not in ('Crown','Joined seat and folded trousers','Shoulders and continuous sleeves'))
  reduce(o,caps[name]);normalize(o);o['source_section']=name;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials['Watch light' if n=='Cold light' else 'Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o.select_set(True);print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S103 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*wings]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S103.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
