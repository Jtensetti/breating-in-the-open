"""533 On Bread Day: gusset, open bread pouch, winter fold and independently rigged loaf."""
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
NEAR=ROOT/'rigged/533.glb';EXPECTED='c6125315437fd4124c4673482a0a18bb446bbf0a9be039c87b1a031027f49562'
U=1230/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
FIR,MOSS,LEAF,COPPER,BRICK,BIND,EDGE,LINEN,MILK,HAIR,LOAF=map(rgb,['354126','566038','d39944','c05d2e','944025','74321e','eeaa59','eac899','ffedcb','322017','bd6422'])
MID={'Cheeks and nose bridge':310,'Copper ticking':0,'Cropped fir jacket':360,'Curled crown':350,'Double bow and tails':160,'First winter return':0,'Gold grain on fir':140,'Joined seat and gathered legs':390,'Joined shoulders sleeves wrists and palms':440,'Neck':50,'Open bread pouch':0,'Round loaf':100,'Ruffled linen and pintucks':100,'Smile and eyes':180,'Waist binding':115}
FAR={'Cheeks and nose bridge':48,'Copper ticking':0,'Cropped fir jacket':65,'Curled crown':0,'Double bow and tails':25,'First winter return':0,'Gold grain on fir':0,'Joined seat and gathered legs':68,'Joined shoulders sleeves wrists and palms':72,'Neck':8,'Open bread pouch':0,'Round loaf':30,'Ruffled linen and pintucks':18,'Smile and eyes':18,'Waist binding':18}
for side in ('Left','Right'):
 for n,m,fa in [('ear',45,8),('horn',180,38),('fingers',80,14),('gathered undersleeve',90,24),('knit ribs and leather keeper',60,0),('plait',160,34),('short bell sleeve',170,38),('wooden clog and stocking',95,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
class BreadFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source in ('Copper ticking','First winter return','Open bread pouch'):
     explicit=[mix('hips','front',ease((538-Vector(v).z/U)/47)) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def sheet(u,t,d=0):
 roll=(1+.5*t)*cos(10*pi*u)
 return ((88+46*t)*u,-82-27*t-13*min(1,t*4)+(29+17*min(1,t*3))*u*u+roll+d,535-266*t+10*u*u)
def pouch(u,v):
 x,y,z=sheet(u*(.51-.037*v),.178+.351*v)
 return x,y+3-68*(1-u**4)*(1-v**5),z+14*v*u**4
def apron(f,d):
 n='Copper ticking';N=18 if d==40 else 6
 us=[j/N*2-1 for j in range(N+1)];ts=(0,.13,.25,.40,.65,.82,1) if d==40 else (0,.23,.5,1)
 f.grid(n,n,[[p(*sheet(u,t,-1.7+(6.5*max(0,1-abs(u)*2)*max(0,1-abs(t-.30)/.32) if d==120 else 0)))for u in us]for t in ts],lambda i,j:[COPPER,BRICK,EDGE,BRICK][j%4])
 n='First winter return'
 # Actual turn at the bottom, traced at its curved side edges; inside reserve remains separate from ticking.
 ts=(.987,1,1.015,1.006,.968,.92,.898) if d==40 else (.987,1.015,.898)
 ds=(-3.5,-4,-1,6,6,6,6) if d==40 else (-3.5,-2,7)
 f.grid(n,n,[[p(*sheet(u,t,delta))for u in us] for t,delta in zip(ts,ds)],lambda i,j:EDGE if i==0 else COPPER)
 n='Open bread pouch';us=(-1,-.83,-.65,-.42,-.22,0,.22,.42,.65,.83,1) if d==40 else (-1,-.65,0,.65,1)
 vs=(0,.055,.17,.35,.55,.75,.9,1) if d==40 else (0,.25,.65,1)
 f.grid(n,n,[[p(*pouch(u,v)) for u in us]for v in vs],lambda i,j:EDGE if i==0 else COPPER if j%3==0 else BRICK)
 if d==40:
  for s in (-1,1):ribbon(f,n+str(s),n,[p(*pouch(s,v)) for v in vs],1.3*U,BIND)
def far(f):
 n='Curled crown'
 def cap(a,b):
  rr=8+2*sin(5*a+4*b)
  return p((59+rr)*sin(a)*sin(b),5-(69+rr)*cos(a)*sin(b),819+(76+rr)*cos(b))
 def edge(a):return 1.81-.85*cos(a)+.11*sin(5*a)
 f.grid(n,n,[[cap(j*tau/8,.045+edge(j*tau/8)*t)for j in range(8)]for t in (0,.48,1)],HAIR,True,False)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' wooden clog and stocking'
  def pt(z,w,d,y,a):
   x=w*sin(a);y=y-d*cos(a)
   return p(s*(57+x-y*.12),y+x*.12,z)
  rows=((0,32,70,-38),(21,36,74,-38),(61,27,34,-5),(83,27,28,0),(166,26,28,0))
  f.grid(n,n,[[pt(*row,j*tau/4) for j in range(4)]for row in rows],lambda i,j:rgb('75422a') if i<2 else rgb('eac899'),True,True)
 n='Gold grain on fir'
 # Gold stem and two leaves, kept on rear jacket panel as broad pixel-scale marks.
 for s in (-1,1):
  ribbon(f,n+str(s),n,[p(s*x,y,z) for x,y,z in [(10,81,572),(20,79,602),(29,73,641)]],2.7*U,LEAF)
  ribbon(f,n+'branch'+str(s),n,[p(s*x,y,z) for x,y,z in [(19,83,601),(39,75,623)]],3*U,LEAF)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=BreadFit(rig,old);parts=f.parts
 apron(f,d)
 if d==120:far(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    if n.startswith('Joined') or n in ('Cheeks and nose bridge','Neck') or n.endswith((' horn',' ear')):components(o,largest_only=True)
    elif d==120 and (n=='Waist binding' or n.endswith('short bell sleeve')):components(o,largest_only=True)
    elif d==120 and n.endswith(('wooden clog and stocking',)):hull(o,rig)
    else:components(o,limit=.003 if 'plait' in n else .008)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if d==120 and n.endswith('wooden clog and stocking'):
      inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
        q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'533 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'533.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
