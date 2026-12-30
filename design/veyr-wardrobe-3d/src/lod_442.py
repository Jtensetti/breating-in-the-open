"""442 Ferryman: asymmetric vine mantle, split linen trousers and crossed rope sandals.
Individually refit distance geometry with the existing distinct mantle and grip joints."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,exp,copysign
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix
from m442 import profile,U as U0
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/442.glb';EXPECTED='c99f5f2c2c2509a2dc55d420a144235b65a67aca6e26b75d2ad665c4a124a146'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
SKIN=(.043,.021,.047);VIOLET=(.051,.025,.062);DAMASK=(.083,.037,.081);GOLD=(.75,.44,.12)
CREAM=(.75,.53,.28);OAT=(.62,.35,.15);ROPE=(.55,.29,.094);BARK=(.20,.078,.03)
MID={'Chest knot':130,'Dark mask seat':115,'Folded ochre cowl':220,'Inlaid lenses':165,'Nape and speckled head':140,'Oval mask with two tactile crests':530,
'Raised ochre hood':380,'Right vine mantle':490,'Speckled torso':270,'Trouser seat':85,'Violet hip wrap':370,'Left hip knot and lozenge fringe':230}
FAR={'Chest knot':0,'Dark mask seat':16,'Folded ochre cowl':0,'Inlaid lenses':20,'Nape and speckled head':25,'Oval mask with two tactile crests':76,
'Raised ochre hood':48,'Right vine mantle':0,'Speckled torso':40,'Trouser seat':14,'Violet hip wrap':0,'Left hip knot and lozenge fringe':0}
for s in ('Left','Right'):
 for n,m,fa in [('bare arm',210,36),('bare calf',140,0),('crescent hand',0,0),('foot and toes',126,20),('plaited rope sandal',170,0),('split linen trousers',340,0),('tied linen vest',230,36)]:
  MID[s+' '+n]=m;FAR[s+' '+n]=fa
for n in MID:MID[n]=int(MID[n]*.84)
def hand(f,s,d):
 n=('Left' if s>0 else 'Right')+' crescent hand'
 # Explicit full palm and finger contour; all ring positions are from the
 # source wrist, knuckle and curled four fingertips.
 rows=[(452,134,-25,13,14),(468,136,-26,16,15),(486,137,-29,19,17),(504,135,-34,19,15),(519,133,-36,18,13),(539,128,-38,11,10),(546,125,-36,7,7)]
 if d==120:rows=[rows[i] for i in (0,2,4,6)]
 N=6 if d==40 else 4
 f.grid(n,n,[[p(s*(x+w*sin(j*tau/N)),y+h*cos(j*tau/N),z) for j in range(N)] for z,x,y,w,h in rows],SKIN,True,True)
 if d==40:
  npts=[p(s*(134+7*sin(a)),-46,483+7*cos(a)) for a in (-2.4,-1.2,0,1.2,2.4)]
  ribbon(f,n+' crescent',n,npts,[1.6,2.4,2.8,2.4,1.6],GOLD)
def cape(a,v,d=0):
 c=cos(a);h=sin(a)
 y=-(40+30*v+13*sin(pi*v)+d)*c+4*v*sin(a*7)
 x=31+50*h+v**.6*(8+73*h)+d*h
 z=151+5*h+v*(79+46*h+20*max(0,-c)**2)+v*7*sin(4*a+1.19)+v*4*cos(11*a)
 if c<0:y-=6.9*c*c*v;x-=11*c*c*v;z+=16*max(0,-c)*v
 y*=1+.29*ease((779-(926-z))/82);x*=1+.14*ease((x-62)/57)
 return p(-x,y,z)
def mantle(f):
 n='Right vine mantle';angles=[i*pi/7 for i in range(8)]
 f.grid(n,n,[[cape(a,v) for a in angles] for v in (0,.78,1)],lambda i,j:GOLD if i==1 else VIOLET)
 # Broad twig silhouette on the real shoulder panel, visible before and behind.
 for i,a in enumerate((.33,1.1,2.05,2.78)):
  r=.33 if i%2 else .54;sg=1 if a<pi/2 else -1
  f.grid(n+' sprig'+str(i),n,[[cape(a+sg*.105*t+q,.92-r*t,3.8) for q in (-.023,.023)] for t in (0,1)],GOLD)
  for t,sign in ((.55,(-1 if i%2 else 1)),):
   b=a+sg*.105*t;v=.92-r*t
   f.make(n+' leaf'+str(i)+str(t),n,[cape(b,v,4.2),cape(b+sign*.085,v-.06,4.2),cape(b+sign*.13,v-.15,4.2),cape(b+sign*.035,v-.08,4.2)],[(0,1,2,3)],GOLD)
def wrap(f):
 n='Violet hip wrap'
 def pt(a,v,d=0):
  c=cos(a-.571);h=sin(a-.571);q=(1-c)**.57;t=361+7*cos(a)+6*sin(3*a)+v*(49+65*abs(h)**1.39+18*q)
  w=69+26*v+v*7*abs(h)+d;r=52+22*v+d;e=.81-.19*v
  return p(w*copysign(abs(sin(a))**e,sin(a)),3-r*copysign(abs(cos(a))**e,cos(a)),t)
 f.grid(n,n,[[pt(j*tau/8,v,3+3*(i%2)) for j in range(8)] for i,v in enumerate((0,.32,.67,1))],lambda i,j:DAMASK if i%2 else VIOLET,True,False)
def trousers(f,s):
 n=('Left' if s>0 else 'Right')+' split linen trousers'
 spec=profile([(383,29,41,38,5,.9),(411,34,48,40,4,1.22),(446,44,54,43,4,1.73),(489,48,60,48,5,2.45),(539,49,60,53,4,2.73),(589,48,58,56,1,2.52),(625,49,58,59,1,3.31),(653,46,55,64,0,3.62),(702,50,59,70,2,3.37),(739,53,61,73,4,3.4),(779,56,64,75,5,3.88)])
 def pt(j,u,t,d=0):
  gap=.007+.407*max(0,(t-611)/168)**.84;a=j*pi+gap+(pi-2*gap)*u+.17
  w,h,x,y,m=spec(t);q=exp(-((t-645)/46)**2)
  r=d+m*(sin(10*a+.013*t)+.47*sin(7*a-.031*t)+.24*cos(13*a+.045*t))
  r+=q*(3.46*sin(2*a+.064*t)+1.53*cos(4*a-.101*t))
  z=t+q*6*sin(a*3+.07*t)+((t-385)/394)**4*(8*cos(a*3)+5*sin(a*5))
  return p(s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z)
 for j in range(2):
  f.grid(n+str(j),n,[[pt(j,u,t,3) for u in (0,.33,.67,1)] for t in (386,490,611,700,779)],lambda i,k:CREAM if i!=3 else OAT)
def sandal(f,s):
 n=('Left' if s>0 else 'Right')+' plaited rope sandal'
 def foot(x,y,z):return p(s*(76+x-.163*y),y+.163*x,z)
 f.grid(n+' sole',n,[[foot(x*w,y,z) for x,z in ((-1,909),(1,909),(1,925),(-1,925))] for y,w in ((-111,9),(-84,33),(-22,28),(31,12))],BARK,True,True)
 for sg in (-1,1):
  coords=[foot(sg*26,-42,913),foot(sg*11,-38,871),foot(-sg*15,-8,863),foot(-sg*19,21,914)]
  ribbon(f,n+' rope'+str(sg),n,coords,[5,6,6,4],ROPE)
def cowl_knot(f):
 n='Folded ochre cowl'
 def pt(a,j):
  c=cos(a);h=sin(a);x=52+18*j;y=47+15*j;r=3*sin(3*a+2*j)+2*cos(5*a+j)
  zz=125+17*j+27*max(0,c)**2.1+25*max(0,-c)**2.61+5*sin(2*a+2*j)
  k=ease((abs((x+r)*h)-23)/40)
  return p((x+r)*h*(1+.1*k),-(y+r)*c*(1+.1*k),zz+16-18*k)
 f.grid(n,n,[[pt(j*tau/8,k) for j in range(8)] for k in (0,1,2)],lambda i,j:(.55,.21,.046) if i else (.77,.35,.08),True,False)
 n='Chest knot'
 f.grid(n+' knot',n,[[p(x+w*sin(j*tau/4),y+h*cos(j*tau/4),z) for j in range(4)] for x,y,z,w,h in ((0,-73,268,9,10),(0,-73,282,16,14),(-10,-73,290,9,8))],CREAM,True,True)
 ribbon(f,n+' end',n,[p(-10,-73,289),p(-19,-72,298),p(-32,-54,324)],[13,10,2],CREAM)
def fringe(f):
 n='Left hip knot and lozenge fringe'
 f.grid(n+' knot',n,[[p(43+w*sin(j*tau/4),-77+w*.8*cos(j*tau/4),z) for j in range(4)] for z,w in ((385,12),(403,23),(421,11))],VIOLET,True,True)
 for j in (0,1):
  def pt(u,v):
   w=12+15*sin(v*1.72);x=42-8*j+20*v+w*u+3*cos(5*v)
   t=409+(221-110*j)*v+13*u*v+v*v*8*cos(4*u+2*j)
   y=-73-10*j-4*sin(pi*v)-16*(1-v)**4+4*cos(8*u-1.6*v)+3.6*u
   y-=32*ease((926-401-4-(926-t))/112)
   return p(x,y,t)
  f.grid(n+' drop'+str(j),n,[[pt(u,v) for u in (-1,0,1)] for v in (0,.4,.82,1)],lambda i,k:GOLD if i==2 else DAMASK if j==0 else VIOLET)
  for v in (.23,.56):
   # Single broad lozenge on the actual sagged flag surface.
   coords=[pt(u,t)+Vector((0,-4,0)) for u,t in ((0,v-.045),(.38,v),(0,v+.045),(-.38,v))]
   f.make(n+' lozenge'+str(j)+str(v),n,coords,[(0,1,2,3)],GOLD)
def calf(f,s):
 n=('Left' if s>0 else 'Right')+' bare calf'
 # Underneath opaque trousers the hidden upper thigh is omitted. Retain
 # a continuous lower leg with an actual ring at the knee.
 rows=[(587,58,0,19,23),(650,65,2,24,28),(735,72,5,26,32),(833,76,0,16,20),(899,76,-6,21,28)]
 rr=[]
 for t,x,y,w,h in rows:
  row=[]
  for j in range(4):
   a=tau*j/4;xx=s*(x+w*sin(a));yy=y-h*cos(a);z=926-t
   xx=s*64+(xx-s*64)*(.87+.13*ease((161-z)/60));yy*=1-.15*ease((z-98)/80)
   row.append(p(xx,yy,t))
  rr.append(row)
 f.grid(n,n,rr,SKIN,True,False)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:
  mantle(f);cowl_knot(f);fringe(f)
  wrap(f)
  for s in (-1,1):
   trousers(f,s);sandal(f,s);calf(f,s)
 for s in (-1,1):hand(f,s,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n in ('Oval mask with two tactile crests','Right vine mantle','Inlaid lenses') or n.endswith(('plaited rope sandal','foot and toes')):
   components(o,limit=.008 if d==40 else .018)
  elif n in ('Speckled torso','Trouser seat','Nape and speckled head','Dark mask seat') or n.endswith(('bare arm','bare calf')):
   components(o,largest_only=True)
  elif d==120 and n=='Raised ochre hood':components(o,largest_only=True)
  else:components(o,limit=.009 if d==40 else .03)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if d==120 and n=='Raised ochre hood':
   for v in o.data.vertices:
    p=o.matrix_world@v.co;lift=ease((p.z-1.62)/.12)*ease((1.91-p.z)/.06);p.x+=math.copysign(.012*lift,p.x);v.co=o.matrix_world.inverted()@p
  if n.endswith('split linen trousers'):
   inv=o.matrix_world.inverted()
   side=1 if n.startswith('Left') else -1
   for v in o.data.vertices:
    q=o.matrix_world@v.co;center=side*(.156-.076*ease((q.z-.32)/.78));w=(.10 if d==40 else .14)+(.04 if d==40 else .06)*ease((1.10-q.z)/.15)
    q.x=center+(q.x-center)*(1+w);q.y=.01+(q.y-.01)*(1+w);v.co=inv@q
  if n.endswith('bare calf'):
   inv=o.matrix_world.inverted();side=1 if n.startswith('Left') else -1
   for v in o.data.vertices:
    q=o.matrix_world@v.co;center=side*(.156-.076*ease((q.z-.32)/.78));w=(.16 if d==40 else .2)*ease((q.z-.27)/.17)+(0 if d==40 else .20)*ease((q.z-.49)/.19)
    q.x=center+(q.x-center)*(1-w);q.y=.01+(q.y-.01)*(1-w);v.co=inv@q
  if n.endswith('plaited rope sandal'):
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    p=o.matrix_world@v.co;p.z-=floor;v.co=inv@p
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'442 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'442.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
