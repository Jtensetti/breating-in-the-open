"""611 mountain rescue pilot: separate flight and tail vanes, rigid high rescue coil, fitted Skeld garment."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from bird_first import UNIT,TOES
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/611.glb';EXPECTED='5afdca6b006969eb7485d5ecfefc908915198ae7b6eb2259be1cd6c01febfcaf';U=1000*UNIT[1]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-.92))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
DARK,BASE,VANE,TIP,COAT,WARM=map(rgb,('393344','61576a','867988','a0969f','564f65','696479'))
TEA=rgb('dfb77d');FLAX=rgb('ceb095');SASH=rgb('754b31');RED=rgb('a62e22')
MID={'Bill':100,'Brow and gaze':210,'Cream Y harness':245,'Crown feathers':190,'Joined chest and wing roots':470,'Joined legs and scaled ankles':445,'Nape feathers':170,'Snow line':310,'Spotted throat':40,'Standing collar':105,'Throat and head':220,'Waist binding':65}
FAR={'Bill':20,'Brow and gaze':30,'Cream Y harness':0,'Crown feathers':40,'Joined chest and wing roots':84,'Joined legs and scaled ankles':95,'Nape feathers':16,'Snow line':0,'Spotted throat':0,'Standing collar':20,'Throat and head':54,'Waist binding':14}
for side in ('Left','Right'):
 for sec,k,l in [('coverts',160,0),('knee plate',80,8),('quilt skirt',80,24),('rescue pocket',75,14),('wool gaiter',60,10)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=56;FAR[side+' fan '+str(j)]=0
 for toe in TOES:MID[side+' '+toe]=42;FAR[side+' '+toe]=10
for j in (-1,0,1):MID['Tail fan '+str(j)]=115;FAR['Tail fan '+str(j)]=0
def vane(f,n,start,end,width,axis,bend,bands,ts=(0,.34,.67,1)):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  rows.append([p(v+s*r*ac+Vector((0,0,r*.3))) for s in (-1,1)])
 f.grid(n,n,rows,lambda i,j:bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands)))])
def fit_plumage(f):
 z=548
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=164+44*a;y=-37+75*a
   for j in range(2):
    start=(s*(134+14*a+10*j),y*.55,z-6-j*12);end=(s*(x+7*j),y+9*j,z-206-64*a+12*j+7*sin(13*a))
    vane(f,n,start,end,21,(s*.89,1,0),(s*(13+5*a),1,0),[VANE,BASE,DARK,FLAX])
   vane(f,n,(s*(111+27*a),y*.65,z+73),(s*(x-3),y,z-64-46*a),18,(s*.75,1,0),(s*9,0,0),[COAT,VANE],(0,.5,1))
  n=side+' coverts'
  for j in range(2):
   for i in (1,4):
    a=i/5;x=84+32*a+j*13;y=-23+a*47
    vane(f,n,(s*x,y*.74,z+142-j*30-7*a),(s*(x+34+13*a),y*1.56,z+54-j*33-19*a),16,(.7*s,1,0),(s*11,-6,7),[COAT,WARM,VANE],(0,.5,1))
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (0,3):
   a=j+(i-1.5)*.24
   vane(f,n,(a*18,64,z-10),(a*54,137,z-271+abs(a)*39),19,(1,0,0),(4*a,21,8),[BASE,FLAX,DARK,FLAX,BASE],(0,.25,.5,.75,1))
def harness(f):
 from bird_women import jacket,spot
 rows=jacket(0);n='Cream Y harness'
 for back in (False,True):
  for s in (-1,1):
   rr=[]
   for t in (0,.48,1):
    rr.append([p(spot(rows,s*((pi if back else 0)+(-1 if back else 1)*(.09+.79*t+.25*q)),646+61*t,6)) for q in (0,1)])
   f.grid(n,n,rr,TEA)
  a=pi if back else 0
  rr=[]
  for z in (528,575,628,647):
   center=spot(rows,a,z,7)
   rr.append([p(center+Vector((s*10,0,0))) for s in (-1,1)])
  f.grid(n,n,rr,FLAX)
def coil(f):
 n='Snow line'
 for k in range(4):
  r=26+k*4
  rr=[]
  for t in range(10):
   a=t*tau/10;v=Vector(((r)*sin(a),71+k*5+4*sin(3*a),655+r*1.08*cos(a)-k*3));d=Vector((sin(a),0,cos(a)))*6.5
   rr.append([p(v-d),p(v+d)])
  f.grid(n,n,rr+[rr[0]],TEA if k%2 else FLAX)
 path=[(0,49,665),(0,80,698),(0,94,674),(0,99,638),(0,92,609),(0,74,598),(0,39,596)]
 f.grid(n,n,[[p((x,y,z)) for x in (-8,8)] for _,y,z in path],SASH)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:fit_plumage(f);coil(f);harness(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n.startswith('Joined') or n in ('Throat and head','Bill'):components(o,largest_only=True)
  else:components(o,limit=.006 if d==40 else .009)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'611 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'611.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
