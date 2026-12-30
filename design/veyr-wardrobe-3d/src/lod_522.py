"""522 Stallion Handler: distance-fitted cropped coat, readable saddle flowers,
matching sleeve foliage, paired rigged reach and Hornfolk silhouette.
"""
from pathlib import Path
import math,sys,hashlib,json,bisect
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp,asin
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from m522 import profile,U as U0
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/522.glb';EXPECTED='1e4d20b72d64a1f21d33a7fab3f26655c9fae534e71edccac82597099626f34a';U=1000*U0

def p(x,y,t):return Vector((x*U,y*U,(926-t)*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
GREEN=rgb('303923');GOLD=rgb('daa75b');THREAD=rgb('b57b34');LAP=rgb('45442a');ORANGE=rgb('ea7835');LIGHT=rgb('f39141');HEART=rgb('963919');LEATHER=rgb('503027');OCHRE=rgb('c0843c')
MID={'Breastbone and abdomen':145,'Close ivory curls':590,'Crooked smile':26,'Cropped jacket':350,'Crow lines and walnut eyes':110,'Jacket hem and collar':140,'Leather belt':90,'Neck and face':300,'Palmette buckle':105,'Riding breeches seat':60}
FAR={'Breastbone and abdomen':36,'Close ivory curls':40,'Crooked smile':4,'Cropped jacket':0,'Crow lines and walnut eyes':12,'Jacket hem and collar':0,'Leather belt':24,'Neck and face':54,'Palmette buckle':14,'Riding breeches seat':16}
for side in ('Left','Right'):
 for n,m,fa in [('front sprig',95,0),('hand',100,24),('laced breeches',140,44),('outer sleeve vine',76,0),('ram horn',230,56),('riding boot',165,40),('saddle flower',190,0),('shoulder piping',55,0),('sleeve',160,0),('vine cuff',60,0),('welt and heel',115,10),('wrist',45,12)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
DIM=profile([(135,43,43,31),(154,48,48,34),(162,73,55,37),(174,97,61,39),(189,109,68,42),(207,111,74,45),(224,109,81,46),(241,105,82,45),(260,99,71,43),(278,92,69,41),(293,86,69,40),(311,82,70,41),(326,81,69,43),(343,85,69,47),(358,89,68,51)])

def edge(t):
 w,r,x,*_=DIM(t);return asin(x/w)
def coat(u,t):
 a=edge(t)+u*(tau-2*edge(t));w,r,*_=DIM(t);e=exp(-((t-314)/49)**2);d=e*(2.5*sin(6*a+.044*t)+1.4*cos(11*a-.079*t));c=cos(a)
 x=(w+d)*sin(a);y=2-(r+d)*c-13*exp(-((t-228)/36)**2)*max(0,c)**2-3*e*max(0,c)
 q=t-5*max(0,-c)*max(0,(164-t)/29)-16*max(0,(t-332)/26)*exp(-((pi-a)/.064)**2)
 z=926-q;z+=17*ease((652-z)/76);z-=14/U*ease((t-302)/52);return p(x*1.025,y*1.06,926-z)
US=(0,.018,.155,.325,.5,.675,.845,.982,1)
TS=(135,141,166,200,248,303,354,358)

def triangle_grid(f,name,src,us,ts,point,color,loop=False):
 rows=[[point(u,t) for u in us] for t in ts];n=len(us);verts=sum(rows,[]);faces=[]
 for i in range(len(ts)-1):
  for j in range(n if loop else n-1):
   a=i*n+j;b=i*n+(j+1)%n;c=b+n;d=a+n;faces.extend([(a,b,c),(a,c,d)])
 return f.make(name,src,verts,faces,color)

def lookup(u,t,us,ts,point,lift=0,axis=None):
 # Barycentric evaluation on the actual emitted two triangles, not the curved
 # high-detail pattern. This keeps painted ribbons and flowers on the cloth.
 u=max(us[0],min(us[-1],u));t=max(ts[0],min(ts[-1],t))
 i=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1));j=max(0,min(len(ts)-2,bisect.bisect_right(ts,t)-1));a,b=us[i:i+2];q,r=ts[j:j+2]
 x=(u-a)/(b-a);y=(t-q)/(r-q);A,B,C,D=point(a,q),point(b,q),point(b,r),point(a,r)
 P=(1-x)*A+(x-y)*B+y*C if x>=y else (1-y)*A+x*C+(y-x)*D
 if lift:
  vec=Vector((P.x,P.y,0)) if axis is None else P-axis(t);vec.z=0
  P+=vec.normalized()*lift
 return P

def strip(f,name,source,coords,fn,width,col):
 vv=[]
 for i,(x,t) in enumerate(coords):
  q=Vector(coords[min(i+1,len(coords)-1)])-Vector(coords[max(0,i-1)]);q=Vector((q.y,-q.x)).normalized()*width
  vv.extend([fn(x+q.x,t+q.y),fn(x-q.x,t-q.y)])
 return f.make(name,source,vv,[(j*2,j*2+1,j*2+3,j*2+2) for j in range(len(coords)-1)],col)

def leaf(f,name,source,fn,x,t,u,v,wide,col):
 q=Vector((v-t,x-u)).normalized()*wide;mx=(x+u)*.5;my=(t+v)*.5
 f.make(name,source,[fn(x,t),fn(mx+q.x,my+q.y),fn(u,v),fn(mx-q.x,my-q.y)],[(0,1,2),(0,2,3)],col)

def far(f):
 name='Cropped jacket';triangle_grid(f,name,name,US[1:-1],TS[1:-1],coat,GREEN)
 name='Jacket hem and collar'
 for u in (US[:2],US[-2:]):triangle_grid(f,name+str(u[0]),name,u,TS,coat,GOLD)
 for t in (TS[:2],TS[-2:]):triangle_grid(f,name+str(t[0]),name,US[1:-1],t,coat,GOLD)
 for s,side in ((1,'Left'),(-1,'Right')):
  def flowerpoint(x,t):
   a=pi-s*x/DIM(t)[0];u=(a-edge(t))/(tau-2*edge(t));return lookup(u,t,US,TS,coat,6)
  name=side+' saddle flower';strip(f,name+' stalk',name,[(37,350),(25,307),(27,270),(45,226)],flowerpoint,2.4,THREAD)
  for j,(x,t,u,v) in enumerate(((26,312,65,325),(27,270,62,254))):leaf(f,name+' stem leaf'+str(j),name,flowerpoint,x,t,u,v,4.0,GOLD)
  # Seven thickened petals retain the two warm orange markers seen above the saddle.
  for j in range(7):
   a=tau*j/7+.16;x=45+28*cos(a);t=226+28*sin(a)
   leaf(f,name+' petal'+str(j),name,flowerpoint,45,226,x,t,6.6,LIGHT if j%2 else ORANGE)
  f.make(name+' central disk',name,[flowerpoint(45+6*cos(tau*j/5),226+6*sin(tau*j/5)) for j in range(5)],[(0,1,2),(0,2,3),(0,3,4)],HEART)
  def frontpoint(x,t):
   a=s*(edge(t)+x/DIM(t)[0]);a%=tau;u=(a-edge(t))/(tau-2*edge(t));return lookup(u,t,US,TS,coat,5)
  name=side+' front sprig';strip(f,name+' stalk',name,[(13,348),(20,265),(35,178)],frontpoint,2.1,THREAD)
  for j,(x,t,u,v) in enumerate(((19,311,34,296),(23,223,45,192))):leaf(f,name+' leaf'+str(j),name,frontpoint,x,t,u,v,3.8,GOLD)
  # Distinct six-sided sleeve rings; the sleeve cuff is a separately skinned final ring.
  sd=profile([(182,11,14,103*s,0,.4),(190,22,23,105*s,0,.81),(204,29,31,108*s,0,.8),(224,32,39,109*s,1,1.01),(244,30,38,110*s,1,1.3),(256,29,35,111*s,1,1.44),(278,33,38,116*s,1,1.5),(299,31,34,121*s,2,1.6),(319,27,31,128*s,3,1.65),(331,29,32,s*131,1,2.6),(347,29,33,s*134,0,2.7),(368,30,34,139*s,-5,1.6),(389,27,31,s*145,-12,1.33),(411,23,27,s*148,-17,.9),(423,21,24,150*s,-21,.6),(438,22,25,s*153,-25,.7),(447,21,24,s*154,-27,.6)])
  def sleeve(u,t):
   w,h,x,y,m=sd(t);a=tau*u;d=m*(cos(6*a+.006*t)+.43*sin(4*a-.009*t)+.23*sin(12*a-.02*t));k=exp(-((t-331)/34)**2);v=(4.51*sin(3*a+.16*t)+1.28*cos(7*a-.1*t))*k;rad=d+v+2.2
   return p(x+(w+rad)*sin(a),y-(h+rad)*cos(a),t+k*6*sin(a*2-.092*t)-4*s*sin(a)*max(0,(t-400)/45))
  us=tuple(i/6 for i in range(7));ts=(182,224,299,347,412,445)
  name=side+' sleeve';triangle_grid(f,name,name,us[:-1],ts[:-1],sleeve,GREEN,True)
  name=side+' vine cuff';triangle_grid(f,name,name,us[:-1],ts[-2:],sleeve,GOLD,True)
  def vinepoint(x,t):
   a=(s*(1.18+x/32))%tau;return lookup(a/tau,t,us,ts,sleeve,4,lambda t:p(sd(t)[2],sd(t)[3],t))
  name=side+' outer sleeve vine';strip(f,name+' stalk',name,[(-6,413),(10,354),(2,319),(-4,287),(16,228)],vinepoint,2.2,THREAD)
  for j,(x,t,u,v) in enumerate(((4,380,25,350),(8,353,-16,326),(0,319,-24,291),(-2,287,17,249),(8,253,-11,230))):leaf(f,name+' leaf'+str(j),name,vinepoint,x,t,u,v,4.0,GOLD)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:far(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n.endswith(' welt and heel') or (d==120 and (n.endswith((' hand',' riding boot',' wrist')) or n in ('Close ivory curls','Palmette buckle'))):hull(o,rig)
  elif n in ('Breastbone and abdomen','Riding breeches seat') or n.endswith(('ram horn','laced breeches',' wrist')):components(o,largest_only=True)
  elif n.endswith('saddle flower') and d==40:pass
  else:components(o,limit=.008 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 # Align the independent welt/upper to the original floor without translating the ankle.
 for side in ('Left','Right'):
  boots=[o for o in parts if o['source_section'] in (side+' riding boot',side+' welt and heel')]
  floor=min((o.matrix_world@v.co).z for o in boots for v in o.data.vertices)
  for o in boots:
   inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor*ease((.20-q.z)/.20);v.co=inv@q
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if d==120 and n=='Riding breeches seat':
   inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z+=.011*ease((1.06-q.z)/.14);v.co=inv@q
  if d==120 and n.endswith((' riding boot',' welt and heel')):
   # The coarse convex boot must not spread a sampled brass buckle across a full calf.
   # Keep dark welt, leather vamp/shaft and cognac rim as separate dyed areas.
   attr=o.data.color_attributes.get('Color') or next(iter(o.data.color_attributes));
   for face in o.data.polygons:
    z=sum((o.matrix_world@o.data.vertices[v].co).z for v in face.vertices)/len(face.vertices)
    color=rgb('33251e') if z<.022 else rgb('62382d') if z>.49 else rgb('503027')
    for i in face.loop_indices:attr.data[i].color=(*color,1)
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'522 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'522.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
