"""S107 Night Courier — fitted six-case guard suit, pointed ears, direction
harness and independent white-tipped brush from the original profile."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S107.glb';EXPECTED='5b2d30dbdd70117aa53dd58ba69ce1ed43845485ee76d471ea237b89ec72f926'
U=1798/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Case belt':100,'Chest webbing':155,'Cyan Y harness':240,'Guard hair and throat':340,'Joined seat and folded trousers':380,'Left ear receiver':94,'Night collar':180,'Shoulders and continuous sleeves':530,'White jaw and tapered muzzle':420,'White tipped brush':0}
FAR={'Case belt':0,'Chest webbing':20,'Cyan Y harness':0,'Guard hair and throat':70,'Joined seat and folded trousers':108,'Left ear receiver':10,'Night collar':35,'Shoulders and continuous sleeves':138,'White jaw and tapered muzzle':58,'White tipped brush':0}
for side in ('Left','Right'):
 for sec,mid,far in [('amber gaze',100,10),('boot detail',55,0),('cupped ear',115,24),('forearm guard',50,10),('front case',0,0),('heeled boot',0,0),('ivory pauldron',0,0),('knee shield',0,0),('rear case',0,0),('side case',0,0),('trousers piping',50,0),('working paw',110,18)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loft(f,n,rows,k,c,fn=None):
 def xy(j,r):
  z,w,h,x,y=r;a=tau*j/k
  return p(x+w*sin(a),y-h*cos(a),z) if fn is None else fn(z,w,h,x,y,a)
 f.grid(n,n,[[xy(j,r) for j in range(k)]for r in rows],rgb(c) if isinstance(c,str) else c,True,True)
def rect(f,n,src,pts,col):
 f.make(n,src,[p(*v)for v in pts],[(0,1,2,3)],rgb(col))
def brush(f,d):
 rows=[(105,1,1,2,158),(128,16,14,2,167),(166,34,33,2,176),(209,47,45,1.8,183),(264,51,48,1.4,182),(298,52,51,1.2,179),(325,50,50,.8,174),(353,48,49,.6,169),(390,44,43,.4,157),(427,37,38,0,145),(456,31,32,0,127),(478,25,29,0,107),(491,21,24,0,90),(500,18,20,0,70),(508,13,16,0,48)]
 if d==120:rows=[rows[i]for i in (0,2,4,6,8,10,12,14)]
 n=12 if d==40 else 6
 pts=[[p(x+w*sin(tau*j/n),y-h*cos(tau*j/n),z+(2*(-1)**j if 1<i<len(rows)-2 else 0))for j in range(n)]for i,(z,w,h,x,y) in enumerate(rows)]
 levels=[505,475,429,378,314,238,156];weights=[]
 for row in pts:
  for v in row:
   z=v.z/U;i=next((k for k in range(6) if z>=levels[k+1]),5)
   weights.append(chain(['brush_%02d'%j for j in range(7)],i+(levels[i]-z)/(levels[i]-levels[i+1])))
 f.grid('White tipped brush','White tipped brush',pts,lambda i,j:rgb('f3d9b2' if rows[i][0]<209 else 'b54f25' if j%4 else 'a64726'),True,True,explicit=weights)
def rebuild(f,d):
 brush(f,d)
 for s,side in ((1,'Left'),(-1,'Right')):
  for label,a in (('front',.63),('side',1.50),('rear',2.30)):
   n=side+' '+label+' case'
   def case(u,v,z):
    t=(518-z)/80;dep=10*t+v+21+10*ease((517-z)/70)
    return (s*((86+dep)*sin(a)+u*cos(a)),-(77+dep)*cos(a)+u*sin(a),z)
   rows=[(430,27,13),(437,30,15),(504,26,15),(512,25,12)] if d==40 else [(430,27,13),(512,25,12)]
   cs=[(-1,-1),(.98,-1),(1,.78),(.88,1),(-.88,1),(-1,.78)] if d==40 else [(-1,-1),(1,-1),(1,1),(-1,1)]
   f.grid(n,n,[[p(*case(u*w,dv*v,z))for u,v in cs]for z,w,dv in rows],lambda i,j:rgb('fec728' if i==1 or d==120 else 'bd7d19'),True,True)
   f.grid(n+' hinged lid',n,[[p(*case(w,dep,z))for w in (-23,23)]for z,dep in ([(508,13),(503,19),(488,22),(481,20)] if d==40 else [(508,15),(484,21)])],rgb('ffe472'))
   f.grid(n+' catch',n,[[p(*case(w,21,z))for w in (-5.2,5.2)]for z in (450,490)],rgb('292321'))
  n=side+' heeled boot'
  rows=[(0,27,66,s*71,-39),(10,32,69,s*71,-39),(23,31,65,s*71,-37),(44,25,38,s*71,-12),(67,25,27,s*71,0),(90,27,29,s*71,-1),(123,25,27,s*71,0),(145,27,29,s*71,0),(194,34,37,s*71,2),(209,35,37,s*71,0),(229,35,37,s*71,0),(232,33,35,s*71,0)]
  if d==120:rows=[rows[i]for i in (0,2,4,7,10,11)]
  def foot(z,w,h,x,y,a):
   xx=w*sin(a)*.86;yy=(y-h*cos(a))*.917
   return p(s*(71+xx-yy*.16),yy+xx*.16,z)
  loft(f,n,rows,10 if d==40 else 4,lambda i,j:rgb('272121' if i==0 else 'd9c6ab' if i==1 or i==len(rows)-2 else '3a3131'),foot)
  n=side+' ivory pauldron';rows=[(642,20,20,s*110,0),(660,28,30,s*105,0),(679,33,39,s*99,0),(705,30,38,s*92,0),(723,20,31,s*86,0),(731,8,19,s*84,0)]
  if d==120:rows=[rows[i]for i in (0,2,3,5)]
  loft(f,n,rows,8 if d==40 else 4,lambda i,j:rgb('a07752' if i==0 else 'f4dfbb'),lambda z,w,h,x,y,a:p(x+s*w*sin(a),-h*cos(a),z+8*sin(a)))
  n=side+' knee shield';rows=[(244,14,10,s*67,-39),(269,28,15,s*67,-43),(291,31,14,s*67,-43),(312,20,9,s*67,-38)]
  if d==120:rows=[rows[i]for i in (0,2,3)]
  loft(f,n,rows,7 if d==40 else 4,'f4dfbb')
  if d==120:
   pts=[(0,57,665),(s*20,55,689),(s*44,41,724),(s*58,0,741),(s*58,-37,721),(s*54,-57,697),(s*51,-66,677)]
   ribbon(f,'Dark harness','Cyan Y harness',[p(*q)for q in pts],10*U,rgb('3a3131'))
   ribbon(f,'Cyan conductor','Cyan Y harness',[p(x*1.07,y*1.11,z+4)for x,y,z in pts],6.1*U,rgb('0ae8ff'))
   ribbon(f,'Front webbing','Cyan Y harness',[p(s*x,y,z)for x,y,z in [(51,-66,680),(48,-64,656),(44,-48,619),(44,-29,592)]],8*U,rgb('3a3131'))
   ribbon(f,'Ivory toe guard',side+' boot detail',[p(s*x,y,z)for x,y,z in [(79,-92,28),(75,-61,39),(72,-34,53),(71,-28,98)]],10*U,rgb('f4dfbb'))
   ribbon(f,'Yellow shin stripe',side+' boot detail',[p(s*x,y,z)for x,y,z in [(91,-18,116),(101,-20,189),(96,-19,221)]],6*U,rgb('fec728'))
 if d==120:
  ribbon(f,'Rear Y stem','Cyan Y harness',[p(0,57,608),p(0,62,644),p(0,65,667)],6.5*U,rgb('18edff'))
  loft(f,'Case belt',[(511,95,80,0,0),(535,97,82,0,0)],8,'3a3131')

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 rebuild(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.003 if d==120 else .001)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Guard hair and throat','Joined seat and folded trousers','Shoulders and continuous sleeves','White jaw and tapered muzzle','White tipped brush'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S107 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S107.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
