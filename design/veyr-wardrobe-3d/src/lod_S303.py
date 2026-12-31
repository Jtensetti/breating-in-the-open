"""Pear Grafter distance cuts — balloon sleeves, golden pears, stripe rosette and four authored translucent membranes."""
from pathlib import Path
import sys,math,json,hashlib,bmesh,bpy
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,tagpart,bounded_uv,membrane,ribbon
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips
from lod_211 import color
from finish_fox import ease
NEAR=ROOT/'rigged/S303.glb';EXPECTED='5fdbdb19474369e5a4e686e68cac64345d2d7a473534ad33e0c99723373e0082'
U=1636/900;P=lambda xyz:Vector(xyz)*U;C=lambda h:color(h)[:3]
CREAM=C('ffe8c9');WHITE=C('fff4de');HAIR=C('e4d1b4');GREEN=C('303b28');DARK=C('45482d');BARK=C('573026');RUST=C('9e3024');STRAW=C('f8c56d');RED=C('c44125');YELLOW=C('e8a437');GOLD=C('dca658');SKIN=C('c68559')
MID={'Brows and mouth':220,'Cheeks and nose bridge':280,'Collar':100,'Combed hair':180,'Crown':390,'Joined seat and folded trousers':630,'Nape':90,'Pollen':60,'Shoulders and continuous sleeves':790,'Vest sprigs':120,'Wing sockets':160}
FAR={'Brows and mouth':12,'Cheeks and nose bridge':42,'Collar':22,'Nape':10,'Shoulders and continuous sleeves':155,'Joined seat and folded trousers':145}
for side in ('Left','Right'):
 for n,mid,far in [('hand',100,20),('shoe',200,0),('pear spray',120,0),('lacing',0,0)]:MID[side+' '+n]=mid;FAR[side+' '+n]=far

def ring(f,n,rows,spokes,col):
 return f.grid(n,n,[[P((x+w*sin(a),y-h*cos(a),z)) for a in [tau*j/spokes for j in range(spokes)]]for z,w,h,x,y in rows],col,True,True)
def line(f,n,src,rows,w,col):return ribbon(f,n,src,[P(q)for q in rows],w*U,col)
def trim(f,d):
 n='Striped girdle';rows=[(482,109,84,0,2),(500,109,81,0,1),(524,103,79,0,1),(545,92,76,0,0),(561,86,74,0,0),(574,85,73,0,0),(590,82,72,0,0),(604,83,74,0,0),(615,85,77,0,0)]
 shades=(RUST,STRAW,RED,CREAM,RED,YELLOW,RED,RUST)
 if d==120:rows=[rows[j]for j in (0,2,4,6,8)];shades=(RUST,STRAW,RED,YELLOW)
 k=20 if d==40 else 8
 f.grid(n,n,[[P((x+w*sin(tau*j/k),y-h*cos(tau*j/k),z))for j in range(k)]for z,w,h,x,y in rows],lambda i,j:shades[i],True,False)
 n='Rosette';k=16 if d==40 else 10
 def spoke(a,r,j):return P((57+r*sin(a),-87-6*(j%2)+.32*r*sin(a),537+r*cos(a)))
 for j in range(k):
  a=tau*j/k;b=tau*(j+1)/k
  f.make(n+str(j),n,[spoke(a,9,j),spoke(a,49,j),spoke(b,49,j),spoke(b,9,j)],[(0,1,2,3)],STRAW if j%2 else RED)
 # Low centre boss, fixed to the hips, gives the radial petals continuous attachment.
 f.make(n+' centre',n,[P((57,-104,537))]+[P((57+16*sin(tau*j/6),-94,537+16*cos(tau*j/6)))for j in range(6)],[(0,j+1,(j+1)%6+1)for j in range(6)],RUST)
 if d==40:ring(f,n,[(509,16,15,57,-70),(531,35,23,57,-69),(552,31,20,57,-69),(565,10,9,57,-69)],8,RUST)
 n='Ribbon falls'
 for j in range(3):
  steps=9 if d==40 else 4
  ts=[i/(steps-1) for i in range(steps)]
  f.grid(n+str(j),n,[[P((46+j*17+u*9+5*sin(3*t),-88-10*t+4*j+4*sin(7*t),525-(223-23*j)*t)) for u in (-1,0,1) if d==40 or u!=0]for t in ts],[RUST,STRAW,RED][j])
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' feelers'
  for j in range(2):
   a=Vector((s*(29+j*5),-30,851-j*8));b=Vector((s*(79+5*j),-27-9*j,889-j*31));steps=6 if d==40 else 3
   rows=[]
   for k in range(steps):
    t=k/(steps-1);q=a.lerp(b,t);q.z+=sin(t*pi)*(22+j*2);rows.append(q)
   line(f,n+str(j),n,rows,1.7,GOLD)
   if d==40:f.grid(n+' side'+str(j),n,[[P(q+Vector((0,o,0)))for o in (-1.6,1.6)]for q in rows],GOLD)
  n=side+' lacing'
  for j in range(9 if d==40 else 4):
   k=j if d==40 else 2*j;x=s*(102+9*sin(k*pi/8));z=266+k*14
   for a in (-1,1):f.grid(n+str(j)+str(a),n,[[P((x+s*r*w,y,z0))for r in (-1,1)]for w,y,z0 in [(1,-21*a,z),(1,13*a,z+11)]],GOLD)
  # The fine pinstripes are fitted to the same breeches profile instead of a generic outer shell.
  for j in range(6 if d==40 else 2):
   a=((j if d==40 else 1+j*3)-2.5)*.49
   rr=[(243,60,31,37,-3),(273,60,38,47,-6),(308,60,45,56,-5),(351,55,54,67,0),(380,50,59,68,1),(399,46,54,65,2),(424,46,44,64,3)]
   if d==120:rr=[rr[i]for i in (0,3,6)]
   line(f,n+' stripe'+str(j),n,[(s*(x+w*sin(a)),y-h*cos(a)-1,z)for z,x,w,h,y in rr],1.3,GOLD)
  if d==120:
   n=side+' shoe';ring(f,n,[(0,24,59,s*60,-32),(17,28,59,s*60,-31),(33,23,46,s*60,-19),(48,20,23,s*60,0)],4,lambda i,j:BARK if i else C('3f2622'))
   n='Wing sockets'
   for j in (0,1):
    x=s*(44-18*j);y=81+21*j;z=715-15*j
    v=[P((x,y,z+10)),P((x+10,y-8,z)),P((x,y+3,z)),P((x-10,y-8,z)),P((x,y-23,z)),P((x,y,z-10))]
    f.make(n+str(s)+str(j),n,v,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],RUST,True)
 if d==120:
  # White bob is a single low-ring crown plus curved cheek locks; open face remains visible.
  n='Crown';ring(f,n,[(800,40,36,0,29),(844,52,43,0,18),(875,38,36,0,14),(890,13,16,0,15)],6,WHITE)
  for s in (-1,1):
   f.grid(n+' lock'+str(s),n,[[P((s*(x+w),y,z))for w in (-6,6)]for x,y,z in [(24,-32,876),(48,-26,841),(54,-15,806),(45,-12,769)]],HAIR)
  n='Vest sprigs'
  for s in (-1,1):
   line(f,n+str(s),n,[(s*45,-63,621),(s*44,-86,677),(s*44,-58,718)],1.9,STRAW)

def pears(f,d):
 if d!=120:return
 # Generate the source seam coordinates directly, then recreate the three hanging pears
 # along the exact original path rather than randomly placing ellipses.
 from wing_cuts import form,body,SKIN as WD_SKIN,GREEN as WD_GREEN,PEARL,MILK,BRASS
 form._parts.clear();swell=[1,1,1.1,1.14,1.22,1.27,1.29,1.34,1.28,1.32,1.39,1.36,1.28,1.22,1.22,.96,.78,.79,.77]
 _,seam=body('S303','c68559',WD_GREEN,lambda i,j,s:PEARL if i in (15,18) else MILK,WD_GREEN,'573026',BRASS,swell,1.31,.43)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' pear spray';path=[Vector(seam(s,i,j,6))for i,j in [(1,2),(6,2),(12,2),(14,1)]]
  line(f,n,n,path,2.1,RUST)
  for i,j in ((4,1),(8,2),(12,0)):
   x,y,z=seam(s,i,j,10);q=[(x,y-4,z-17),(x+8,y-5,z-11),(x+4,y-4,z-2),(x,y-3,z+5),(x-4,y-4,z-2),(x-8,y-5,z-11)]
   f.make(n+str(i),n,[P(v)for v in q],[tuple(range(6))],YELLOW)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);trim(f,d);pears(f,d);parts=f.parts;wings=[];caps=MID if d==40 else FAR
 for o in old:
  n=o.name
  if n.endswith(' wing'):membrane(o,d);wings.append(o);continue
  if not caps.get(n):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n.endswith('hand'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and n not in ('Brows and mouth','Shoulders and continuous sleeves','Joined seat and folded trousers'))
  reduce(o,caps[n]);normalize(o);o['source_section']=n;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();o.data.validate();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o.select_set(True);print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S303 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*wings]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S303.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
