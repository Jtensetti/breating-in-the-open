"""543 Island Excursion — independent mantle corner, binding, low shell clasp and sea boots."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix,chain
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/543.glb';EXPECTED='e1d374133544e8f3aedd9b06fddc17fc4899da2883f9e9de1b81f130a0801a9f'
U=1235/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
BLUE,INK,GOLD,RED,BRICK,HAIR,LEAF,CAPE,EDGE,BOOT=map(rgb,['364f75','22344d','ebbc68','a63625','92291f','2a1c19','ffebad','eaa02a','cd791a','453324'])
MID={'Cheeks and nose bridge':340,'Curled crown':330,'Fringed tails':340,'Joined seat and gathered legs':370,'Joined shoulders sleeves wrists and palms':450,'Knotted jacket':185,'Leaf binding':0,'Lift cape':0,'Low shell clasp':150,'Neck':50,'Smile and eyes':170,'Standing collar':135,'Twisted sash':200}
FAR={'Cheeks and nose bridge':46,'Curled crown':0,'Fringed tails':0,'Joined seat and gathered legs':50,'Joined shoulders sleeves wrists and palms':68,'Knotted jacket':0,'Leaf binding':0,'Lift cape':0,'Low shell clasp':55,'Neck':8,'Smile and eyes':14,'Standing collar':24,'Twisted sash':0}
for side in ('Left','Right'):
 for n,m,fa in [('ear',34,8),('horn',120,32),('fingers',80,12),('boot and bindings',135,0),('boot welt',90,0),('jacket skirt',180,32)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
class ExcursionFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source in ('Lift cape','Leaf binding'):
      explicit=[]
      for v in coords:
       x,y,z=Vector(v)/U
       d='.L' if x>=0 else '.R'
       flare=ease((710-z)/166)
       tip=ease((-x+18)/198)*ease((581-z)/181)
       sleeve=ease((96-y)/118)*ease((698-z)/102)
       explicit.append({'chest':(1-flare)*(1-sleeve),'cape':flare*(1-tip)*(1-sleeve),'cape_tip':flare*tip*(1-sleeve),'wing'+d:sleeve})
    return super().make(name,source,coords,faces,col,closed,explicit)
def raw(u,t):
 a=.31+(tau-.62)*u+t**.63*(.98-1.92*u)
 reach=342-75*sin(a)+31*cos(a);z=732-t*reach-5*cos(a)
 flare=1-(1-min(1,t*5))**2;w=38+flare*124+78*t;d=37+76*flare+38*t
 fold=(4+14*t)*sin(9*a+2*t)*flare
 return Vector(((w+fold)*sin(a),-(d+fold)*cos(a)+16*t,z))
def fit(q):
 x,y,z=q
 return p(x*(1+.153*ease((716-z)/86)),y*(1+.214*ease((716-z)/91)),z)
def mantle(u,t,offset=0):
 q=raw(u,t);v=Vector((q.x,q.y-18,0)).normalized()
 return fit(q+v*offset)
def cape(f,d):
 n='Lift cape';N=32 if d==40 else 14
 us=[j/N for j in range(N+1)];ts=(0,.06,.09,.13,.2,.3,.45,.6,.76,.925,.97,1) if d==40 else (0,.09,.2,.45,.75,.925,1)
 f.grid(n,n,[[mantle(u,t)+(Vector((0,-2.5,9))*max(0,1-abs(u-.075)/.14)*max(0,1-t/.15) if d==120 else Vector()) for u in us]for t in ts],lambda i,j:EDGE if i in (len(ts)-2,) else CAPE)
 n='Leaf binding'
 # Same parametric hemline as original leaf-over-leaf embroidery. Broad pale
 # scallops retain direction across the long mantle; no independent overhang.
 f.grid(n,n,[[mantle(u,t,2.4) for u in us]for t in ((.915,.935) if d==40 else (.907,.943))],LEAF)
 if d==120:
  for i in range(10):
   u=(i+.45)/10
   for sign in (-1,1):
    vs=[mantle(u,.925,4),mantle(u+.018,.925+sign*.044,4),mantle(u+.006,.925+sign*.018,4)]
    f.make(n+' leaf'+str(i)+str(sign),n,vs,[(0,1,2)],LEAF)
 if d==40:
  for i in range(16):
   for s in (-1,1):
    ribbon(f,n+str(i)+str(s),n,[mantle((i+.15)/16+k*.004,.925+s*.012*k,2.9) for k in range(4)],2.3*U,LEAF)
def far(f):
 n='Curled crown'
 def cap(a,b):
  rr=12+4*sin(5*a+4*b)
  return p((63+rr)*sin(a)*sin(b),5-(69+rr)*cos(a)*sin(b),819+(76+rr)*cos(b))
 def edge(a):return 1.81-.85*cos(a)-.26*max(0,-cos(a))+.11*sin(5*a)
 f.grid(n,n,[[cap(j*tau/12,.045+edge(j*tau/12)*t)for j in range(12)]for t in (0,.33,.68,1)],HAIR,True,False)
 n='Twisted sash'
 f.grid(n,n,[[p(w*sin(j*tau/6),-h*cos(j*tau/6),z+3*sin(j*tau/3)) for j in range(6)]for z,w,h in ((516,96,81),(540,98,82),(568,90,76))],lambda i,j:RED if i==0 else BRICK,True,False)
 n='Fringed tails'
 for j in (0,1):
  def end(u,t):return p(50+u*(13+10*t)+(34-54*j)*t,-88-23*sin(2*t)-12*j+3*sin(u*8),541-(230-37*j)*t+4*sin(u*3))
  f.grid(n+str(j),n,[[end(u,t) for u in (-1,1)]for t in (0,.33,.67,.84,.875,.94,.975,1)],lambda i,k:GOLD if i in (3,5) else RED)
 f.make(n+' knot',n,[p(52+x,y,z) for z in (526,557) for x,y in ((-19,-99),(-19,-50),(19,-50),(19,-99))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],RED,True)
 n='Knotted jacket'
 for z in (594,647,690):
  f.grid(n+str(z),n,[[p(x,-62+.003*x*x,z+h)for x in (-19,19)]for h in (-2.5,2.5)],GOLD)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' boot and bindings'
  def pt(z,w,d,y,a):
   x=w*sin(a);y=y-d*cos(a)
   return p(s*(50+x-y*.12),y+x*.12,z)
  rows=((0,32,70,-38),(21,36,74,-38),(61,27,34,-5),(99,26,27,0),(174,35,38,0),(212,38,40,0))
  f.grid(n,n,[[pt(*row,j*tau/4) for j in range(4)]for row in rows],BOOT,True,True)
  n=side+' boot welt'
  f.grid(n,n,[[pt(z,37.5,39.5,0,j*tau/4)for j in range(4)]for z in (201,213)],rgb('b48858'),True,False)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=ExcursionFit(rig,old);parts=f.parts
 cape(f,d)
 if d==120:far(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    if n.startswith('Joined') or n in ('Cheeks and nose bridge','Neck') or n.endswith((' horn',' ear')):components(o,largest_only=True)
    elif d==120 and (n=='Standing collar' or n.endswith('jacket skirt')):components(o,largest_only=True)
    elif d==120 and n.endswith(('boot and bindings',)):hull(o,rig)
    else:components(o,limit=.004 if 'clasp' in n else .012)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if d==120 and n=='Standing collar':
      inv=o.matrix_world.inverted()
      for v in o.data.vertices:
        q=o.matrix_world@v.co;v0=Vector((q.x,q.y,0)).normalized();v.co=inv@(q+v0*.004)
    if d==120 and n.endswith('boot and bindings'):
      inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
        q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'543 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'543.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
