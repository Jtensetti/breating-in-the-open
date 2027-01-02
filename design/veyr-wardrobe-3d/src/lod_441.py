"""441 Listening for the Bells. Fitted column, swept robe, leaf mantle and listening face."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau,pi,sqrt,exp
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix,chain
from m441 import profile
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/441.glb';EXPECTED='4a3190537707fde0efa8c0662a01f27a0e357f792aadfe029e17c46608d28a8f'
U=1.97
NAVY=(.018,.023,.054);DARK=(.011,.014,.037);BLUE=(.03,.041,.095);PIP=(.065,.08,.144)
GOLD=(.947,.694,.337);THREAD=(.539,.352,.171);FLAX=(.768,.604,.44);SILK=(.023,.091,.1);JADE=(.082,.188,.171)
BONE=(.847,.665,.423);GLAZE=(1.,.871,.694);GASKET=(.479,.283,.138);EYE=(.004,.009,.017);IRIS=(.138,.847,1.0)
SKIN=(.03,.023,.063)
UNDER='Column skirt';OVER='Sweeping robe overlap';CAPE='Leaf edged shoulder panel';HOOD='Lowered hood'
MID={'Ankles':100,'Bare crown and throat':200,'Bell clasp':86,'Fitted robe':260,'Gathered throat wraps':220,'Inset eyes':210,
'Knot and fringed ends':240,HOOD:370,'Mask gasket':80,'Pierced porcelain mask':620,'Sea green sash':145,'Six horn toggles':210,'Starlit crown':70}
FAR={'Ankles':36,'Bare crown and throat':48,'Bell clasp':12,'Fitted robe':70,'Gathered throat wraps':40,
'Knot and fringed ends':34,HOOD:0,'Mask gasket':16,'Sea green sash':28}
for side in ('Left','Right'):
 for part,mid,far in [('bell slipper',106,24),('crescent hand',160,26),('ear',66,8),('flaring sleeve',185,32),('speckled arm',78,18)]:
  MID[side+' '+part]=mid;FAR[side+' '+part]=far
def p(x,y,z):return Vector((x*U,y*U,(923-z)*U))
def fitpoint(x,y,z,n):
 k=ease((605-z)/103)
 if n in (UNDER,OVER,'Six horn toggles'):
  x*=1+.32*k;y*=1+.75*k
  if n==OVER:x*=1.09;y*=1.13
 elif n==CAPE:
  x*=1+.12*ease((-x-48)/58);y*=1+.24*ease((741-z)/50)
 return Vector((x*U,y*U,z*U))
class Listening(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
  if source in (UNDER,OVER,'Six horn toggles'):
   explicit=[]
   for v in coords:
    x,y,z=Vector(v)/U;d='.L' if x>=0 else '.R'
    if z<610:
     front=ease((65-y)/130);f=ease((560-z)/76);hem=ease((375-z)/90)
     weights={'hips':1-f,'panel'+d:f*front,'vent'+d:f*(1-front)} if f<1 else {'panel'+d:front*(1-hem),'drop'+d:front*hem,'vent'+d:(1-front)*(1-hem),'edge'+d:(1-front)*hem}
    else:weights=chain(['hips','spine','chest'],(z-610)/40.5)
    explicit.append({k:w for k,w in weights.items() if w>0})
  elif source==CAPE:explicit=[mix('chest','mantle',ease((-v.x/U-42)/64)*ease((780-v.z/U)/46)) for v in map(Vector,coords)]
  elif source in ('Pierced porcelain mask','Inset eyes'):explicit=[{'head':1.} for v in coords]
  return super().make(name,source,coords,faces,col,closed,explicit)
folds=profile([(313,51,46,0,1.9),(338,58,51,1,1.7),(383,73,64,3,2.1),(418,79,71,6,2.4),(484,83,70,6,2.7),(587,87,74,5,3.8),(686,94,83,4,4.2),(738,99,87,4,4.8),(815,104,89,6,5.3),(869,109,91,9,5.7)])
def robe(a,t,d=0):
 w,r,y,m,_=folds(t);q=d+m*(sin(a*16+.002*t)+.47*cos(a*7-.005*t)+.24*sin(a*22-.008*t))
 return ((w+q)*sin(a),y-(r+q)*cos(a),923-(t+(t/856)**6*(6*sin(a*5)-9*cos(2*a))))
def column(f,d):
 N=24 if d==40 else 9;ts=(312,338,383,418,484,587,686,738,815,863,867) if d==40 else (312,418,587,738,867)
 def point(a,t):return fitpoint(*robe(a,t),UNDER)
 f.grid(UNDER,UNDER,[[point(tau*j/N,t) for j in range(N)] for t in ts],lambda i,j:THREAD if i==len(ts)-2 and d==40 else DARK,True,False)
def overlap(f,d):
 us=(0,.06,.12,.19,.28,.37,.45,.53,.62,.71,.79,.87,.94,1) if d==40 else (0,.12,.28,.45,.62,.79,.94,1)
 vs=(0,.17,.34,.51,.7,.86,1) if d==40 else (0,.32,.67,1)
 def point(u,v,dd=0):
  a=-3.20+u*3.21+.23*sin(v*pi)*sin(pi*u);end=545+248*sin(pi*(.005+.952*u))**.89;t=323+(end-323)*v
  a-=max(0,(t-541)/282)**1.7*1.52*u**2;q=11.4+3.4*sin(11*a+.02*t)+2*cos(23*a+.043*t)+dd
  return fitpoint(*robe(a,t,q),OVER)
 # Preserve original independent skirt surfaces, with a small extra distance
 # allowance against the coarse base polygon chords where layers overlap.
 f.grid(OVER,OVER,[[point(u,v,1.8 if d==40 else 4) for u in us] for v in vs],BLUE)
 for j,u in enumerate((0,1)):
  f.grid(OVER+' edge'+str(j),OVER,[[point(u+(1-2*u)*w,v,2.5 if d==40 else 5) for w in (0,.018)] for v in vs],THREAD)
 f.grid(OVER+' hem',OVER,[[point(u,v,2.5 if d==40 else 5) for u in us] for v in (.985,1)],THREAD)
guide=profile([(0,-15,-84,191,.4),(.1,-49,-68,238,1),(.2,-79,-60,301,1),(.3,-110,-54,343,1),(.4,-141,-30,369,1),(.5,-150,8,388,1),(.57,-137,50,365,1),(.66,-93,67,334,1),(.78,-28,83,304,1),(.90,42,70,266,1),(1,94,30,213,1)])
def cape(f,d):
 us=[i/20 for i in range(21)] if d==40 else [i/7 for i in range(8)];vs=(0,.17,.34,.55,.75,1) if d==40 else (0,.22,.62,1)
 def at(u,v,off=0):
  x,y,t,*_=guide(u);a=pi*(1.17*u-.068);k=sin(v*pi);rx=-59*sin(a);ry=-55*cos(a);rz=147+15*cos(a)
  puff=(28+7*sin(11*u+v))*k+4*sin(32*u+v)*v+off+22*exp(-((u-.492)/.155)**2-((v-.155)/.185)**2)
  return fitpoint(rx+(x-rx)*v-sin(a)*puff,ry+(y-ry)*v-cos(a)*puff,923-(rz+(t-rz)*v-7*k),CAPE)
 panel=f.grid(CAPE,CAPE,[[at(u,v) for u in us] for v in vs],BLUE)
 tree=BVHTree.FromPolygons([v.co for v in panel.data.vertices],[tuple(poly.vertices) for poly in panel.data.polygons])
 def surface(u,v):
  p=at(u,v,3);q,no,i,dst=tree.find_nearest(p/1000);r=Vector((q.x,q.y,0)).normalized()
  return (q+r*.0022)*1000
 f.grid(CAPE+' gold hem',CAPE,[[surface(u,v) for u in us] for v in (.965,1)],THREAD)
 for u in ([.055+i*.07 for i in range(13)] if d==40 else [.09,.25,.41,.57,.73,.89]):
  a=surface(u,.91);b=surface(min(.99,u+.025),.75);c=surface(min(.99,u+.042),.60)
  ribbon(f,CAPE+' stem',CAPE,[a,b,c],[2.1,1.5,.9],GOLD)
  for sign in (-1,1):
   tip=surface(max(.003,min(.997,u+sign*.025)),.77);base=surface(u,.88);mid=(tip+base)/2
   f.make(CAPE+' leaf',CAPE,[base,mid+Vector((0,0,3.5)),tip,mid-Vector((0,0,3.5))],[(0,1,2,3)],FLAX)
def mask(f,d):
 def face(x,t,off=0):
  v=(70-t)/55;q=x/(36*(1+.19*v));z=max(0,1-v*v-q*q);r=exp(-((t-84)/26)**2-(x/6)**2)
  return p(x,-32-7*v+5*q*q-31*sqrt(z)-3.4*r-off,t)
 n='Pierced porcelain mask'
 def pt(u,v,lower,s):
  k=max(0,min(1,(u-.17)/.62));t=75.7-11.4*k+(1 if lower else -1)*8*sin(pi*k)**.81
  target=122 if lower else 17;t=t+(target-t)*v
  w=36*(1+.19*(70-t)/55)*sqrt(max(0,1-((70-t)/55)**2))
  return face(s*u*w,t)
 for s in (-1,1):
  for lower in (False,True):
   us=(0,.17,.48,.79,1);vs=(0,.55,1)
   f.grid(n+str(s)+str(lower),n,[[pt(u,v,lower,s) for u in us] for v in vs],BONE)
  def eye(u,k,off=0):
   return face(s*(5.8+22*u),75.7-11.4*u+(k-.5)*16*sin(pi*u)**.81,off)
  en='Inset eyes';f.make(en,en,[eye(u,k,-1) for u,k in ((0,.5),(.5,0),(1,.5),(.5,1))],[(0,1,2,3)],EYE)
  q=eye(.5,.5,.5);f.make(en+' glint',en,[q+Vector((0,-1,5)),q+Vector((4,-1,0)),q+Vector((0,-1,-5)),q+Vector((-4,-1,0))],[(0,1,2,3)],IRIS)
 for i in range(3):
  t=60-i*8.45;w=33-i*3.1
  ribbon(f,n+' brow ridge',n,[face(w*j,t-14.9*(1-j*j)**.78,1.4) for j in (-1,-.5,0,.5,1)],2.3,GLAZE)
def low_hood(f):
 N=8
 def at(a,v):
  k=sin(pi*v);g=(1-cos(a))/2;r=44+37*v+9*k+2.1*sin(5*a+2*v)+6-8*(1-g)**4
  y=-(r+9+4*g)*cos(a)+7
  t=125+v*(37+34*g)+24*abs(cos(a))**4+7*(1-g)-7*k+21
  return p(r*sin(a)-14*(1-g)**4,y,t)
 f.grid(HOOD,HOOD,[[at(tau*j/N,v) for j in range(N)] for v in (0,.25,.63,1)],lambda i,j:BLUE if i==1 else NAVY,True,False)
def toggles(f):
 n='Six horn toggles'
 for t in (238,271,356,411,469,531):
  if t<290:y=-(64 if t<250 else 50)-6;z=923-t
  else:_,y,z=robe(0,t,13)
  f.make(n,n,[fitpoint(x,y,z+dz,n) for x,dz in ((-18,-3),(18,-3),(18,3),(-18,3))],[(0,1,2,3)],FLAX)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Listening(rig,old);parts=f.parts
 # All near-derived skirt and mantle pieces use original parametric profiles
 # and original weight field instead of a generic character substitute.
 column(f,d);overlap(f,d);cape(f,d)
 if d==120:mask(f,d);toggles(f);low_hood(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR).get(n,0)
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  components(o,limit=.008 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section']
  if n.endswith('bell slipper'):
   # Preserve the original ground plane after collapse changes toe/sole height.
   floor=min((o.matrix_world@v.co).z for v in o.data.vertices);inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[x for x in bm.faces if x.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();o.data.validate()
  bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles()
 stats={}
 for o in parts:stats[o['source_section']]=stats.get(o['source_section'],0)+len(o.data.loop_triangles)
 total=sum(stats.values());print('LOD',d,total,stats,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'441 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'441.glb'
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
