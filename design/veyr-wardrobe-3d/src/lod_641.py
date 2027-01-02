"""641 Channel Pilot — independently weighted right shoulder flap, two blue split wraps, green sash and swept heron crest."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from bird_first import UNIT,TOES
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/641.glb';EXPECTED='d831ebaf5e22548e005a92e25bfb5d207de67ec4afcc5c59a9548adadec0fa61';U=1000*UNIT[4]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-.92))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
NAVY,TEA,SILK,SLATE=map(rgb,('24263d','dfb77d','456468','3b4b55'))
MID={'Bill':100,'Brow and gaze':215,'Compass clasp':72,'Crown feathers':320,'Joined chest and wing roots':470,'Joined legs and scaled ankles':445,'Knotted sash ends':140,'Midnight lapels':145,'Nape feathers':170,'Right signal mantle':260,'Sea green cinch':150,'Throat and head':215,'Waist binding':65}
FAR={'Bill':22,'Brow and gaze':30,'Compass clasp':10,'Crown feathers':44,'Joined chest and wing roots':72,'Joined legs and scaled ankles':98,'Knotted sash ends':24,'Midnight lapels':20,'Nape feathers':12,'Right signal mantle':0,'Sea green cinch':26,'Throat and head':44,'Waist binding':8}
for side in ('Left','Right'):
 for sec,k,l in [('coverts',160,30),('split wrap',260,0)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=56;FAR[side+' fan '+str(j)]=20
 for toe in TOES:MID[side+' '+toe]=42;FAR[side+' '+toe]=10
for j in (-1,0,1):MID['Tail fan '+str(j)]=100;FAR['Tail fan '+str(j)]=26
def clothes(f):
 from bird_first_cuts import cut
 from bird_women import spot
 # Two independent panels and their own overlapping front lap, sampled from the original pilot cutter.
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' split wrap'
  f.grid(n,n,[[p(cut(4,s,t,u)) for u in (0,.21,.53,.8,1)] for t in (0,.40,.77,1)],lambda i,j:SLATE if i==2 or j==3 else NAVY)
  def flap(t,q):
   a=.21+t*.12+q*(2.44-.42*t);h=533-t*(108+94*(1-q))
   return p(spot([(318,123,128),(438,117,118),(511,86,84),(535,78,71)],s*a,h,7))
  f.grid(n+' flap',n,[[flap(t,q) for q in (0,.32,.72,1)]for t in (0,.55,1)],lambda i,j:NAVY if j else SLATE)
 n='Right signal mantle'
 def drape(t,q,h=0):
  a=q*pi;x=-42-t*(69+33*sin(a))-(8+17*t)*sin(a);y=-(58+24*t+h)*cos(a);z=693+27*sin(a)-t*(78+10*q)+31*sin(t*pi)
  return p((x-h*sin(a),y,z))
 f.grid(n,n,[[drape(t,q) for q in (0,.04,.32,.68,.96,1)] for t in (0,.4,.92,1)],lambda i,j:TEA if i==2 or j in (0,4) else SLATE)
 for rear in (False,True):
  def q(t,u):return drape(t,1-u if rear else u,2)
  ribbon(f,n+' stem'+str(rear),n,[q(t,.22) for t in (.15,.45,.75,.93)],2,TEA)
  for t in (.48,.77):
   f.make(n+' leaf'+str(rear)+str(t),n,[q(t,.22),q(t-.04,.11),q(t+.08,.11)],[(0,1,2)],TEA)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:clothes(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  floor=min((o.matrix_world@v.co).z for v in o.data.vertices) if n.endswith(tuple(TOES)) else None
  if n.startswith('Joined') or n in ('Throat and head',):components(o,largest_only=True)
  else:components(o,limit=.001 if ('fan' in n or 'toe' in n or 'hallux' in n or 'feather' in n) else .005)
  reduce(o,cap);normalize(o)
  if floor is not None:
   inv=o.matrix_world.inverted()
   oldmin=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=max(0,oldmin-floor)*max(0,1-(q.z-oldmin)/.04);v.co=inv@q
  o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'641 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'641.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
  a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
  if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
