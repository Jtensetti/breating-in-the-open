"""832 Coppersmith — fitted leather apron with tail port, branched jacket, narrow laced cuffs."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/832.glb';EXPECTED='44633ae6f652f30deae946188f1cc7f1c8e9690f70ef6997d8908c5e63e43777'
U=2121/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Belt knot':120,'Eyes and brows':190,'Forge jacket':290,'Gilt branches and rear yoke':330,'Hammer apron':225,'Linen insert':44,'Long sash fall':145,'Muzzle and lips':200,'Nape and cheek ruff':360,'Nose':67,'Seat':68,'Short sash fall':145,'Soot black tail':80,'Three breast buckles':180,'Wound belt':245}
for side in ('Left','Right'):
 for sec,mid in [('apron closure',65),('apron return',185),('boot fastenings',38),('forge sleeve',210),('lacing',75),('paw',156),('round ear',62),('trousers',122),('welted boot',170)]: MID[side+' '+sec]=mid
FAR={k:0 for k in MID};FAR.update({'Eyes and brows':12,'Nose':12,'Muzzle and lips':36,'Nape and cheek ruff':72,'Soot black tail':14,'Seat':12,'Belt knot':14,'Linen insert':8})
for s in ('Left','Right'):FAR[s+' round ear']=16;FAR[s+' apron closure']=10;FAR[s+' boot fastenings']=0
BRICK='95351d';RUST='702218';GOLD='e6a739';LEATHER='533a2e';EDGE='92613d';FUR='322b2d'
def flare(x,y,z):
 q=ease((410-z)/94)
 return x*(1+.17*q),y*(1+.11*q),z
def coat(f):
 n='Forge jacket'
 rows=[(508,112,95),(574,131,110),(657,139,112),(705,146,101),(750,111,92),(789,88,89)]
 k=8
 def point(z,w,h,a):return p(w*sin(a),-h*cos(a),z-max(0,cos(a))**5*max(0,z-714))
 f.grid(n,n,[[point(z,w,h,tau*j/k) for j in range(k)]for z,w,h in rows],lambda i,j:rgb(RUST if i==0 or i==len(rows)-2 else BRICK),True,False)
 # Fitted projected front and rear motifs lie on the low-spoke chest planes.
 def y_at(x,z,rear):
  for i in range(len(rows)-1):
   if rows[i][0]<=z<=rows[i+1][0]:
    a=(z-rows[i][0])/(rows[i+1][0]-rows[i][0]);w=rows[i][1]*(1-a)+rows[i+1][1]*a;h=rows[i][2]*(1-a)+rows[i+1][2]*a;break
  else:w,h=rows[-1][1:]
  ax=min(abs(x)/w,.99);j=0
  while j<2 and ax>sin((j+1)*pi/4):j+=1
  t=(ax-sin(j*pi/4))/(sin((j+1)*pi/4)-sin(j*pi/4));y=h*(cos(j*pi/4)*(1-t)+cos((j+1)*pi/4)*t)
  return (1 if rear else -1)*(y+4)
 def sprig(points,rear):
  src='Gilt branches and rear yoke'
  ribbon(f,'branch',src,[p(x,y_at(x,z,rear),z)for x,z in points],2.7*U,rgb(GOLD))
  for x,z in points[1:-1]:
   d=1 if x>0 else -1
   f.make('leaf',src,[p(x-4*d,y_at(x-4*d,z,rear),z-4),p(x+15*d,y_at(x+15*d,z+12,rear),z+12),p(x+4*d,y_at(x+4*d,z+1,rear),z+1)],[(0,1,2)],rgb(GOLD))
 for s in (-1,1):
  sprig([(s*43,557),(s*48,612),(s*60,698),(s*91,737)],False)
  sprig([(s*1,712),(s*42,730),(s*91,738)],True)
 for z in (594,645,695):
  src='Three breast buckles'
  f.grid('Breast strap',src,[[p(x,y_at(x,z,False)-6,z+dz)for x in(-37,37)] for dz in(-7,7)],rgb(LEATHER))
  f.grid('Brass buckle',src,[[p(x,-132,z+dz) for x in (-12,12)]for dz in(-8,8)],rgb('b57447'))
def apron(f):
 n='Hammer apron';rows=[]
 for z,w,d in ((264,120,128),(327,129,129),(439,118,123),(513,100,109)):
  rows.append([flare(w*sin(j*.158),-d*cos(j*.158),z+(j/8)**2*4) for j in(-8,-5,-2,0,2,5,8)])
 f.grid(n,n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb(EDGE if i==0 and j in(0,5) else LEATHER))
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' apron return';rows=[]
  for z,w,d,a,b in [(326,161,116,.79,.35),(379,154,107,.82,.31),(449,144,106,.84,.24),(511,113,99,.89,.18)]:
   rows.append([p(s*w*sin(a+t*(pi-b-a)),-d*cos(a+t*(pi-b-a)),z)for t in(0,.27,.54,.81,1)])
  f.grid(n,n,rows,lambda i,j:rgb(EDGE if i==0 else LEATHER))
def belt(f):
 n='Wound belt'
 rings=[(491,119,112),(518,125,114),(539,123,114),(559,119,112)]
 rows=[[(w*sin(j*tau/8),-d*cos(j*tau/8),z+(-1)**i*5*sin(j*tau/8)) for j in range(8)]for i,(z,w,d)in enumerate(rings)]
 colors=['b16c34','e5aa4a','9f3921','c48633']
 f.grid(n,n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb(colors[(i+j//2)%4]),True,False,explicit=[{'hips':1}for row in rows for pt in row])
 for i,(n,length,delta) in enumerate((('Short sash fall',120,-24),('Long sash fall',190,23))):
  def pt(u,t):
   x=73+t*delta+u*(11+12*t)
   return x,-111-13-16*sin(t*pi/1.5)-i*6+.64*(x*x/245-9),526-t*length-6*u
  rows=[[pt(u,t)for u in(-1,0,1)]for t in(0,.5,1,1+34/length)]
  f.grid(n,n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb('cc9140' if i==2 else colors[(i+j)%4]),explicit=[chain(['hips','sash','fringe'],(526-pt[2])/90)for row in rows for pt in row])
def appendages(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' welted boot'
  rings=[(0,45,91,-35),(20,46,92,-35),(58,44,85,-30),(91,41,48,1),(127,50,56,1)]
  pts=[[(s*(97+w*sin(j*tau/5)+17*max(0,cos(j*tau/5))),yc-h*cos(j*tau/5),z)for j in range(5)]for z,w,h,yc in rings]
  def fw(pt):
   x,y,z=pt
   return mix('foot'+suf,'toe'+suf,ease((-y-64)/34))if z<54 else mix('foot'+suf,'shin'+suf,ease((z-54)/49))
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb('392719'if i==0 else '875031'if i==1 else '4d3225'),True,True,explicit=[fw(pt)for row in pts for pt in row])
  n=Side+' trousers'
  rings=[(113,44,46,97,1),(165,65,68,97,-4),(208,68,76,88,-11),(392,75,82,75,1),(459,64,78,65,1)]
  pts=[]
  for z,w,h,x,y in rings:
   q=ease((z-206)/92)
   pts.append([(s*(x+w*sin(j*tau/5))*(1-.29*q),(y-h*cos(j*tau/5))*(1-.28*q),z)for j in range(5)])
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],rgb('756048'),True,False)
  n=Side+' forge sleeve'
  rings=[(453,36,40,187,-26),(516,38,44,190,-16),(552,54,55,189,-7),(652,48,57,158,0),(742,29,30,101,0)]
  pts=[]
  for z,w,h,x,y in rings:
   pts.append([(s*(x+max(0,(560-z)*.12))+w*sin(j*tau/5),y-h*cos(j*tau/5),z+3*s*sin(j*tau/5))for j in range(5)])
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb(RUST if i==0 else ('a34b29' if i==2 and j==2 else BRICK)),True,False)
  n=Side+' lacing'
  for sg in (-1,1):
   ribbon(f,n,n,[p(s*(201-j*1.1+sg*(-1)**j*12),-66+4*j/5,462+12*j)for j in (0,2,4,5)],2.3*U,rgb(GOLD))
  n=Side+' paw'
  rings=[(357,16,19,201,-31),(372,28,30,201,-31),(409,34,32,201,-26),(454,33,32,201,-26)]
  pts=[[(s*(x+w*sin(j*tau/5)),y-h*cos(j*tau/5),z) for j in range(5)]for z,w,h,x,y in rings]
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],rgb(FUR),True,True,explicit=[mix('forearm'+suf,'hand'+suf,ease((462-pt[2])/31))for row in pts for pt in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:coat(f);apron(f);belt(f);appendages(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,largest_only=(d==120 and n in ('Nape and cheek ruff','Muzzle and lips','Nose','Left round ear','Right round ear')),limit=.002)
    reduce(o,cap);normalize(o)
    if d==40 and n.endswith('welted boot'):
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=.001047*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'832 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'832.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
