"""713 In the First Snowdrift — closed winter canvas and wool, split cape, cub brush and broad winter boots."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/713.glb';EXPECTED='9967b79297ca809003ff928f25b0a8e6bf98c0518d226a11a6ca4ef425f357ce'
from math import sin,cos,tau,pi,sqrt
from finish_fox import ease,chain,mix
U=1180/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Amber eyes':270,'Crown and ear tufts':380,'Cub head and neck':420,'Pointed hood':240,'Round cape clasp':52,'Snow overalls':195,'Split yellow cape':620,'Suspenders':125,'Tail vent button tab':40,'White-tipped brush':350}
FAR={'Amber eyes':24,'Crown and ear tufts':0,'Cub head and neck':100,'Pointed hood':42,'Round cape clasp':10,'Snow overalls':38,'Split yellow cape':0,'Suspenders':24,'Tail vent button tab':12,'White-tipped brush':0}
for side in ('Left','Right'):
 for n,m,fa in [('cuffed sleeve',230,40),('leg and cargo pocket',265,50),('patterned mitten',100,20),('paw',126,20),('snow boot',240,60),('stitched knee',76,18)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
class SnowFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source=='Split yellow cape':
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U;d='.L' if x>=0 else '.R'
      lateral=ease((abs(x)-69)/96)*ease((667-z)/102);fall=ease((627-z)/160)
      explicit.append({'chest':(1-lateral)*(1-fall),'hips':(1-lateral)*fall,'cape'+d:lateral})
    elif source.endswith('leg and cargo pocket'):
     d='.L' if source.startswith('Left') else '.R'
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U
      explicit.append(mix('hips','thigh'+d,ease((443+16-z)/95)*ease(abs(x)/32)) if z>319 else mix('shin'+d,'thigh'+d,ease((z-267+48)/96)))
    elif source=='White-tipped brush':
     explicit=[chain(['brush_%02d'%i for i in range(7)],(471-v.z/U)*7/(471-144)) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def cape(f,d):
 full=[(0,-90,654),(21,-95,648),(40,-99,634),(66,-97,609),(94,-91,586),(123,-80,565),(145,-61,548),(155,-42,534),(162,-22,516),(164,5,490),(170,25,460),(183,41,421),(184,53,404),(175,65,387),(154,80,367),(140,91,352),(145,99,344),(138,108,335),(111,120,340),(85,128,331),(54,136,316),(47,133,343),(42,129,367),(34,125,395),(26,121,420),(19,116,444),(10,111,462),(0,106,468)]
 indices=list(range(len(full))) if d==40 else [0,2,4,7,10,12,16,19,20,24,27]
 outline=[full[i] for i in indices]
 for s in (-1,1):
  def pt(i,t):
   x,y,z=outline[i]
   a=pi*(1-(1-indices[i]/27)**1.5)
   q=sin(pi*t)**.88
   x=x*t+sin(a)*86*(1-t)+sin(a)*q*(14+10*sin(a))
   y=y*t-cos(a)*74*(1-t)-cos(a)*q*18
   z=z*t+(678+6*sin(3*a))*(1-t)
   x*=1+.11*ease((abs(x)-58)/87)
   return p(s*x,y,z)
  f.grid('Cape '+str(s),'Split yellow cape',[[pt(i,t) for i in range(len(outline))] for t in ((0,.17,.34,.51,.68,.85,.98,1) if d==40 else (0,.56,1))],lambda i,j:rgb('e7a11c') if i==(6 if d==40 else 1) else rgb('e2940f'))
def ears(f):
 for s in (-1,1):
  rows=[(780,16,10,51,5),(798,30,17,55,5),(835,34,19,63,4),(875,22,13,74,3),(909,2,1,84,2)]
  f.grid('Ear '+str(s),'Crown and ear tufts',[[p(s*(x+w*sin(a*tau/4)),y-d*cos(a*tau/4)+min(w*.53,13)*sin(a*tau/4),z) for a in range(4)] for z,w,d,x,y in rows],lambda i,j:rgb('b3755e' if j==0 and i<3 else 'c65b21' if i<2 else '362326'),True,True)
def tail(f,d):
 rows=[(144,1,1,131),(171,17,18,130),(208,35,38,132),(251,49,50,134),(279,53,51,133),(314,55,52,129),(340,52,50,122),(377,44,45,112),(414,33,34,103),(443,27,28,85),(471,21,20,54)]
 if d==120:rows=[rows[i] for i in (0,2,4,6,8,10)]
 n=12 if d==40 else 6
 rs=[]
 for z,w,d,y in rows:
  y+=26*ease((471-32-z)/153)
  rs.append([p(w*sin(tau*i/n),y-d*cos(tau*i/n),z) for i in range(n)])
 f.grid('Brush','White-tipped brush',rs,lambda i,j:rgb('ffe7c0' if i<(4 if d==40 else 2) else 'c75a1d'),True,True)
def shells(f):
 def loft(name,part,rows,n,col,sign=0):
  from mathutils import Matrix
  R=Matrix.Rotation(sign*.14,3,'Z')
  grid=[]
  for z,w,d,x,y in rows:
   vs=[]
   for j in range(n):
    v=Vector((w*sin(j*tau/n),y-d*cos(j*tau/n),z))
    v=R@v if sign else v
    v.x+=x
    vs.append(p(*v))
   grid.append(vs)
  f.grid(name,part,grid,col,True,True)
 n='Cub head and neck'
 loft('Head',n,[(663,35,34,0,0),(714,28,33,0,-8),(748,70,62,0,-2),(781,67,65,0,3),(833,16,18,0,1)],6,lambda i,j:rgb('ffe7c0' if i<2 and j in (0,5) else 'c65b21'))
 f.grid('Muzzle',n,[[p(w*sin(a*tau/6),y,z+h*cos(a*tau/6)) for a in range(6)] for y,w,h,z in [(-40,36,24,754),(-83,23,17,751),(-110,9,7,751)]],rgb('fff3da'),True,True)
 f.grid('Nose',n,[[p(x,-115,z) for x in (-7,7)] for z in (751,758)],rgb('39242a'))
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' snow boot'
  loft(n,n,[(0,35,72,s*55,-34),(16,37,74,s*55,-34),(49,29,45,s*55,-16),(151,36,39,s*55,0)],6,lambda i,j:rgb('302523' if i==0 else '75402b'),s)
  n=side+' leg and cargo pocket'
  loft(n,n,[(103,26,29,s*55,0),(170,46,49,s*56,0),(267,47,52,s*55,-3),(394,49,62,s*48,2),(480,36,49,s*43,0)],6,rgb('537da0'))
  f.grid(n+' pocket flap',n,[[p(s*x,y,z) for x,y in [(60,-63),(102,-29)]] for z in (345,411)],rgb('476d8f'))
  n=side+' patterned mitten'
  loft(n,n,[(441,7,6,s*72,-82),(459,18,12,s*72,-82),(497,17,12,s*72,-82),(518,11,8,s*72,-82)],4,lambda i,j:rgb('aa3c29' if i==1 else 'ffe7c0'))
  ribbon(f,n+' cord',n,[p(s*x,y,z) for x,y,z in [(40,-84,679),(61,-112,612),(71,-82,515)]],4*U,rgb('aa3c29'))
  n=side+' cuffed sleeve'
  loft(n,n,[(430,19,23,s*124,-26),(495,35,39,s*118,-11),(611,36,43,s*84,1),(653,26,30,s*69,0)],5,rgb('537da0'))
 n='Round cape clasp';f.grid(n,n,[[p(r*cos(j*tau/5),y,668+r*sin(j*tau/5))for j in range(5)]for r,y in ((16,-98),(14,-106))],rgb('cc8f3e'),True,False)
 n='Suspenders'
 for s in (-1,1):
  ribbon(f,n+str(s),n,[p(s*x,y,z) for x,y,z in [(29,-68,542),(37,-66,603),(51,-47,651),(54,0,677),(45,51,644)]],8*U,rgb('554039'))
 n='Tail vent button tab';f.grid(n,n,[[p(x,123,z)for x in (-27,27)]for z in (472,503)],rgb('f3a927'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SnowFit(rig,old);parts=f.parts

 cape(f,d);tail(f,d)
 if d==120:ears(f);shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if n in ('Split yellow cape','White-tipped brush'):cap=0
    if d==120 and (n in ('Cub head and neck','Round cape clasp','Suspenders','Tail vent button tab') or n.endswith(('snow boot','patterned mitten','cuffed sleeve','leg and cargo pocket'))):cap=0
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Snow overalls','Pointed hood') else components(o,limit=.008 if d==120 and n!='Amber eyes' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'713 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'713.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
