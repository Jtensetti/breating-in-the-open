"""Signal in the Fog: separately skinned smoke shell and raised folding collar."""
from pathlib import Path
import sys,math,json,hashlib,bmesh,bpy
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,tagpart,bounded_uv,ribbon
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips
from lod_211 import color
NEAR=ROOT/'rigged/V104.glb';EXPECTED='077b3750d2900c73f576044292c9f5f1fec306b83e87b9a82507725c7a9a0be3'
from finish_fox import ease
U=1746/915
P=lambda p:Vector(p)*U
C=lambda h:color(h)[:3]
ROSE=C('a8204b');PINK=C('da3667');WINE=C('71182b');LINING=C('413640');SMOKE=C('635558');SILVER=C('b9ad9c');IVORY=C('f0d7b6');RED=C('c73438');SHADOW=C('191624');SKIN=C('30283e');INK=C('16121f');GOLD=C('ddad58')
MID={'Brow ridges':120,'Cerise skirt':180,'Cross wrap':56,'Face lining':60,'Fitted jacket':245,'Folding collar':220,'Freckles':0,'Head band':85,'Nape':70,'Night crown':180,'Porcelain':290,'Signal blaze':70,'Storm hood':118,'Waist yoke':78,'Wrap seam':72}
FAR={'Brow ridges':0,'Cerise skirt':0,'Cross wrap':16,'Face lining':0,'Fitted jacket':62,'Folding collar':0,'Freckles':0,'Head band':0,'Nape':12,'Night crown':32,'Porcelain':68,'Signal blaze':0,'Storm hood':30,'Waist yoke':10,'Wrap seam':0}
for i in range(3):MID['Fastening '+str(i)]=24;FAR['Fastening '+str(i)]=0
for side in ('Left','Right'):
 for n,m,fa in [('boot',120,0),('crescent',20,0),('cuff',40,0),('earpiece',80,0),('greaves',80,0),('hand',100,20),('heel',25,0),('leg',170,30),('lens',110,24),('seam',150,0),('shoe',120,0),('shoulder',40,0),('sleeve',135,40),('small ear',0,0),('storm sleeve',110,28),('translucent shell',216,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa

def line(f,n,source,coords,width,col):
 return ribbon(f,n,source,[P(q)for q in coords],width*U,col)

def details(f,d):
 if d!=120:return
 for s,side in ((1,'Left'),(-1,'Right')):
  # Exact original shell surface, broad pleat corners and outward fitted clearance.
  def shell(t,u):
   a=u*pi;drop=709-518*t+68*t*abs(sin(a))+9*t*cos(a);w=98+75*t*t+30*t**4;h=94+58*t
   x=s*(w*sin(a)+(.5-.5*cos(2*pi*t))*6*sin(5*a))
   y=-h*cos(a)+59*t*sin(a)**2;front=max(0,1-u*5);x+=s*front*(-28+108*t**.77);y-=front*8
   return x*(1+.105*ease((489-drop)/134)),y*(1+.28*ease((506-drop)/163)),drop
  n=side+' translucent shell'
  us=(0,.19,.39,.61,.836,1)
  ts=(0,.33,.66,1)
  f.grid(n,n,[[P(shell(t,u))for u in us]for t in ts],lambda i,j:C('6f6061' if j%3 else '93837d'))
  n=side+' seam'
  for u in (0,.836):line(f,n+str(u),n,[shell(t,u)for t in ts],2.65,LINING)
  line(f,n+' hem',n,[shell(1,u)for u in us],2.65,LINING)
  # Collar has original opening / lift weights sampled from exact separate left and right panels.
  n='Folding collar'
  def collar(t,u):
   a=.11+u*3.04
   return s*((67+10*t)*sin(a)+(-14+16*t)*(1-u)**8),-(85+10*t)*cos(a),691+62*t-15*cos(a)
  f.grid(n+side,n,[[P(collar(t,u))for u in (0,.17,.34,.5,.67,.83,1)]for t in (0,1)],lambda i,j:LINING if i==0 else SMOKE)
  # Round ear cups stay at 817 in the source draft. Head band bridges both.
  n=side+' earpiece'
  cs=(0,1,2,3);pts=[P((s*x,r*cos(tau*j/4),817+r*sin(tau*j/4)))for x,r in [(44,17),(56,12)]for j in cs]
  f.make(n,n,pts,[(j,(j+1)%4,(j+1)%4+4,j+4)for j in cs]+[tuple(range(4,8)),tuple(reversed(range(4)))],SILVER,True)
  n='Signal blaze'
  line(f,n+side,n,[(s*28,-46,821),(s*25,-49,813),(s*16,-53,805),(s*14,-51,789)],1.9,RED)
  # Sole, heel and high asymmetrically strapped silver boot use distinct source section provenance.
  n=side+' boot'
  f.grid(n,n,[[P((s*(34+1.07*w*sin(tau*j/6+pi/6)),-1.12*h*cos(tau*j/6+pi/6),z))for j in range(6)]for z,w,h in [(63,21,24),(114,24,28),(206,33,37),(259,34,37)]],lambda i,j:SILVER if i!=1 or j in (0,1,2,5) else C('938376'),True,False)
  n=side+' shoe'
  f.grid(n,n,[[P((s*(34+w*sin(tau*j/4)),y-h*cos(tau*j/4),z))for j in range(4)]for z,w,h,y in [(0,23,36,-65),(24,26,43,-50),(42,21,35,-12),(76,22,24,0)]],SILVER,True,True)
  n=side+' heel'
  f.grid(n,n,[[P((s*(34+w*sin(tau*j/4)),8-h*cos(tau*j/4),z))for j in range(4)]for z,w,h in [(0,10,10),(36,17,15)]],SMOKE,True,True)
  n=side+' crescent'
  line(f,n,n,[(s*(134+9*sin(t*4.8-.6)),-53,406+9*cos(t*4.8-.6))for t in (0,.5,1)],1.7,IVORY)
 n='Head band'
 # In-plane band sides are drawn as broad coherent silver ribbon rather than disconnected reduced fragments.
 pts=[(57*cos(a),1,817+77*sin(a))for a in (pi*j/9 for j in range(10))]
 line(f,n,n,pts,3.8,SILVER)
 # Solid opaque cerise dress remains visible through the actual blended shell.
 n='Cerise skirt'
 f.grid(n,n,[[P((w*sin(tau*j/8),-h*cos(tau*j/8),z))for j in range(8)]for z,w,h in [(442,91,70),(493,84,66),(568,60,48)]],lambda i,j:ROSE if j not in (2,6) else WINE,True,False)
 for i,(x,y,z) in enumerate([(48,-103,701),(-41,-110,634),(-54,-104,566)]):
  n='Fastening '+str(i)
  f.make(n,n,[P((x+xx,y-2,z+zz))for xx,zz in [(-12,-5),(12,-5),(12,5),(-12,5)]],[(0,1,2,3)],SILVER)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);details(f,d);parts=f.parts;wings=[];caps=MID if d==40 else FAR
 skip=set()
 for o in old:
  name=o.name
  if not caps.get(name):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and name.endswith('hand'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and name not in ('Porcelain','Left lens','Right lens','Fitted jacket','Storm hood'))
  reduce(o,caps[name]);normalize(o);o['source_section']=name;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials['Smoked rain shell' if n.endswith((' translucent shell',' storm sleeve')) else 'Hardware' if n.endswith((' earpiece',' shoe',' boot',' heel',' greaves')) or n.startswith('Fastening') or n=='Head band' else 'Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o['source_sections']=json.dumps({v:k for k,v in labels.items()});print('PART',d,n,len(o.data.loop_triangles),flush=True)
  if n.endswith((' translucent shell',' storm sleeve')):wings.append(o)
  else:o.select_set(True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=next(o for o in parts if o not in wings);bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V104 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*wings]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V104.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
