"""V111 Air Surveyor: fitted asymmetrical Skeld sleeves, independent translucent wing pairs and abbreviated flight gear."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,membrane,ribbon
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
from finish_fox import ease
from wing_cuts import pivot
NEAR=ROOT/'rigged/V111.glb';EXPECTED='483d73deb0cad7b3a7d4e265bbc348ca31462706d1e954dbf2400cfa2afb7c5d'
U=1775/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Altimeter':100,'Brows and mouth':155,'Cheeks and nose bridge':235,'Combed hair':105,'Crown':200,'Field jacket':390,'Joined seat and folded trousers':480,'Left chart pouch':120,'Nape':50,'Pollen':25,'Profile':90,'Shoulders and continuous sleeves':700,'Side locks':120,'Topknot':170,'Vented stock':160,'Wing sockets':150}
FAR={'Altimeter':0,'Brows and mouth':12,'Cheeks and nose bridge':45,'Combed hair':0,'Crown':24,'Field jacket':90,'Joined seat and folded trousers':110,'Left chart pouch':0,'Nape':12,'Pollen':0,'Profile':18,'Shoulders and continuous sleeves':128,'Side locks':12,'Topknot':0,'Vented stock':0,'Wing sockets':0}
for side in ('Left','Right'):
 for sec,mid,far in [('feelers',0,0),('hand',100,16),('leg straps',85,10),('shoe',200,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far

def details(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  for j in (range(3) if d==40 else (0,2)):
   n=side+' feelers'
   ts=(0,.25,.5,.75,1) if d==40 else (0,.5,1)
   pts=[Vector((s*(29+j*5),-30,851-j*8)).lerp(Vector((s*(79+5*j),-27-9*j,889-j*31)),t)+Vector((0,0,sin(t*pi)*(22+j*2))) for t in ts]
   ribbon(f,n+str(j),n,[p(*v)for v in pts],[(1.45-.67*t)*U for t in ts],rgb('ad7840'))
  if d!=120:continue
  # The pale low boot is a closed four-spoke shape with a true flat sole and
  # gaiter cuff. Original proportions retain forward toe and contrast welt.
  n=side+' shoe'
  rows=[(0,29,60,-34),(13,35,66,-28),(30,28,47,-18),(52,24,28,-1),(96,35,40,1)]
  f.grid(n,n,[[p(s*(49+x-y*.17),y,z)for x,y in [(-w,c-h),(w,c-h),(w,c+h),(-w,c+h)]]for z,w,h,c in rows],lambda i,j:rgb('594639' if i in (0,3) else 'e6d3bc'),True,True)
  # Four original root positions, solid projecting bosses, exact chest lock.
  for j in range(2):
   n='Wing sockets';base=pivot('V111',s,j,0);x,y,z=base
   coords=[(x,y+3,z),(x-10,y-4,z),(x,y-4,z+12),(x+10,y-4,z),(x,y-4,z-12),(x,y-31,z)]
   f.make(n+str(s)+str(j),n,[p(*q)for q in coords],[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],rgb('ac692e'),True,explicit=[{'chest':1}]*6)
 if d!=120:return
 n='Topknot'
 f.grid(n,n,[[p(w*sin(tau*j/6),y-h*cos(tau*j/6),z)for j in range(6)]for z,w,h,y in [(865,31,34,27),(893,39,39,35),(916,11,15,34)]],lambda i,j:rgb('d5c6b7' if j%3 else 'a18d7d'),True,True)
 n='Vented stock'
 f.grid(n,n,[[p(w*sin(tau*j/8),-h*cos(tau*j/8),z)for j in range(8)]for z,w,h in [(711,51,43),(746,60,54),(773,64,56)]],lambda i,j:rgb('76675e' if i==1 and j in (2,6) else 'eedfcc'),True,False,explicit=[{'chest':1}]*24)
 n='Altimeter'
 # Rigid brow-mounted sight, profile/opaque lens without dressing it as emission.
 x,y,z=21,-62,844;k=5
 f.grid(n,n,[[p(x+w*sin(tau*j/k),y0,z+h*cos(tau*j/k))for j in range(k)]for y0,w,h in [(-52,12,12),(-69,8,10)]],lambda i,j:rgb('ad7840'),True,True,explicit=[{'head':1}]*10)
 n='Left chart pouch'
 pts=[(x,y,z)for x,y,z in [(126,-49,593),(170,-49,593),(170,-49,661),(126,-49,661),(126,1,593),(170,1,593),(170,1,661),(126,1,661)]]
 f.make(n,n,[p(*q)for q in pts],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],lambda i:rgb('87613f' if i==4 else '594639'),True,explicit=[{'upper_arm.L':1}]*8)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);details(f,d);parts=f.parts;wings=[];caps=MID if d==40 else FAR
 skip={'Left feelers','Right feelers'}

 for o in old:
  name=o.name
  if name.endswith(' wing'):membrane(o,d);wings.append(o);continue
  if name in skip or not caps.get(name):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and name.endswith('hand'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and name not in ('Topknot','Crown','Brows and mouth','Profile','Wing sockets','Left chart pouch','Field jacket','Joined seat and folded trousers','Shoulders and continuous sleeves','Left shoe','Right shoe','Left leg straps','Right leg straps','Altimeter','Vented stock'))
  reduce(o,caps[name]);normalize(o);o['source_section']=name;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o.select_set(True);print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V111 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*wings]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V111.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
