"""S202 Saddler's Seal — reconstruct black/ivory fan, six hinged pendants,
trailing red ribbons and burgundy gold-edged split horse-motif coat."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,mix
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S202.glb';EXPECTED='bdb27bef4cae18f5248694a7e658fd789dd55e9e1ac82ba7754b3ae0338c255a'
U=1120/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Belt':155,'Brim':0,'Cheek scales':90,'Cross fastening':150,'Grasping tail':350,'Jacket body':280,'Riding collar':90,'Saddler fan':0,'Seat':75,'Skull':260,'Smile':95,'Tail scutes':75,'Throat':100,'Turban':0}
FAR={'Belt':16,'Brim':0,'Cheek scales':0,'Cross fastening':10,'Grasping tail':108,'Jacket body':0,'Riding collar':17,'Saddler fan':0,'Seat':20,'Skull':70,'Smile':10,'Tail scutes':0,'Throat':20,'Turban':0}
for side in ('Left','Right'):
 for sec,mid,far in [('boot shaft',0,0),('coat point',240,0),('drop 0',0,0),('drop 1',0,0),('drop 2',0,0),('eye',160,20),('hand',90,17),('leg',160,0),('leg embroidery',25,0),('ribbon',0,0),('shoe',0,0),('sleeve',180,0),('sleeve trim',50,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loft(f,n,rows,k,c,ex=1,fn=None):
 def xy(j,r):
  z,w,h,x,y=r;a=tau*j/k;cs=lambda v:math.copysign(abs(v)**ex,v)
  return p(x+w*cs(sin(a)),y-h*cs(cos(a)),z) if fn is None else fn(z,w,h,x,y,a)
 f.grid(n,n,[[xy(j,r) for j in range(k)]for r in rows],rgb(c) if isinstance(c,str) else c,True,True)
def rect(f,n,src,pts,col):
 f.make(n,src,[p(*v)for v in pts],[(0,1,2,3)],rgb(col))
def fan(f,d):
 n=24 if d==40 else 12
 def edge(u,v):
  a=(u-.5)*2.62;return p((98+114*v)*sin(a),44+41*cos(a)+6*cos(24*pi*u),762+(88+113*v)*cos(a))
 f.grid('Radial fan','Saddler fan',[[edge(j/n,v)for j in range(n+1)]for v in ((0,.45,1) if d==40 else (0,1))],lambda i,j:rgb('fff0cf' if (j//(n//12))%2 else '321c1b'))
 # Brass perimeter strip along measured rim, not a straight approximation.
 rows=[[edge(j/n,1),edge(j/n,.96)]for j in range(n+1)]
 if d==40:f.grid('Fan brass rim','Saddler fan',rows,rgb('c18c43'))
 if d==40:
  for j in range(13):
   q=j/12;f.grid('Fan radial rib','Saddler fan',[[edge(max(0,q-.0025),v),edge(min(1,q+.0025),v)]for v in (0,.5,1)],rgb('a47b48'))
 loft(f,'Brim',[(778,92,95,0,0),(804,108,113,0,0),(831,104,108,0,0),(880,111,113,0,0),(892,113,115,0,0)] if d==40 else [(778,92,95,0,0),(831,104,108,0,0),(892,113,115,0,0)],12 if d==40 else 6,'321c1b')
 # Red wrap has three diagonal passes; the two ribbons begin at its tied rear.
 rr=[(777,104,109,0,0),(789,112,118,0,0),(803,113,118,0,0),(817,109,117,0,0)] if d==40 else [(777,104,109,0,0),(817,109,117,0,0)]
 loft(f,'Turban',rr,14 if d==40 else 6,lambda i,j:rgb('a72b24' if i%2 else 'c63728'),fn=lambda z,w,h,x,y,a:p(w*sin(a),-h*cos(a),z+9*cos(a)))
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(3):
   a=1.31-i*.195;cx=s*212*sin(a);cy=44+41*cos(a);cz=762+201*cos(a);n=side+' drop '+str(i)
   # A gold suspension with independent pivot attaches each closed blue drop.
   ribbon(f,n+' chain',n,[p(cx,cy+6,cz+1),p(cx,cy-1,cz-34)],2*U,rgb('c18c43'))
   k=6 if d==40 else 4
   rs=[(cz-57,1,1,cx,cy),(cz-49,8,7,cx,cy),(cz-38,9,8,cx,cy),(cz-27,1,1,cx,cy)] if d==40 else [(cz-57,1.5,1.5,cx,cy),(cz-40,9,8,cx,cy),(cz-27,1,1,cx,cy)]
   loft(f,n,rs,k,lambda ii,j:rgb('94d8ed' if d==40 and j==0 else '365a85'))
  n=side+' ribbon'
  def strip(u,v):
   return p(s*(19+47*v)+38*(u-.5),133+31*v+6*sin(8*v+u),782-340*v+22*(u-.5)*s*v)
  vv=[i/8 for i in range(9)] if d==40 else (0,.35,.7,1)
  uu=(0,.13,.5,.87,1) if d==40 else (0,1)
  weights=[mix('ribbon'+('.L' if s>0 else '.R'),'ribbon_tip'+('.L' if s>0 else '.R'),ease((680-strip(u,v).z/U)/118)) for v in vv for u in uu]
  f.grid(n,n,[[strip(u,v)for u in uu]for v in vv],lambda i,j:rgb('c63728' if j in (0,2) else 'a72b24'),explicit=weights)
  if d==40:
   for u in (0,1):ribbon(f,n+' gold edge',n,[strip(u,v)for v in vv],1.3*U,rgb('eeaf53'))
   pts=[strip(.5,v)+Vector((0,3*U,0))for v in (.73,.82,.95)]
   ribbon(f,n+' embroidered stem',n,pts,1.8*U,rgb('eeaf53'))
   for v in (.78,.86,.92):
    for u in (.19,.81):ribbon(f,n+' leaf',n,[strip(.5,v)+Vector((0,3*U,0)),strip(u,v-.07)+Vector((0,3*U,0))],2.7*U,rgb('eeaf53'))
def rebuild(f,d):
 fan(f,d)
 for s,side in ((1,'Left'),(-1,'Right')):
  x=s*58
  n=side+' shoe'
  rs=[(0,42,73,x,-25),(6,46,76,x,-26),(11,45,76,x,-26),(26,45,71,x,-23),(36,43,67,x,-19),(47,36,47,x,-9),(57,32,39,x,-4),(68,31,34,x,0)]
  if d==120:rs=[rs[i]for i in (0,2,4,7)]
  loft(f,n,rs,10 if d==40 else 4,lambda i,j:rgb('68402a' if i==0 else '955426'),fn=lambda z,w,h,x,y,a:p(x+w*sin(a)-s*min(0,y-h*cos(a))*.16,y-h*cos(a),z))
  n=side+' boot shaft';rs=[(39,33,40,x,0),(58,29,39,x,0),(100,31,34,x,0),(137,35,37,x,0),(149,36,39,x,0),(158,39,41,x,0)] if d==40 else [(39,33,40,x,0),(100,31,34,x,0),(158,39,41,x,0)]
  loft(f,n,rs,10 if d==40 else 4,lambda i,j:rgb('a77a4a' if d==40 and i==len(rs)-2 else '543424'))
  if d==120:
   loft(f,side+' leg',[(45,24,28,x,0),(145,23,28,x,0),(185,52,55,x,0),(214,55,64,x,0),(301,54,64,x,0),(424,50,59,x*.81,0),(448,41,46,x*.76,0)],4,'741e22')
   loft(f,side+' sleeve',[(403,22,25,s*193,-13),(471,28,32,s*168,-5),(512,25,28,s*143,0),(562,57,59,s*126,0),(620,45,46,s*106,0),(642,11,11,s*88,0)],4,'741e22')
   ribbon(f,side+' narrow cuff trim',side+' sleeve trim',[p(s*179,-28,415),p(s*200,-28,414)],2.3*U,rgb('eeaf53'))
   n=side+' coat point'
   def panel(u,v):
    a=s*(.11+v*.23+u*(2.42-.35*v));q=3*sin(7*a)*v
    return p((95+47*v+q)*sin(a),-(88+38*v+q)*cos(a),439-v*(117+25*cos(2*a)-22*abs(sin(a))))
   # Each lobe independent, preserving the centre rear opening.
   uu=(0,.12,.32,.55,.78,1);vv=(0,.5,1)
   f.grid(n,n,[[panel(u,v)for u in uu]for v in vv],rgb('741e22'))
   for route in ([panel(u,1)for u in uu],[panel(0,v)for v in vv],[panel(1,v)for v in vv]):
    ribbon(f,n+' gold trim',n,route,2.3*U,rgb('eeaf53'))
   # Silhouette horse: barrel, lifted neck, pointed muzzle, four angled legs.
   def paint(u,v):return panel(u,v)+Vector((0,-3*U,0))
   aa=[(.055,.43),(.15,.43),(.19,.31),(.26,.26),(.27,.34),(.21,.41),(.2,.53),(.13,.56),(.08,.55),(.05,.52)]
   poly=[paint(u,v)for u,v in aa]
   f.make(n+' gold horse',n,poly,[tuple(range(len(poly)))],rgb('eeaf53'))
   for u in (.08,.13,.17,.21):
    ribbon(f,n+' horse leg',n,[paint(u,.51),paint(u+.025,.67)],2.3*U,rgb('eeaf53'))
 if d==120:
  loft(f,'Jacket body',[(402,100,86,0,0),(442,92,81,0,0),(485,80,78,0,0),(527,92,89,0,0),(578,98,93,0,0),(630,79,71,0,0),(649,61,57,0,0)],5,lambda i,j:rgb('521826' if j==0 else '741e22'))

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 rebuild(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.003 if d==120 else .001)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Jacket body','Left sleeve','Right sleeve','Left leg','Right leg','Throat','Skull'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S202 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S202.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
