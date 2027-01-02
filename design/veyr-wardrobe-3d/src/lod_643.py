"""643 On the Way to Swimming Lessons — vented oilskin, webbed feet, blue quay flap and rope sash."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/643.glb';EXPECTED='30a201a873644a501b795a6ea6ff05d7752fa5982d09b4bb9ba017385883affa'
from math import sin,cos,tau,pi,exp
from finish_fox import ease,chain
U=1090/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Back vented hem':220,'Front vented hem':220,'Cheeks':230,'Seat':80,'Oilskin':180,'Lower bill':90,'Upper bill':100,'Neck wrap':170,'Quay flap':190,'Reef knot':320,'Shoulder pin':36,'Swept crest':180,'Throat':65,'Tail fan -1':100,'Tail fan 0':80,'Tail fan 1':100}
FAR={'Back vented hem':0,'Front vented hem':0,'Cheeks':45,'Seat':12,'Oilskin':58,'Lower bill':18,'Upper bill':24,'Neck wrap':18,'Quay flap':0,'Reef knot':0,'Shoulder pin':6,'Swept crest':28,'Throat':12,'Tail fan -1':16,'Tail fan 0':12,'Tail fan 1':16}
for side in ('Left','Right'):
 for n,m,fa in [('eye',80,12),('ankle',130,16),('rolled knicker',175,64),('wing',180,32),('web',310,20),('hallux',32,8)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
 for i in range(5):MID[side+' flight '+str(i)]=64;FAR[side+' flight '+str(i)]=8
class SwimmerFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source.endswith(' web'):
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U;s=1 if source.startswith('Left') else -1;d='.L' if s>0 else '.R'
      dx=s*x-52;u=(dx*83/max(11,3-y)-9)/42
      explicit.append(chain(['toe_inner'+d,'toe'+d,'toe_outer'+d],1+u))
    if source in ('Back vented hem','Front vented hem'):
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U;d='.L' if x>=0 else '.R'
      if z<481:
       reach=ease((481-z)/49);along=ease((abs(y)-9)/52)
       explicit.append({'hips':1-reach,'side0'+d:reach*(1-along),('lap' if y<0 else 'back')+'0':reach*along})
      else:explicit.append(chain(['hips','spine','chest'],(z-481+18)/77))
    return super().make(name,source,coords,faces,col,closed,explicit)
def hem(f):
 for rear,tag in [(0,'Front'),(1,'Back')]:
  n=tag+' vented hem'
  def pt(t,u):
   a=pi*rear+u*(1.46+.109*t)
   z=313+(151*max(0,1-abs(u)**3)**2 if rear else 20*cos(a))
   w=99+27*(1-t)+3*sin(7*a)
   return p(w*sin(a),-.81*w*cos(a),z*(1-t)+t*501)
  f.grid(n,n,[[pt(t,u) for u in (-1,-.77,-.5,-.25,0,.25,.5,.77,1)]for t in (0,.12,1)],lambda i,j:rgb('d58b23') if i==0 else rgb('f8b92f'))
def flap(f):
 n='Quay flap'
 def cover(t,u):
  a=u*1.52
  return p(-(37+175*t)*cos(a),-(46+120*t)*sin(a),716-t**3.25*(103-26*u*u))
 f.grid(n,n,[[cover(t,u) for u in (-1,-.66,-.33,0,.33,.66,1)]for t in (0,.55,.92,1)],lambda i,j:rgb('edcf98') if i==2 else rgb('314b75'))
def reef(f):
 n='Reef knot'
 f.grid(n,n,[[p(w*sin(j*tau/10),-dep*cos(j*tau/10),z+8*sin(j*tau/10)) for j in range(10)] for z,w,dep in ((476,109,91),(505,109,91),(530,101,84))],lambda i,j:rgb('b48158') if i else rgb('edcf98'),True)
 for j in (0,1):
  f.grid(n,n,[[p(62+19*sin(3*t)+u*(12+t*8)-21*j,-90-19*t-8*j+3*cos(6*u),494-t*(174-33*j))for u in (-1,0,1)]for t in (0,.58,.91,1)],lambda i,k:rgb('ba4831') if i==1 else rgb('314b75' if j else 'edcf98'))
def plantar_web(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' web'
  def foot(t,u):
   return p(s*(52+t*(42*u+9)),3-t*(87-16*u*u-11*sin(pi*u)**2),max(0,1+16*(1-t)**3+4*t*cos(u*pi)**2-6.4))
  f.grid(n,n,[[foot(t,u) for u in (-1,-.5,0,.5,1)]for t in (.04,.35,.52,.70,1)],rgb('ac5536'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SwimmerFit(rig,old);parts=f.parts

 if d==120:hem(f);flap(f);reef(f);plantar_web(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Reef knot','Neck wrap','Oilskin','Cheeks') else components(o,limit=.0001 if any(x in n for x in ('flight','fan','web','hallux','eye')) else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'643 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'643.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
