"""V112 Shaft Doctor: independent zipped coat panels and real turquoise alpha vest."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips,read,write
from lod_211 import color
from finish_fox import ease
TOP=[(445,78,59,0,0),(483,79,63,0,1),(525,73,58,0,0),(570,68,55,0,0),
     (605,69,55,0,0),(646,78,59,0,0),(684,86,61,0,0),(708,94,58,0,0),
     (721,80,54,0,0),(738,54,44,0,1),(755,35,34,0,0)]
from fox_men import ellipse
U=1890/910
P=lambda p:Vector(p)*U
C=lambda h:color(h)[:3]
NEAR=ROOT/'rigged/V112.glb';EXPECTED='da2c94ed01a74da317b7512bded53c69fe039197d2eb8e9172971caa9dbe79bb'
MID={'Azure sockets':145,'Carved mask':340,'Hood point':115,'Mask seat':62,'Nape and speckled head':180,'Pointed front overlap':140,'Rear skirt':140,'Red sweep':70,'Rinse seams':55,'Rolled hood':240,'Seat':50,'Snap placket':100,'White wrap coat':260,'Right swab bag':75}
FAR={'Azure sockets':24,'Carved mask':94,'Hood point':18,'Mask seat':24,'Nape and speckled head':48,'Pointed front overlap':22,'Rear skirt':0,'Red sweep':18,'Rinse seams':0,'Rolled hood':44,'Seat':12,'Snap placket':10,'White wrap coat':45,'Right swab bag':14}
for side in ('Left','Right'):
 for sec,mid,far in [('back zip',56,0),('front zip',56,0),('front skirt',180,32),('gauntlet',115,24),('hand',100,16),('side gusset',110,24),('trouser',75,20),('turquoise pockets',100,0),('turquoise shoulder',75,0),('turquoise waistcoat',230,0),('upper arm',145,26),('wash boot',170,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far

def fall(a,z,r=0):
 v=(483-z)/391;d=2*sin(8*a+v*1.4)+4*v*cos(11*a-v)
 x=(83+42*v+d+r)*sin(a);y=-(66+28*v+d+r)*cos(a)
 t=ease((505-z)/210);x*=1+.14*t;y*=1+.24*t
 f=ease((482-z)/35);x*=1+.11*f;y*=1+.25*f;y+=(1 if y>0 else -1)*20*f*ease(abs(y)/48)
 return x,y,z
def translucent(ob,m):
 ob.data.materials.clear();ob.data.materials.append(bpy.data.materials[m]);ob['alpha_fit']=True
 for p in ob.data.polygons:p.material_index=0
def rebuild(f,d):
 if d!=120:return
 n='Rear skirt'
 # The largest-island far reduction retained a detached hem/seam instead of
 # the actual back panel. Rebuild the continuous fitted source skirt.
 f.grid(n,n,[[P(fall(2.088+(tau-4.176)*u,z,1.5)) for u in (0,.25,.5,.75,1)] for z in (99,205,340,482)],C('fff5df'))
 for s,side in ((1,'Left'),(-1,'Right')):
  # Four original zip rails: use each independent named section and original motion weighting.
  for sec,a in [('front zip',1.06),('back zip',2.077)]:
   n=side+' '+sec
   pts=[P(fall(s*a,z,3))for z in (99,220,350,483)]
   ribbon(f,n,n,pts,3.8*U,C('8e7862'))
  # The source boot contour includes the extended front toe and sole tread.
  n=side+' wash boot'
  rr=[[(s*(56+w*sin(tau*j/6)-(y-h*cos(tau*j/6))*.13),y-h*cos(tau*j/6),z)for j in range(6)]for z,w,h,y in [(0,33,69,-33),(24,31,66,-31),(58,26,35,-7),(106,29,32,1)]]
  f.grid(n,n,[[P(x)for x in row]for row in rr],lambda i,j:C('79614d' if i==0 else 'eadcc6' if i==1 else 'b79c7c'),True,True)
  bottom=466 if s<0 else 489
  # True two-part front/back transparent shell; preserve 0.48 clear and 0.66 laminate.
  n=side+' turquoise waistcoat'
  def at(a,z,d=0):return P(ellipse(TOP,s*a,z,9+d))
  for q in (0,1):
   def surface(u,t):
    z=bottom+(717-bottom)*t;dart=.68*max(0,sin(pi*min(1,max(0,(z-576)/152))))**.4
    a=(.39+.09*sin(t*pi))*(1-u)+(pi/2-dart)*u if not q else (pi/2+dart)*(1-u)+pi*u
    return at(a,z)
   ob=f.grid(n+str(q),n,[[surface(i/3,t)for i in range(4)]for t in (0,.5,1)],(1,1,1));translucent(ob,'Rinsable turquoise')
  n=side+' turquoise shoulder'
  ob=f.grid(n,n,[[P((s*(51+u*56),-52+108*t,696+38*sin(pi*t)-13*u))for u in (0,1)]for t in (0,.5,1)],(1,1,1));translucent(ob,'Turquoise double ply')
  n=side+' turquoise pockets'
  for base,h in [(bottom+18,66),(bottom+104,67)]:
   ob=f.grid(n+str(base),n,[[at(.52+.62*u,base+t*h,8)for u in (0,1)]for t in (0,.75,1)],(1,1,1));translucent(ob,'Turquoise double ply')
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);rebuild(f,d);parts=f.parts
 caps=MID if d==40 else FAR;transparent=[]
 for o in old:
  n=o.name
  if not caps.get(n):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n.endswith('hand'):hull(o,rig)
  else:components(o,limit=.008 if d==40 else .018,largest_only=d==120 and n not in ('Carved mask','Azure sockets','Red sweep','White wrap coat','Nape and speckled head'))
  reduce(o,caps[n]);normalize(o);o['source_section']=n;parts.append(o)
  if 'turquoise' in n:o['alpha_fit']=True
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[x for x in bm.faces if x.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();bounded_uv(o)
  if not o.get('alpha_fit'):
   o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware' if n.endswith('zip') else 'Dyed surfaces'])
   for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o['source_sections']=json.dumps({v:k for k,v in labels.items()});print('PART',d,n,len(o.data.loop_triangles),flush=True)
  if o.get('alpha_fit'):transparent.append(o)
  else:o.select_set(True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=next(o for o in parts if o not in transparent);bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V112 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*transparent]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V112.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
  a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
  if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
