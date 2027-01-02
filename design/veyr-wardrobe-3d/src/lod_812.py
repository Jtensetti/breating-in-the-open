"""812 Skeld Watch spruce guide: independently fitted runoff cape and broad paws."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi
from finish_fox import chain,ease,mix
NEAR=ROOT/'rigged/812.glb';EXPECTED='2f9b205858b9342c91e85c780a10ca82574a729b3ec6748b844bfe9921038e1e'
U=2168/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Cross stitches and belt loops':160,'Double storm hood':270,'Eyes and brows':190,'Hemp rope coil':190,'Load belt and V straps':470,'Muzzle and lips':270,'Nape and cheek ruff':480,'Nose':84,'Seat':100,'Short brush':100,'Waxed cape and rain points':960}
FAR={'Cross stitches and belt loops':0,'Double storm hood':54,'Eyes and brows':16,'Hemp rope coil':36,'Load belt and V straps':0,'Muzzle and lips':32,'Nape and cheek ruff':66,'Nose':12,'Seat':18,'Short brush':16,'Waxed cape and rain points':0}
for side in ('Left','Right'):
 for n,m,fa in [('boot fastenings',42,10),('forearm',145,28),('gusset and buttons',115,8),('layered sleeve',185,32),('map case',130,24),('paw',155,0),('round ear',58,12),('trousers',150,42),('welted boot',190,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
RINGS=[(445,146,128),(454,145,128),(481,133,117),(512,121,107),(535,120,110),(575,128,117),(622,141,121),(675,149,116),(715,146,101),(744,126,91),(760,97,82),(767,76,71)]
def cape_point(i,a):
 z,w,d=RINGS[i];x=w*sin(a);y=-d*cos(a);q=1 if i<=1 else .27 if i==2 else 0
 drop=104*(1-abs(sin(a)))**2 if y<0 else 69*max(0,1-abs(abs(sin(a))-.38)/.18)-15*max(0,1-abs(sin(a))/.32)
 z=z-q*drop+q*4*sin(7*a)
 if y<0:z+=26*ease((485-z)/50)*ease((abs(x)-19)/68)
 return x,y,z
def clothweight(x,y,z):
 if z>=521:return chain(['hips','spine','chest'],(z-526)/71)
 f=ease((521-z)/121);fr=ease((30-y)/60);s='.L' if x>=0 else '.R'
 return {k:v for k,v in {'hips':1-f,'panel'+s:f*fr,'vent'+s:f*(1-fr)}.items() if v>0}
def cape(f):
 n='Waxed cape and rain points'
 angles=[k*pi/8 for k in (0,1,2,4,6,7,8,9,10,12,14,15)]
 pts=[[cape_point(i,a) for a in angles] for i in (0,2,4,6,8,11)]
 f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb('514733' if i else '383324'),True,False,explicit=[clothweight(*pt) for row in pts for pt in row])
def boot_paws(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' welted boot';rings=[(0,45,91,-35),(20,46,92,-35),(58,44,85,-30),(91,41,48,1),(185,50,56,1)]
  pts=[[(s*(88+w*sin(j*tau/5)+17*max(0,cos(j*tau/5))),yc-h*cos(j*tau/5),z) for j in range(5)] for z,w,h,yc in rings]
  def fw(x,y,z):return mix('foot'+suf,'toe'+suf,ease((-y-64)/34)) if z<54 else mix('foot'+suf,'shin'+suf,ease((z-54)/49))
  f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb('322722' if i==0 else '4c3025' if i<2 else '75532f'),True,True,explicit=[fw(*pt) for row in pts for pt in row])
  n=Side+' paw';rings=[(365,19,17,-24),(397,32,28,-29),(433,34,32,-27),(472,33,32,-24)]
  pts=[[(s*(206+w*sin(j*tau/5)),y-h*cos(j*tau/5),z) for j in range(5)] for z,w,h,y in rings]
  f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb('512c1c' if i==0 else '924e2b'),True,True,explicit=[mix('forearm'+suf,'hand'+suf,ease((473-pt[2])/31)) for row in pts for pt in row])
def harness(f):
 n='Load belt and V straps'
 pts=[[(w*sin(j*tau/8),-d*cos(j*tau/8),z) for j in range(8)] for z,w,d in ((509,133,121),(535,133,121))]
 def weight(pt):return chain(['hips','spine','chest'],(pt[2]-526)/71)
 f.grid(n,n,[[p(*pt) for pt in row] for row in pts],rgb('ce8421'),True,False,explicit=[weight(pt) for row in pts for pt in row])
 for sg in (-1,1):
  for s in (-1,1):
   rows=[[(s*x+dx,sg*y,z) for dx in (-12,12)] for x,y,z in ((0,130,624),(74,111,709),(113,0,748))]
   f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('ce8421'),explicit=[weight(pt) for row in rows for pt in row])
  rows=[[(dx,sg*y,z) for dx in (-15,15)] for y,z in ((126,535),(130,624))]
  f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('ce8421'),explicit=[weight(pt) for row in rows for pt in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:cape(f);boot_paws(f);harness(f)
 for o in old:
    n=o.name;cap=(int(MID[n]*.84) if n!='Waxed cape and rain points' else MID[n]) if d==40 else int(FAR[n]*.89)
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    if d==40 and n=='Waxed cape and rain points':
     pass
    else:
     components(o,largest_only=True) if d==120 and n in ('Left trousers','Right trousers','Left forearm','Right forearm','Nape and cheek ruff') else components(o,limit=.0001 if any(x in n for x in ('ear','Eye','brush','Nose','Muzzle')) else .002)
     reduce(o,cap);normalize(o)
    if d==40 and n.endswith('welted boot'):
     # Correct a 1.07137 mm sampled planted-sole undershoot.
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=.001072*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'812 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'812.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
