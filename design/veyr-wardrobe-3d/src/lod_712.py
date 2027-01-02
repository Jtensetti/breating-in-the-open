"""712 The Cliff Climber — belayed rope, articulated brush, climbing jacket and knee shields."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/712.glb';EXPECTED='993748ffcf81c31cfad83a81af7115cfecefae383d8dc34b3c6521f8111e24a3'
from math import sin,cos,tau,pi
from finish_fox import chain
U=1862/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Back brace and shoulder webbing':200,'Belt and keeper':136,'Dust scarf':85,'Guard hair and throat':410,'Joined seat and folded trousers':480,'Left climbing coil':340,'Rolled climbing collar':235,'Shoulders and continuous sleeves':600,'White jaw and tapered muzzle':380,'White tipped brush':345,'Zipper and four inset pockets':135}
FAR={'Back brace and shoulder webbing':0,'Belt and keeper':24,'Dust scarf':12,'Guard hair and throat':64,'Joined seat and folded trousers':104,'Left climbing coil':0,'Rolled climbing collar':28,'Shoulders and continuous sleeves':142,'White jaw and tapered muzzle':46,'White tipped brush':0,'Zipper and four inset pockets':12}
for side in ('Left','Right'):
 for n,m,fa in [('amber gaze',68,10),('canvas knee shield',72,12),('cupped ear',82,18),('gaiter lacing',70,0),('heeled boot',165,0),('jacket point',137,18),('working paw',110,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
def brush(f):
 n='White tipped brush'
 rows=[(82,2,2,5,168),(105,16,14,5,177),(143,34,33,5,186),(186,47,45,4.5,193),(241,52,49,3.5,192),(330,49,50,1.5,179),(390,44,43,1,167),(456,31,32,0,127),(491,21,24,0,90),(508,13,16,0,48)]
 # Exact source ring order and tapered rear silhouette; use the approved brush chain weights.
 levels=[505,475,429,378,314,238,156]
 def weight(z):
  k=next((k for k in range(6) if z>=levels[k+1]),5)
  return chain(['brush_%02d'%i for i in range(7)],k+(levels[k]-z)/(levels[k]-levels[k+1]))
 f.grid(n,n,[[p(x+w*sin(j*tau/5),y-d*cos(j*tau/5),z) for j in range(5)] for z,w,d,x,y in rows],lambda i,j:rgb('f3d9b2' if i<3 else 'bb642b' if j%2 else 'b65325'),True,True,explicit=[weight(z) for z,*_ in rows for _ in range(5)])
def coil(f):
 n='Left climbing coil'
 # Compact belayed loop: two broad rope turns, explicit rigid coil joint.
 for k in (1,):
  rows=[];faces=[]
  for i in range(9):
   t=tau*i/9;center=Vector((87+18*cos(t)+k*3,-58+10*cos(t)-5*k,494+(37+k*2)*sin(t)))
   for j in range(3):
    a=tau*j/3;rows.append(p(*(center+Vector((cos(t)*4.6*sin(a),4.6*cos(a),sin(t)*4.6*sin(a))))))
  for i in range(9):
   for j in range(3):faces.append((i*3+j,i*3+(j+1)%3,((i+1)%9)*3+(j+1)%3,((i+1)%9)*3+j))
  f.make(n,n,rows,faces,rgb('d5a361' if k==0 else 'b17b42'),explicit=[{'coil':1}]*len(rows))
def boot_paws(f):
 from finish_fox import mix,ease
 for sign,side,suffix in ((1,'Left','.L'),(-1,'Right','.R')):
  n=side+' heeled boot'
  rows=[(0,27,66,-39),(13,31,68,-39),(33,29,55,-27),(56,24,30,-5),(90,27,29,-1),(159,33,35,0)]
  def foot(x,y,z):return p(sign*(71+x-y*.16),y+x*.16,z)
  f.grid(n,n,[[foot(rx*sin(tau*j/5),yc-ry*cos(tau*j/5),z) for j in range(5)] for z,rx,ry,yc in rows],lambda i,j:rgb('211b18' if i==0 else '433129' if i!=3 else '70513a'),True,True,explicit=[mix('foot'+suffix,'shin'+suffix,ease((z-48)/53)) for z,*_ in rows for _ in range(5)])
  # Retain closed hand and combined finger tips at actual silhouette bounds.
  n=side+' working paw'
  rows=[(367,5,9,142,-25),(395,10,16,150,-25),(431,16,21,151,-23),(468,12,14,149,-18)]
  f.grid(n,n,[[p(sign*(x+w*sin(tau*j/5)),y-h*cos(tau*j/5),z) for j in range(5)] for z,w,h,x,y in rows],rgb('563326'),True,True,explicit=[{'hand'+suffix:1} for _ in range(20)])
def webbing(f):
 n='Back brace and shoulder webbing'
 for s in (-1,1):
  pts=[(72,-30,612),(68,-53,667),(64,-51,705),(58,-38,728),(54,-14,740),(53,18,739),(42,42,726),(9,65,688)]
  f.grid(n,n,[[p(s*(x+d),y,z) for d in (-8,8)] for x,y,z in pts],rgb('433129'))
 f.grid(n,n,[[p(d,y,z) for d in (-9,9)] for y,z in ((62,545),(64,602),(66,691))],rgb('433129'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:brush(f);coil(f);boot_paws(f);webbing(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Joined seat and folded trousers','Shoulders and continuous sleeves') else components(o,limit=.0001 if any(x in n for x in ('gaze','brush','ear','coil')) else .002)
    reduce(o,cap);normalize(o)
    if d==40 and n.endswith('heeled boot'):
     # Correct planted sole against the measured original floor; taper to zero
     # at the ankle so the gaiter overlap remains as authored.
     delta=.001054 if d==40 else -.018293
     from finish_fox import ease
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=delta*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'712 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'712.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
