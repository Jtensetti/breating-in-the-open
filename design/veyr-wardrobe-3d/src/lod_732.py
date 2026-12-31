"""732 The Potter — flax trousers, separate woven aprons, vented jacket and embroidered tree."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/732.glb';EXPECTED='ac3994cd1cfdfc597ea63b4ea6b0912186566379374b17bc5570b11e563827a8'
from math import sin,cos,tau,pi
from finish_fox import chain
U=1857/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bias wrapped sash':145,'Embroidered tree of Kharoven':180,'Guard hair and throat':340,'Joined seat and folded trousers':410,'Knotted silk ends':180,'Shirt buttons':36,'Standing piped collar':100,'Shoulders and continuous sleeves':640,'White jaw and tapered muzzle':330,'White tipped brush':330}
FAR={'Bias wrapped sash':26,'Embroidered tree of Kharoven':18,'Guard hair and throat':52,'Joined seat and folded trousers':110,'Knotted silk ends':0,'Shirt buttons':6,'Standing piped collar':26,'Shoulders and continuous sleeves':100,'White jaw and tapered muzzle':42,'White tipped brush':0}
for side in ('Left','Right'):
 for n,m,fa in [('amber gaze',54,6),('back apron',200,0),('cupped ear',72,14),('gilt jacket vine',90,12),('heeled boot',125,0),('rolled shirt cuff',52,8),('split apron',200,0),('vented jacket',185,0),('working paw',106,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
def brush(f):
 n='White tipped brush'
 rows=[(105,2,2,-6,162),(128,16,14,-6,171),(166,34,33,-6,180),(209,47,45,-5.4,187),(264,57,54,-4.2,186),(325,56,56,-2.4,178),(390,44,43,-1.2,161),(456,31,32,0,127),(491,21,24,0,90),(508,13,16,0,48)]
 # Exact source ring order and tapered rear silhouette; use the approved brush chain weights.
 levels=[505,475,429,378,314,238,156]
 def weight(z):
  k=next((k for k in range(6) if z>=levels[k+1]),5)
  return chain(['brush_%02d'%i for i in range(7)],k+(levels[k]-z)/(levels[k]-levels[k+1]))
 f.grid(n,n,[[p(x+w*sin(j*tau/5),y-d*cos(j*tau/5),z) for j in range(5)] for z,w,d,x,y in rows],lambda i,j:rgb('f3d9b2' if i<3 else 'bb642b' if j%2 else 'b65325'),True,True,explicit=[weight(z) for z,*_ in rows for _ in range(5)])
def boot_paws(f):
 from finish_fox import mix,ease
 for sign,side,suffix in ((1,'Left','.L'),(-1,'Right','.R')):
  n=side+' heeled boot'
  rows=[(0,27,66,-39),(13,31,68,-39),(33,29,55,-27),(56,24,30,-5),(67,25,27,0)]
  def foot(x,y,z):return p(sign*(69+x-y*.16),y+x*.16,z)
  f.grid(n,n,[[foot(rx*sin(tau*j/5),yc-ry*cos(tau*j/5),z) for j in range(5)] for z,rx,ry,yc in rows],lambda i,j:rgb('211b18' if i==0 else '713e24' if i!=3 else 'b56035'),True,True,explicit=[mix('foot'+suffix,'shin'+suffix,ease((z-48)/53)) for z,*_ in rows for _ in range(5)])
  # Retain closed hand and combined finger tips at actual silhouette bounds.
  n=side+' working paw'
  rows=[(367,5,9,147,-25),(395,10,16,155,-25),(431,16,21,156,-23),(468,12,14,154,-18)]
  f.grid(n,n,[[p(sign*(x+w*sin(tau*j/5)),y-h*cos(tau*j/5),z) for j in range(5)] for z,w,h,x,y in rows],rgb('563326'),True,True,explicit=[{'hand'+suffix:1} for _ in range(20)])


def aprons(f):
 from finish_fox import mix,ease
 from fox_men import skirt
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  for back in (False,True):
   n=Side+(' back apron' if back else ' split apron')
   def weave(u,t):
    a=(.035*t if not back else .59*min(1,t*3)**.72)+u*(1.1 if not back else .74)
    a=pi-a if back else a
    fold=3*sin(13*u+2*t)
    margin=1+(.05*ease((t-.05)/.55) if not back else 0)
    return (margin*s*(76+67*t**.68+fold)*sin(a),-margin*(66+49*t**.65+fold)*cos(a),534-(290-31*u)*t)
   def weight(pt):
    x,y,z=pt
    if back:return mix('hips','vent'+suf,ease((535-z)/103))
    if z>423:return mix('hips','panel'+suf,ease((534-z)/93))
    return mix('panel'+suf,'hem'+suf,ease((423-z)/78))
   colors=['d1944c','a34d30','d1944c','694138','d1944c']
   pts=[[weave(j/5,t) for j in range(6)] for t in (0,.26,.53,1)]
   f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb(colors[j%5]),explicit=[weight(pt) for row in pts for pt in row])
  n=Side+' vented jacket';fn=skirt(s,542,78,114,106,.57,.99,42,3)
  def jacket(u,t):
   x,y,z=fn(u,t);m=1+.11*ease((541-z)/54)+.065*ease((541-z)/44)*ease((30-y)/36)
   return x*m,y*m,z
  def wj(pt):
   x,y,z=pt
   return mix('hips','vent'+suf,ease((535-z)/103)) if y>=30 else mix('hips','panel'+suf,ease((536-z)/55))
  rows=[[jacket(j/5,t) for j in range(6)] for t in (0,.5,1)]
  f.grid(n,n,[[p(*x) for x in row] for row in rows],lambda i,j:rgb('352d2e' if j not in (0,4) else 'a36532'),explicit=[wj(x) for row in rows for x in row])
def sash(f):
 from finish_fox import mix,ease
 n='Knotted silk ends'
 for k,reach in enumerate((183,113.46)):
  def pt(u,t):
   return ((44+u*19+(-16+24*k)*t+7*sin(6*t)),-74-47*t**.62-9*k-5*cos(6*u+t*4),542-reach*t+8*u)
  rows=[[pt(u,t) for u in (-1,0,1)] for t in (0,.33,.67,1)]
  f.grid(n,n,[[p(*x) for x in row] for row in rows],lambda i,j:rgb('e7a12d' if j==0 else 'f4c561'),explicit=[mix('hips','sash',ease((538-x[2])/60)) for row in rows for x in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:brush(f);boot_paws(f);aprons(f);sash(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Joined seat and folded trousers','Shoulders and continuous sleeves') else components(o,limit=.0001 if any(x in n for x in ('gaze','brush','ear','feather grass','silk ends')) else .002)
    reduce(o,cap);normalize(o)
    if d==40 and n.endswith('heeled boot'):
     # Correct planted sole against the measured original floor; taper to zero
     # at the ankle so the gaiter overlap remains as authored.
     delta=.001055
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'732 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'732.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
