"""631 Pear Picker: gathered apron mouth, scarlet waistcoat and barred flight vanes."""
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
NEAR=ROOT/'rigged/631.glb';EXPECTED='ca17af322bfa66174ca89d5ba71f846ebab60e43ba268fddbda24ec6d504de7e';U=1000*UNIT[3]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-.92))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
DARK,BASE,VANE,TIP,COAT,WARM=map(rgb,('453231','70513c','ad9e2f','e3ba32','938824','cdbb31'))
TEA=rgb('dfb77d');FLAX=rgb('ceb095');STORM=rgb('213d32');GOLD=rgb('e2ab52');POPPY=rgb('b4201e');INK=rgb('1f1923')
MID={'Bill':94,'Brow and gaze':170,'Crown feathers':220,'Joined chest and wing roots':420,'Joined legs and scaled ankles':430,'Nape feathers':130,'Standing collar':90,'Throat and head':200,'Waist binding':50,'Green bodice':180,'Red embroidered waistcoat':430,'Gathered pear pocket':0,'Apron knot':30,'Hip tie 0':40,'Hip tie 1':40}
FAR={'Bill':20,'Brow and gaze':32,'Crown feathers':48,'Joined chest and wing roots':58,'Joined legs and scaled ankles':80,'Nape feathers':20,'Standing collar':16,'Throat and head':42,'Waist binding':12,'Green bodice':32,'Red embroidered waistcoat':64,'Gathered pear pocket':0,'Apron knot':8,'Hip tie 0':10,'Hip tie 1':10}
for side in ('Left','Right'):
 for sec,k,l in [('coverts',132,0),('apron arch',146,42),('apron button',48,8)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=56;FAR[side+' fan '+str(j)]=0
 for toe in TOES:MID[side+' '+toe]=40;FAR[side+' '+toe]=8
for j in (-1,0,1):MID['Tail fan '+str(j)]=100;FAR['Tail fan '+str(j)]=0
def vane(f,n,start,end,width,axis,bend,bands,ts=(0,.49,1),ridge=True,depth=.35):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();normal=ac.cross(delta).normalized();rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  rows.append([p(v+j*r*ac+normal*(1-abs(j))*r*depth) for j in ((-1,0,1) if ridge else (-1,1))])
 f.grid(n,n,rows,lambda i,j:bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands)))])
def fit_plumage(f):
 from bird_first import WAIST
 z=WAIST[3]
 def flight_point(v,s):
  return (v[0]+s*min(28,max(0,(623-v[2])*.22)),v[1],v[2])
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=178+44*a;y=-37+75*a
   for j in range(2):
    start=(s*(134+14*a+10*j),y*.55,z-6-j*12);end=(s*(x+7*j),y+9*j,z-206-64*a+12*j+7*sin(13*a))
    vane(f,n,flight_point(start,s),flight_point(end,s),21,(s*.89,1,0),(s*(13+5*a),1,0),[BASE,FLAX,DARK],ts=(0,.33,.67,1),ridge=False)
   vane(f,n,flight_point((s*(111+27*a),y*.65,z+73),s),flight_point((s*(x-3),y,z-64-46*a),s),18,(s*.75,1,0),(s*9,0,0),[COAT,VANE],ridge=False)
  n=side+' coverts'
  for j in range(2):
   for i in (0,5):
    a=i/5;x=84+32*a+j*13;y=-23+a*47
    vane(f,n,flight_point((s*x,y*.74,z+142-j*30-7*a),s),flight_point((s*(x+34+13*a),y*1.56,z+54-j*33-19*a),s),16,(.7*s,1,0),(s*11,-6,7),[COAT,WARM],ridge=False)
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (0,2,3):
   a=j+(i-1.5)*.24
   vane(f,n,(a*18,64,z-10),(a*46,168,z-409+abs(a)*68),19,(1,0,0),(4*a,21,8),[BASE,FLAX,DARK],ts=(0,.33,.67,1),ridge=i==2,depth=.90)
  for i in (0,):
   a=j+(i-1.5)*.24
   vane(f,n,(a*18,72,z-10),(a*46,184,z-291+abs(a)*68),19,(1,0,0),(4*a,21,8),[COAT,WARM],ridge=False)
def apron(f,d):
 from bird_first_cuts import pocket,lip
 n='Gathered pear pocket';cols=([i/10 for i in range(11)] if d==40 else [0,.15,.35,.5,.65,.85,1]);rows=([0,2,4,6,8,10,12,14,15,17,19] if d==40 else [0,5,10,14,17,19])
 f.grid(n,n,[[p(pocket(r/14,q) if r<=14 else lip((r-14)/5,q)) for q in cols] for r in rows],lambda i,j:rgb('d49730') if j%3 else rgb('a76429'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 apron(f,d)
 if d==120:fit_plumage(f)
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'631 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'631.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
