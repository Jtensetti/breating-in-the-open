"""Ice Hotel Hostess distance cuts: exact padded dress geometry, separate guide-light materials and tail clearance."""
from pathlib import Path
import bpy,bmesh,sys,math,json,hashlib
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import reduce,components,normalize,hull
from copy_lod_clips import copy_clips
from finish_fox import ease
from lod_211 import color
NEAR=ROOT/'rigged/S108.glb';EXPECTED='b2ef14d2d88323b1a02150f7dbce3017808f0508bf7bd52ddfb7dd921af990d7'
U=2130/900
P=lambda xyz:Vector(xyz)*U
C=lambda h:color(h)[:3]
RED=C('9d211f');DARK=C('64151b');BLACK=C('25171d');FOIL=C('93557b');CREAM=C('f9dfb4');GOLD=C('ffc71e');AMBER=C('ffba45');CYAN=C('4afaff');FUR=C('372321')
MID={'Eyes and brows':220,'Fitted jacket':240,'Gloss collar':300,'Muzzle and lips':200,'Nape and cheek ruff':340,'Nose':100,'Short tail':110,'Storm zip':100,'Throat':100,'Waxed belt':100}
FAR={'Eyes and brows':12,'Fitted jacket':50,'Muzzle and lips':30,'Nape and cheek ruff':52,'Nose':16,'Short tail':24,'Throat':12,'Waxed belt':20}
for side in ('Left','Right'):
 for n,mid,far in [('boot',150,0),('cheek locks',90,0),('forearm plate',110,0),('paw',110,22),('rescue strap',100,0),('round ear',100,20),('sleeve',175,48),('stocking',110,18),('platform guard',50,0)]:MID[side+' '+n]=mid;FAR[side+' '+n]=far

def line(f,n,src,rows,w,col):return ribbon(f,n,src,[P(x) for x in rows],w*U,col)
def ring(f,n,rows,num,col):
 return f.grid(n,n,[[P((x+w*sin(a),y-d*cos(a),z)) for a in [tau*j/num for j in range(num)]] for z,w,d,x,y in rows],col,True,True)
def skirtpoint(s,t,u,extra=0):
 a=u*pi;v=sin(t*pi*.5)**.77;w=115+51*v;d=99+36*v
 r=2*sin(12*a+t)+4.2*cos(t*tau*7)+extra;z=534-433*t+min(t*6,(1-t)*7,1)*abs(sin(a))*42
 fac=ease((493-z)/309)
 return Vector((s*(w+r)*sin(a)*(1+.09*fac),-(d+r)*cos(a)*(1+.21*fac),z))
def projected(rows,t,u,extra=0):
 ts,us,xy=rows
 i=next((k for k in range(len(ts)-1) if t<=ts[k+1]),len(ts)-2);j=next((k for k in range(len(us)-1) if u<=us[k+1]),len(us)-2)
 v=(t-ts[i])/(ts[i+1]-ts[i]);w=(u-us[j])/(us[j+1]-us[j]);a,b,c,d=xy[i][j],xy[i][j+1],xy[i+1][j+1],xy[i+1][j]
 q=a+w*(b-a)+v*(c-b) if v<=w else a+v*(d-a)+w*(c-d)
 n=Vector((q.x,q.y,0)).normalized();return q+extra*n

def coat(f,d):
 for sign,side in ((1,'Left'),(-1,'Right')):
  n=side+' dress panel';ts=[i/14 for i in range(15)] if d==40 else [0,.17,.4,.65,.82,1];us=[i/12 for i in range(13)] if d==40 else [i/6 for i in range(7)]
  xy=[[skirtpoint(sign,t,u)for u in us]for t in ts];rows=(ts,us,xy)
  f.grid(n,n,[[P(q)for q in row]for row in xy],lambda i,j: RED if (i+j//2)%4!=3 else DARK)
  n=side+' dress piping'
  # The chevrons remain immediately above the actual triangulated surface,
  # not the smooth high-resolution quilt, and follow the real skirt weights.
  for i in range(1,7 if d==40 else 4):
   t=i/(7 if d==40 else 4)
   us2=[k/12 for k in range(13)] if d==40 else [0,.5,1]
   pts=[projected(rows,t+.035*abs(sin(pi*u)),u,2.4)for u in us2]
   f.grid(n+str(i),n,[[P(q+Vector((0,0,x))) for x in (-1.9,1.9)]for q in pts],DARK)
  for k,u in enumerate((0,.21,.68,1)):
   tvals=[i/12 for i in range(13)] if d==40 else [0,.5,1]
   pts=[projected(rows,t,min(1,u+.05*t) if k in (1,2) else u,3)for t in tvals]
   f.grid(n+' seam'+str(k),n,[[P(q+Vector((sign*11*sin(pi*u+pi/2)*x,11*sin(pi*u)*x,0))) for x in (-.35,.35)]for q in pts],BLACK)
  n=side+' hem plate'
  for k,u in enumerate((.18,.82)):
   ts2=(.807,.866,.927,.993) if d==40 else (.807,.993)
   us2=(u-.058,u,u+.058) if d==40 else (u-.058,u+.058)
   f.grid(n+str(k),n,[[P(projected(rows,t,v,8))for v in us2]for t in ts2],CREAM)
   n2='Amber strips';p1=projected(rows,.852,u+.039,14);p2=projected(rows,.952,u+.039,14)
   f.grid(n2+side+str(k),n2,[[P(q+Vector((sign*2.7*x,0,0)))for x in (-1,1)]for q in (p1,p2)],AMBER)
  n=side+' foil insert';ts2=(.12,.25,.45,.66) if d==40 else (.12,.45,.66)
  f.grid(n,n,[[P(projected(rows,t,.21+.028*t+.067*u*sin(.26+t*pi*.81),6))for u in (0,1)]for t in ts2],lambda i,j:C(('93557b','678898','594577')[i%3]))
 # Back amber rails: retain every separated segment and the gap around tail.
 n='Amber strips'
 for z in range(129,526,51):
  if 353<=z<=449:continue
  q=[]
  for t in (0,.5,1) if d==40 else (0,1):
   zz=z+t*35;y=108+34*sin((534-z-t*35)/433*pi*.5)+5;y*=1+.21*ease((493-zz)/309);q.append((0,y,zz))
  f.grid(n+str(z),n,[[P((x,y,z))for x in (-3.8,3.8)]for _,y,z in q],AMBER)

def fittings(f,d):
 n='Glacier spectacles'
 for s,side in ((1,'Left'),(-1,'Right')):
  k=12 if d==40 else 6
  f.grid(n+side,n,[[P((s*26+(19+v)*cos(tau*j/k),-83,851+(12+v)*sin(tau*j/k)))for j in range(k)]for v in (-2.2,2.2)],GOLD,True)
  line(f,n+' temple'+side,n,[(s*44,-83,852),(s*61,-46,854),(s*73,-11,860)],2.3,GOLD)
 line(f,n+' bridge',n,[(-7,-83,851),(0,-86,855),(7,-83,851)],2.3,GOLD)
 for s,side in ((1,'Left'),(-1,'Right')):
  n='Cyan guidance';pts=[(s*69,-118,655),(s*89,-88,704),(s*103,-44,732),(s*105,1,740),(s*96,61,727),(s*73,99,695),(0,132,643)]
  pts=[(x,y+19*ease((y-53)/34) if y>0 else y,z)for x,y,z in pts]
  # Across shoulder the ribbon lies in the tangent of the body instead of vertical plane.
  f.grid(n+side,n,[[P((x+7*w,y,z))for w in (-1,1)]for x,y,z in pts],CYAN)
  rows=[]
  for i,q in enumerate(pts):
   a=Vector(pts[max(0,i-1)]);b=Vector(pts[min(len(pts)-1,i+1)]);v=(b-a).cross(Vector((1,0,0))).normalized()
   rows.append([P(Vector(q)+7*w*v) for w in (-1,1)])
  f.grid(n+' side arc '+side,n,rows,CYAN)
  n=side+' rescue strap';pts=[(s*58,-114,618),(s*73,-109,661),(s*89,-80,704),(s*99,-43,722),(s*106,0,732),(s*92,61,721),(s*69,96,690),(s*5,128,647)]
  f.grid(n,n,[[P((x+14*w,y,z))for w in (-1,1)]for x,y,z in pts],BLACK)
  n='Amber strips';pts=[(s*210,-72.2,487),(s*218,-81.2,526)];line(f,n+' cuff'+side,n,pts,2.4,AMBER)
  if d==120:
   n=side+' forearm plate';rows=[(466,39,42,190,-19),(523,56,61,185,-13),(568,52,55,178,-3)]
   f.grid(n,n,[[P((s*(x+w*sin(a)+14*ease((670-z)/150)),y-h*cos(a),z-10*ease((z-520)/52)))for a in [tau*j/5 for j in range(5)]]for z,w,h,x,y in rows],CREAM,True)
   n=side+' boot';ring(f,n,[(0,49,89,s*86,-29),(23,52,93,s*86,-29),(62,43,59,s*86,-8),(135,50,56,s*86,0)],4,lambda i,j:C('342527' if i==0 else '5a3732'))
 n='Cyan guidance';pts=[(0,132,644),(0,121,621),(0,99,595),(0,93,562)]
 f.grid(n+' back stem',n,[[P((x,y+19*ease((y-53)/34),z))for x in (-7,7)]for _,y,z in pts],CYAN)
 if d==120:
  n='Gloss collar';f.grid(n,n,[[P(((99+9*t)*sin(a),-(92+8*t)*cos(a),684+t*(97-16*cos(a))))for a in [.49+(tau-.98)*j/8 for j in range(9)]]for t in (0,.5,1)],lambda i,j:DARK if i==0 else RED)
  n='Storm zip';line(f,n,n,[(0,-118,510),(0,-105,585),(0,-127,617)],4,BLACK)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);coat(f,d);fittings(f,d);parts=f.parts;caps=MID if d==40 else FAR
 for o in old:
  n=o.name
  if not caps.get(n) or n.endswith('rescue strap'):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n.endswith('paw'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and n not in ('Eyes and brows','Short tail'))
  if d==120 and n.endswith('sleeve'):
   # Far forearm sleeve was visibly covered by the pale plate, but BVH showed intersections.
   # Recess its underlying radial contour towards the individually drawn forearm centre,
   # keeping the upper shoulder and glove join intact.
   sign=1 if n.startswith('Left') else -1;inv=o.matrix_world.inverted()
   for vert in o.data.vertices:
    x,y,z=o.matrix_world@vert.co/U*1000
    if z<572:
     t=ease((572-z)/10)*ease((z-447)/14);cx=sign*(190-(max(0,z-466)/102)*12+14*ease((670-z)/150));cy=-19+(max(0,z-466)/102)*16
     x=cx+(x-cx)*(1-.56*t);y=cy+(y-cy)*(1-.56*t)
     vert.co=inv@Vector((x,y,z))*U/1000
   o.data.update()
  reduce(o,caps[n]);normalize(o);o['source_section']=n;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();o.data.validate();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials[n if n in ('Cyan guidance','Amber strips') else 'Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o.select_set(True);print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S108 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S108.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
