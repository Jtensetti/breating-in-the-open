"""622 Winter Migration: navy grain coat, brown flight feathers and free tether."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp,copysign
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from bird_original_men import UNIT,taper,latch
from bird_women import TOES, STEP,spot
from bird_men import jacket
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/622.glb';EXPECTED='625c4e4c6cc384accc9cf92ffda310b17c2140c2b9d0f91959937762c7079da8';U=1000*UNIT[1]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-0.98))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
COL=[rgb(c) for c in ('412726','65311c','9c562d','ce8846','733e26','945336')]
GOLD=rgb('c99654');NAVY=rgb('22213a');TAN=rgb('c3965f');SCALE=rgb('e29a2e');TALON=rgb('17111e');CREAM=rgb('e5c193')
MID={'Bill':100,'Bound waist':135,'Brow and gaze':150,'Diagonal overlap':155,'Joined chest and wing roots':430,'Joined legs and scaled ankles':380,'Nape feathers':150,'Sash ribbons':140,'Storm collar':386,'Swept crest':200,'Tail fan -1':100,'Tail fan 0':100,'Tail fan 1':100,'Tether ring':95,'Throat and head':225}
FAR={'Bill':24,'Bound waist':0,'Brow and gaze':0,'Diagonal overlap':0,'Joined chest and wing roots':82,'Joined legs and scaled ankles':0,'Nape feathers':10,'Sash ribbons':0,'Storm collar':0,'Swept crest':0,'Tail fan -1':0,'Tail fan 0':0,'Tail fan 1':0,'Tether ring':0,'Throat and head':50}
for side in ('Left','Right'):
 for sec,k,l in [('coat hem',210,0),('coverts',132,0),('leg wraps',140,0)]:MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=64;FAR[side+' fan '+str(j)]=0
 for toe in TOES:MID[side+' '+toe]=64;FAR[side+' '+toe]=10
def vane(f,n,start,end,width,axis,bend,bands,tail=False,short=False):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();ts=((0,.42,.76,1) if short else (0,.26,.56,.8,1));rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  row=[]
  for side in (-1,1):
   q=v+side*r*ac;q.z+=r*.35
   if tail:
    af=min(1,max(0,(543-q.z)/300));q.z-=34*af;q.y+=12+19*af;q.x*=.94
   row.append(p(q))
  rows.append(row)
 f.grid(n,n,rows,lambda i,j:bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands)))])
def fit_plumage(f,d):
 if d==40:return
 dark,base,vanes,tip,coat,warm=COL
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=175+41*a;y=-37+75*a
   for j in range(2):
    start=(s*(145+14*a+10*j),y*.56,548-6-j*12);end=(s*(x+5*j),y+9*j,548-210-67*a+10*j+7*sin(13*a))
    vane(f,n,start,end,22,(s*.86,1,0),(s*(13+5*a),1,0),[base if j else dark,vanes,dark],short=True)
  n=side+' coverts'
  for j,i in ((0,1),(0,4),(1,3),(2,4)):
   a=i/5;x=91+29*a+j*13;y=-23+a*47
   vane(f,n,(s*x,y*.74,548+142-j*30-7*a),(s*(x+35+12*a),y*1.56,548+54-j*33-19*a),16,(.7*s,1,0),(s*11,-6,7),[coat,warm,vanes],short=True)
  n='Swept crest'
  for i in (3,10):
   q=i/14;start=(s*(6+31*q)*1.17,-34+34*q,836+25-31*q);end=(s*(9+47*q),131-46*q+7*sin(17*q),836+42-77*q+9*sin(31*q))
   vane(f,n,start,end,12,(s*(1-q),-.4*q,q),(s*11,8,12),[base,warm,CREAM],short=True)
  n=side+' coat hem'
  f.grid(n,n,[[p(taper(1,s,t,u)) for u in (0,.07,.29,.57,.76,.93,1)] for t in (0,.5,.92,1)],lambda i,j:GOLD if i==2 or j in (0,5) else NAVY)
  def grain(t,q):return p(taper(1,s,t,.76+q,8))
  f.grid(n,n,[[grain(t,q) for q in (-.009,.009)] for t in (.92,.72,.56,.45)],GOLD)
  for t in (.72,.61,.5):
   for j in (-1,1):
    f.make(n,n,[grain(t,0),grain(t-.067,j*.065),grain(t-.028,j*.036)],[(0,1,2)],GOLD)
  n='Storm collar'
  def collar(t,u):
   a=s*(pi*u+(.14+t*.29)*(1-u));w=46+t*33;dep=62-16*u+9*t;h=681+26*u+t*(31+30*sin(2.42*u))
   return p((w*sin(a),-dep*cos(a),h))
  f.grid(n,n,[[collar(t,u) for u in (0,.2,.4,.6,.8,1)] for t in (0,.55,1)],lambda i,j:CREAM if i else rgb('967557'))
  n=side+' leg wraps'
  f.grid(n,n,[[p((s*59+w*sin(a*tau/5),y-dep*cos(a*tau/5),z)) for a in range(5)] for z,w,dep,y in ((64,17,18,6),(118,25,26,12),(157,30,31,6),(193,37,37,2))],lambda i,j:rgb('704732') if (i+j)%2 else rgb('955d3f'),True)
 n='Joined legs and scaled ankles'
 def leg(z,w,dep,side,bag,a):
  x=59-19*min(1,max(0,(z-258)/214));y=4+9*exp(-((z-115)/32)**2)-11*exp(-((z-258)/58)**2);r=1+(.091 if bag else .015)*sin(6*a+z*.059)
  x=side*max(1.5,x+w*r*sin(a));y-=dep*r*cos(a)
  if 197<=z<=407:
   aa=min(1.,max(0.,(404-z)/99));x=copysign(max(1.5,59+(abs(x)-59)*(1+.03*aa)),x);y*=1+.02*aa;z-=max(0,(246-z)/49)*11
  return p((x,y,z))
 for side in (-1,1):
  f.grid(n,n,[[leg(z,w,dep,side,True,j*tau/6) for j in range(6)] for z,w,dep in ((430,45,54),(371,55,61),(258,62,67),(197,27,26))],TAN,True)
  f.grid(n,n,[[leg(z,w,dep,side,False,j*tau/4) for j in range(4)] for z,w,dep in ((10,11,14),(40,11,13),(115,16,18),(157,25,26))],SCALE,True)
 for back in (-1,1):
  f.grid(n,n,[[p((x,back*y,z)) for x in (-w,w)] for z,w,y in ((394,23,44),(448,44,55),(520,47,45))],TAN)
 n='Brow and gaze'
 for side in (-1,1):
  for dep,rad,color in ((-49,11,dark),(-53,7,rgb('ffae27')),(-56,4,TALON)):
   f.make(n,n,[p((side*(29+rad*cos(j*tau/5)),dep+rad*cos(j*tau/5)*.45,836+rad*sin(j*tau/5))) for j in range(5)],[tuple(range(5))],color)
 n='Bound waist'
 f.grid(n,n,[[p((82*sin(a*tau/8),-70*cos(a*tau/8),z)) for a in range(8)] for z in (513,546,575)],lambda i,j:rgb('59372a') if i else rgb('774c34'),True)
 f.grid(n,n,[[p((7+x,-78,551+z)) for x,z in ((-w,-h),(w,-h),(w,h),(-w,h))] for w,h in ((17,12),(12,7))],GOLD,True)
 n='Diagonal overlap';rows=jacket(0)
 f.grid(n,n,[[p(spot(rows,-.57+.82*t+1.07*q,563+128*t,9)) for q in (0,.08,1)]for t in (0,.5,1)],lambda i,j:GOLD if j==0 else NAVY)
 for j in range(4):
  h=579+29*j;x=-28+12*j
  f.grid(n,n,[[p(spot(rows,(x+dx)/80, h+dx*.17+dz,13)) for dx in (-15,15)]for dz in (-3,3)],GOLD)
 n='Sash ribbons'
 for j in range(2):
  def ribbon(t,u):
   v=2*u-1;r=1-(1-t)**3
   return p((-37-(22+19*j)*r+v*(14+5*r),-94-(106+8*j)*r+v*3,534-t*(160+58*j)+13*v*t))
  f.grid(n,n,[[ribbon(t,u) for u in (0,.18,1)] for t in (0,.55,.88,1)],lambda i,k:GOLD if k==0 or i==2 else rgb('9f3722'))
 n='Tether ring'
 f.grid(n,n,[[p((40+(12+w)*sin(a*tau/8),-102,521+(12+w)*cos(a*tau/8)))for a in range(8)]for w in (-3,3)],GOLD,True)
 f.grid(n,n,[[p((x+q,y,z))for q in (-5,5)]for x,y,z in ((25,-75,554),(40,-102,532))],rgb('59372a'))
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (0,3):
   a=j+(i-1.5)*.24
   vane(f,n,(a*20,66,542),(a*49,126,204+48*abs(a)),20,(1,0,0),(a*4,13,8),[dark,base,tip],tail=True,short=True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 fit_plumage(f,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n in ('Joined chest and wing roots','Joined legs and scaled ankles','Throat and head','Bill'):components(o,largest_only=True)
  else:components(o,limit=.001 if d==40 else .009)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.split()[-1] in TOES:
   inv=o.matrix_world.inverted()
   # Maintain source toe-tip ground while leaving the scales and toe pivot unchanged.
   floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor*ease((.04-q.z)/.04);v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'622 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'622.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
