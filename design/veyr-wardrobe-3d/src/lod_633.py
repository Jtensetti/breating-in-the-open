"""633 Harvest Dance — two independently weighted striped skirt tiers, floral vest, olive sash."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/633.glb';EXPECTED='014e758bc52a7cfa6cdfde26ee955fc1b735abfe63a6214a257daa308a27e3ee'
from math import sin,cos,tau,pi,exp
from finish_fox import ease,chain
U=1150/910
def p(x,y,z):return Vector((x*U,y*U,z*U-.68))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Buttoned collar':70,'Cheeks':230,'Dance breeches':330,'Gathered shirt':105,'Lower bill':90,'Pleated olive sash':125,'Raised overskirt':0,'Split dance skirt':0,'Split flowered waistcoat':320,'Swept crest':205,'Upper bill':105,'Two fringed falls':145,'Throat':65,'Wild rose stitches':120,'Tail fan -1':64,'Tail fan 0':48,'Tail fan 1':64}
FAR={'Buttoned collar':12,'Cheeks':55,'Dance breeches':64,'Gathered shirt':20,'Lower bill':18,'Pleated olive sash':0,'Raised overskirt':0,'Split dance skirt':0,'Split flowered waistcoat':62,'Swept crest':28,'Upper bill':22,'Two fringed falls':22,'Throat':12,'Wild rose stitches':0,'Tail fan -1':16,'Tail fan 0':12,'Tail fan 1':16}
for side in ('Left','Right'):
 for n,m,fa in [('eye',80,12),('linen armhole',45,12),('rolled trouser cuff',75,12),('scaled shank',100,16),('toes',135,40),('wing',150,36)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
 for i in range(5):MID[side+' flight '+str(i)]=64;FAR[side+' flight '+str(i)]=8
 for i in range(1,5):MID[side+' hooked claw '+str(i)]=36;FAR[side+' hooked claw '+str(i)]=4
class DanceFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source in ('Split dance skirt','Raised overskirt'):
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U;z+=.68/U;d='.L' if x>=0 else '.R';n='1' if source=='Raised overskirt' else '0'
      reach=ease((516-z)/60);along=ease((abs(y)-9)/52)
      explicit.append({'hips':1-reach,'side'+n+d:reach*(1-along),('lap' if y<0 else 'back')+n:reach*along})
    return super().make(name,source,coords,faces,col,closed,explicit)
def skirt_point(top,a,t,far=False):
 if not top:a+=.36*t*t*max(0,1-min(a,tau-a)/1.44)*(1 if a<pi else -1)
 # Match authored stepped hem and its high rear tail cut.
 high=exp(-((a-pi)/(.93 if far and not top else .78))**6)
 low=304+100*max(0,cos(a))**5 if top else 251+19*max(0,cos(a))**3
 low+=((463 if top else 451)-low)*high;z=512+(low-512)*t;drop=512-z
 r=(1.8+.018*drop)*cos(20*a+.002*drop)
 w=(101 if top else 90)+drop*.245+r;dep=(82 if top else 71)+drop*.204+r
 return p(w*sin(a),-dep*cos(a),z+2.6*t*sin(12*a))
def skirts(f,d):
 palette=[rgb(x) for x in ('a94121','c96132','f0bb71','f2ce91','a9512d','417293','ecc276','b44025')]
 for top in (False,True):
  n='Raised overskirt' if top else 'Split dance skirt'
  count=36 if d==40 else 17
  az=[j*tau/count for j in range(count+(not top))]
  # Explicit narrow rear opening samples; simple periodic sampling can bridge its shoulder.
  if d==120:
   az=[0,.40,.80,1.20,1.60,2.0,2.28,2.50,pi,3.78,4.0,4.28,4.68,5.08,5.48,5.88]+([] if top else [tau])
  if d==120 and not top:az=sorted(az+[2.70,3.58])
  ts=(0,.10,.40,.70,.96,1) if d==40 else (0,.5,1)
  f.grid(n,n,[[skirt_point(top,a,t,d==120) for a in az] for t in ts],lambda i,j:palette[(j+(0 if top else 2))%8],top)
def roses(f):
 n='Wild rose stitches'
 # Stylized tiny gold and cream petal triangles placed on the red facing.
 for s in (-1,1):
  for x,y,z in [(s*45,-69,619),(s*58,-61,659),(s*31,72,621)]:
   f.make(n,n,[p(x,y,z+6),p(x+5,y,z),p(x,y,z-6),p(x-5,y,z)],[(0,1,2),(0,2,3)],rgb('edc997'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=DanceFit(rig,old);parts=f.parts

 skirts(f,d)
 if d==120:
  roses(f)
  n='Pleated olive sash';f.grid(n,n,[[p(w*sin(j*tau/10),-dep*cos(j*tau/10),z) for j in range(10)] for z,w,dep in ((494,108,88),(523,101,83),(554,93,76))],lambda i,j:rgb('655e24') if i else rgb('827731'),True)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,limit=.0001 if any(x in n for x in ('flight','claw','toes','fan','falls','rose','eye')) else .003)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if n.endswith('toes') or 'hooked claw' in n:
      inv=o.matrix_world.inverted()
      floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
       q=o.matrix_world@v.co;q.z-=floor*max(0,1-q.z/.04);v.co=inv@q
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'633 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'633.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
