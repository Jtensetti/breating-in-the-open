"""431 Harvest Dancer: individual double-layer diagonal weave, hood, sash and slippers.
The original five clips are copied byte-exact from the approved lunge rig."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix
from m431 import profile
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/431.glb';EXPECTED='18960fd893e42f033dfea661adcc48f935ba5b778accabdc95517c1c02fe1990'
U=2.015
UNDER='Long striped underskirt';OVER='Crossed and lifted overskirt';KNOT='Hip knot and fringed ends'
MASK='Pearl mask with raised brow';HOOD='Raised hood';FLOWER='Jacket back flower'
MID={'Broad folded side sash':250,UNDER:665,OVER:680,'Embroidered jacket':240,'Folded nape':100,'Head and ears':120,KNOT:200,FLOWER:120,'Laced bodice':300,MASK:450,HOOD:300,'Saffron neck wrap':130,'Seat of the dance skirt':80,'Shoulders and chest':180}
FAR={'Broad folded side sash':0,UNDER:0,OVER:0,'Embroidered jacket':50,'Folded nape':14,'Head and ears':24,KNOT:32,FLOWER:0,'Laced bodice':34,MASK:58,HOOD:64,'Saffron neck wrap':20,'Seat of the dance skirt':14,'Shoulders and chest':28}
for side in ('Left','Right'):
 for part,mid,far in [('brocade cuff',48,0),('dance slipper',100,24),('flowered cap sleeve',110,24),('leg',100,38),('linen sleeve',120,32),('speckled wrist and hand',0,0)]:
  MID[side+' '+part]=mid;FAR[side+' '+part]=far
# Linear colours correspond to the original dyed palette. Broader stripe bands at far distance.
STRIPE=((.625,.121,.034),(.83,.267,.079),(.96,.465,.198),(.99,.649,.36))
GOLD=(.92,.516,.12);AMBER=(.69,.294,.035);PETAL=(.79,.253,.057);GREEN=(.15,.282,.12)
SKIRT=profile([(325,58,55),(345,67,61),(375,84,71),(407,96,79),(448,99,81),(493,100,81),(565,102,79),(647,109,84),(716,112,89),(800,123,95)])
HEMLINE=profile([(0,653),(.06,704),(.17,655),(.26,581),(.395,666),(.49,712),(.502,648),(.63,596),(.73,630),(.86,592),(.94,548),(1,478)])
def cutpoint(u,v,outer):
 if outer:
  t=max(0,min(1,(v-.32)/.68));a=.516+.29*t*t+u*(tau+.512-.952*t-(.516+.29*t*t));h=HEMLINE(u)[0];z=327+v*(h-327)
  r=8+1.93*sin(13*a+.013*z)
 else:
  slit=max(0,min(1,(v-.31)*1.99))**.8;a=.476+slit*.26+u*(tau-slit*.775);h=790-82*max(0,cos(a+.45))**2+10*sin(3*a+.1)+8*cos(4*a);z=324+v*(h-324);r=0
 rx,ry,*_=SKIRT(z);amp=r+(1.6+2.4*(z-325)/480)*cos(a*15+.009*z)+1.2*sin(a*22-.008*z)+1.1*cos(a*7)
 x=(rx+amp)*sin(a);y=5-(ry+amp)*cos(a);zz=866-z+2
 k=ease((551-5-zz)/103);x*=1+.35*k;y*=1+.63*k
 if outer:x*=1.08;y*=1.13
 # Low spoke chords otherwise cut through the core. Keep a small extra
 # outer clearance in the far lap, avoiding the independent hanging knot.
 return Vector((x*U,y*U,zz*U))
def skirt(f,outer):
 n=OVER if outer else UNDER
 us=[0,.06,.17,.26,.395,.49,.502,.63,.73,.86,.94,1] if outer else [i/13 for i in range(14)]
 vs=(0,.38,.72,1)
 f.grid(n,n,[[cutpoint(u,v,outer) for u in us] for v in vs],lambda i,j:STRIPE[j%4])
 # Narrow hem band with a regular stripe rhythm, broad enough to be sampled.
 # Hem dye is carried by the broad stripe geometry; no coincident shell.
def sash(f):
 n='Broad folded side sash'
 def cloth(a,z,d=0):
  x,y,*_=SKIRT(z);v=(z-325)/480;amp=d+(1.6+2.4*v)*cos(a*15+.009*z)+1.2*sin(a*22-.008*z)+1.1*cos(a*7)
  return Vector(((x+amp)*sin(a)*U,(5-(y+amp)*cos(a))*U,(868-z)*U))
 N=8
 def fold(a,v):return cloth(a,326+v*(58-36*sin(a+.25)+5*sin(2*a+.42)),14+v*1.5)
 f.grid(n+' diagonal',n,[[fold(tau*j/N,v) for j in range(N)] for v in (0,.5,1)],lambda i,j:AMBER if i==0 else (.32,.022,.012),True,False)
 def belt(a,v):
  t=301+v*43+4*sin(2*a-.9);k=4*v+3*sin(pi*v)+2.5*sin(2*pi*v+3*a)
  return Vector(((61+k+9*v)*sin(a)*U,-(55+k+10*v)*cos(a)*U,(868-t)*U))
 f.grid(n+' belt',n,[[belt(tau*j/N,v) for j in range(N)] for v in (0,.5,1)],lambda i,j:GREEN if i==0 else GOLD,True,False)
 # The long connector follows the corrected upper sash path. Retain the
 # narrow outer end as a distinct visible hand-held-looking fabric anchor.
 # No attachment to the hands is introduced; all vertices follow the sash.
 f.grid(n+' connector',n,[[Vector(((x+w)*U,y*U,(868-z)*U)) for w in (-6,6)] for x,y,z in [(46,-48,316),(53,-82,325),(66,-116,348),(70,-126,365)]],AMBER)
def hand(f,s,d):
 side='Left' if s>0 else 'Right';n=side+' speckled wrist and hand'
 # Rings sampled from the actual original wrist, palm, bent knuckles and
 # fingertips. The first reduction kept only the wrist component; this
 # hand includes the 710 mm fingertip level and a tapering finger group.
 rings=[(990,258,1,29,25),(960,266,3,28,28),(915,282,-7,26,27),(875,288,-13,28,29),(834,290,-20,32,28),(795,280,-21,34,22),(765,281,-21,25,22),(720,260,-20,12,13)]
 if d==120:rings=[rings[i] for i in (0,2,4,7)]
 N=6 if d==40 else 4
 def point(a,z,x,y,w,h):
  # The thumb and knuckles remain broad while the fingertips curve inward.
  return Vector((s*(x+w*sin(a)),y+h*cos(a),z))
 f.grid(n,n,[[point(tau*j/N,*r) for j in range(N)] for r in rings],(.041,.019,.058),True,True)
 if d==40:
  # A separate broad crescent motif atop the palm faces the original back
  # of the hand. Two flat crescent segments are sufficient in this band.
  for i in range(3):
   a=-pi/2+i*pi/3;b=a+pi/3
   def dot(t,r):return Vector((s*(299+r*sin(t)),-49,850+r*cos(t)))
   f.make(n+' moon'+str(i),n,[dot(a,11),dot(b,11),dot(b,7),dot(a,7)],[(0,1,2,3)],GOLD)
 if d==120:
  n=side+' brocade cuff'
  f.grid(n,n,[[Vector((s*(249+w*sin(tau*j/4)),h*cos(tau*j/4),z)) for j in range(4)] for z,w,h in ((970,43,44),(1038,38,44))],GOLD,True,False)
def laces(f):
 n='Laced bodice';shape=profile([(222,72,76,0,-9),(229,73,76,0,-10),(237,70,75,0,-10),(250,67,69,0,-9),(272,60,55,0,-3),(298,55,47),(311,56,48),(323,60,50)])
 def point(t,s):
  w,h,x,y,_=shape(t);a=s*(.31-.025*(t-228)/14);p=x+(w+4.7)*sin(a);q=y-(h+4.7)*cos(a);z=t+9*max(0,(246-t)/24)*max(0,cos(a))**2
  return Vector((p*U,q*U-8,(868-z)*U))
 for i in range(5):
  for s in (-1,1):
   a,b=point(228+i*14,s),point(242+i*14,-s);width=Vector((2.3,0,0));f.make(n+' crossed lace '+str(i)+str(s),n,[a-width,a+width,b+width,b-width],[(0,1,2,3)],GOLD)
def flower(f):
 # Rear flower comprises a central petal, paired gold leaves and a short stem.
 # Position retained from the source jacket back, not an arbitrary emblem.
 n=FLOWER
 def pt(x,z):return Vector((x,158-42*abs(x/118)**1.4,z))
 f.make(n+' stem',n,[pt(-3,1195),pt(3,1195),pt(3,1284),pt(-3,1284)],[(0,1,2,3)],GOLD)
 for s in (-1,1):
  for k in (0,1):
   z=1218+31*k;x=35+20*k
   p=[pt(0,z),pt(s*x,z+28),pt(s*(x+14),z+36),pt(s*(x-13),z+9)]
   f.make(n+str(s)+str(k),n,p,[(0,1,2,3)],GREEN if k==0 else GOLD)
 for s in (-1,1):
  f.make(n+' bloom'+str(s),n,[pt(0,1280),pt(s*40,1305),pt(s*30,1338),pt(s*10,1317)],[(0,1,2,3)],PETAL)
 f.make(n+' centre',n,[pt(0,1280),pt(-7,1310),pt(0,1340),pt(7,1310)],[(0,1,2,3)],GOLD)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:
  skirt(f,False);skirt(f,True);sash(f);flower(f);laces(f)
 for side in (-1,1):hand(f,side,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  # The hand source includes tiny disconnected stardust and a displaced
  # island at the right shoulder. Keep only the anatomical component.
  if n.endswith('speckled wrist and hand'):
   components(o,largest_only=True)
   if d==120:hull(o,rig)
  elif d==120 and n.endswith('dance slipper'):hull(o,rig)
  elif n in (UNDER,OVER):components(o,limit=.02)
  elif n==MASK:components(o,limit=.006 if d==40 else .009)
  elif d==120 and (n.endswith(('brocade cuff','flowered cap sleeve')) or n=='Laced bodice'):components(o,largest_only=True)
  elif n in ('Left linen sleeve','Right linen sleeve','Folded nape','Head and ears','Seat of the dance skirt','Shoulders and chest'):components(o,largest_only=True)
  else:components(o,limit=.009 if d==40 else .025)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if d==120 and n==HOOD:
   for v in o.data.vertices:
    p=o.matrix_world@v.co;lift=ease((p.z-1.42)/.10)*ease((1.725-p.z)/.06);p.x+=math.copysign(.030*lift,p.x);p.y+=.004*lift*ease((.04-p.y)/.10);v.co=o.matrix_world.inverted()@p
  if n.endswith('dance slipper'):
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    p=o.matrix_world@v.co;p.z-=floor;v.co=inv@p
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'431 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'431.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
