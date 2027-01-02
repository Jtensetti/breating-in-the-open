"""642 Bell Singer: articulated singing throat, independent gilded stole and split silk robe."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from bird_original_men import UNIT,TOES
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/642.glb';EXPECTED='a401767546c77e23d59194660554ffe18766d68e1562b7771e6559aa1320e379';U=1000*UNIT[3]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-.92))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
DARK,BASE,VANE,TIP,COAT,WARM=map(rgb,('352c37','464050','f3e5d7','f6e8db','deccc1','efdbcb'))
TEA=rgb('dfb77d');FLAX=rgb('ceb095');STORM=rgb('213d32');GOLD=rgb('e2ab52');POPPY=rgb('b4201e');INK=rgb('1f1923')
MID={'Bill':94,'Brow and gaze':160,'Swept crest':260,'Joined chest and wing roots':360,'Joined legs and scaled ankles':430,'Nape feathers':90,'Throat and head':0,'Bound waist':125,'Crossed silk lapels':110,'Five gold clasps':100,'Reversible blue vine':0,'Sash ribbons':110,'Singing mandible':80}
FAR={'Bill':26,'Brow and gaze':32,'Swept crest':0,'Joined chest and wing roots':64,'Joined legs and scaled ankles':84,'Nape feathers':10,'Throat and head':0,'Bound waist':22,'Crossed silk lapels':22,'Five gold clasps':20,'Reversible blue vine':0,'Sash ribbons':32,'Singing mandible':20}
for side in ('Left','Right'):
 for sec,k,l in [('coverts',132,0),('coat hem',300,0)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=52;FAR[side+' fan '+str(j)]=0
 for toe in TOES:MID[side+' '+toe]=42;FAR[side+' '+toe]=8
for j in (-1,0,1):MID['Tail fan '+str(j)]=100;FAR['Tail fan '+str(j)]=0
def vane(f,n,start,end,width,axis,bend,bands,ts=(0,.49,1),ridge=True,depth=.35):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();normal=ac.cross(delta).normalized();rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  rows.append([p(v+j*r*ac+normal*(1-abs(j))*r*depth) for j in ((-1,0,1) if ridge else (-1,1))])
 f.grid(n,n,rows,lambda i,j:bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands)))])
def fit_plumage(f):
 z=548
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=175+41*a;y=-37+75*a
   for j in range(2):
    start=(s*(145+14*a+10*j),y*.56,z-6-j*12);end=(s*(x+5*j),y+9*j,z-210-67*a+10*j+7*sin(13*a))
    vane(f,n,start,end,22,(s*.86,1,0),(s*(13+5*a),1,0),[BASE,DARK],ridge=False)
   vane(f,n,(s*(118+27*a),y*.65,z+73),(s*(x-3),y,z-64-46*a),19,(s*.86,1,0),(s*9,0,0),[VANE,TIP],ridge=False)
  n=side+' coverts'
  def covert(v):
   x,y,z=v;return (x,y,z-41*min(1,max(0,(z-576)/112)))
  for j,i in ((0,0),(0,5),(2,2)):
   a=i/5;x=91+29*a+j*13;y=-23+a*47
   vane(f,n,covert((s*x,y*.74,z+142-j*30-7*a)),covert((s*(x+35+12*a),y*1.56,z+54-j*33-19*a)),16,(.7*s,1,0),(s*11,-6,7),[COAT,WARM],ridge=False)
  n='Swept crest'
  for i in (0,4,8,13):
   q=i/14;p0=(s*(6+31*q)*.91,-34+34*q,884-31*q);p1=(s*(9+26*q),124-46*q+7*sin(17*q),906-98*q+9*sin(31*q))
   vane(f,n,p0,p1,8,(s*(1-q),-.4*q,q),(s*11,8,55),[rgb('bf271c') if i<8 else DARK,DARK],ridge=False)
  for i in (3,10):
   q=i/14;p0=(s*(6+31*q)*.91,-34+34*q,884-31*q)
   vane(f,n,p0,(s*24*q,28+14*q,912-26*q),9,(1,0,0),(0,-9,4),[rgb('b41d21'),rgb('e6452c')],ridge=False)
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (0,2,3):
   a=j+(i-1.5)*.24
   def t(v):
    x,y,z=v;n=min(1,max(0,(543-z)/300));return (.94*x,y+12+19*n,z+74*n)
   vane(f,n,t((a*20,66,z-6)),t((a*69,183,z-485+48*abs(a))),20,(1,0,0),(a*4,13,8),[BASE,DARK],ridge=i==2,depth=.7)
  a=j
  vane(f,n,t((a*20,68,z-6)),t((a*69,197,z-299+48*abs(a))),20,(1,0,0),(a*4,13,8),[VANE,TIP],ridge=False)
def throat(f,d):
 n='Throat and head';z=859;w=22;scale=.91
 r=[(686,32,31,0,0),(704,36,35,0,2),(717,w,36,0,2)]+[(h,w*(1-.09*sin(i)),w+1,0,3) for i,h in enumerate(range(728,z-44,13))]+[(z+h,a*scale,b*scale,0,y) for h,a,b,y in [(-43,30,34,2),(-32,34,38,-3),(-17,38,43,-5),(-8,40,44,-6),(4,40,45,-6),(17,36,42,-5),(27,33,38,-3),(35,26,28,0),(40,16,19,1),(42,6,9,3)]]
 if d==120:r=[x for x in r if x[0] in (686,717,754,793,816,842,863,894,901)]
 count=12 if d==40 else 8
 f.grid(n,n,[[p((x+w*sin(a*tau/count),y-dep*cos(a*tau/count),h)) for a in range(count)]for h,w,dep,x,y in r],lambda i,j:rgb('f8efe9') if 817<r[i][0]<869 and min(j,count-1-j)<count*.36 else rgb('211d26'),True)
def clothes(f,d):
 from bird_original_men import taper
 from bird_women import spot
 n='Reversible blue vine'
 rails=[(145,-157,108),(134,-155,201),(132,-153,289),(115,-152,414),(99,-124,568),(82,-91,664),(65,-56,696),(61,-15,719),(61,15,719),(65,60,697),(82,84,653),(106,111,558),(126,128,410),(141,133,287),(144,152,196),(157,154,112)]
 def stole(t,u,lift=0):
  v=u*2-1;w=t*15;i=min(14,int(w));x,y,h=Vector(rails[i]).lerp(Vector(rails[i+1]),w-i)
  a=pi*min(1,max(0,(w-5)/5));hem=max(0,1-min(t,1-t)*5);r=lift+2.7*sin(v*5+17*t)
  return p((-x+(21+5*hem)*v+11*hem*sin(w*5),y-r*cos(a),h+v*hem*27*cos(t*34)+r*sin(a)))
 cols=(0,.08,.28,.5,.72,.92,1) if d==40 else (0,.12,.88,1);rows=([i/30 for i in range(31)] if d==40 else [i/15 for i in (0,2,4,5,7,8,10,12,15)])
 f.grid(n,n,[[stole(t,q) for q in cols]for t in rows],lambda i,j:rgb('f6dbaa') if j in (0,len(cols)-2) else rgb('212645'))
 for rear in (False,True):
  for t in ((.12,.21,.30) if d==40 else (.17,.29)):
   t=1-t if rear else t
   f.grid(n,n,[[stole(t+dt,.5+u,3.8) for u in (-.03,.03)] for dt in (-.025,0,.025)],rgb('e2ab52'))
 if d==40:return
 for side,s in (('Left',1),('Right',-1)):
  n=side+' coat hem'
  f.grid(n,n,[[p(taper(3,s,t,u)) for u in (0,.075,.32,.61,.92,1)]for t in (0,.5,.92,1)],lambda i,j:rgb('c8a47a') if j in (0,4) or i==2 else rgb('e0c7a6'))
  def overlap(t,q):
   a=.07+t*(.1+.11*q)+q*(2.49-.55*t);h=538-t*(137+218*(1-q))
   return p(spot([(141,161,146),(402,151,143),(495,117,99),(541,85,72)],s*a,h,7))
  f.grid(n,n,[[overlap(t,q) for q in (0,.25,.65,1)]for t in (0,.5,1)],lambda i,j:rgb('f6dbaa') if j==0 else rgb('e6d2b8'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 throat(f,d);clothes(f,d)
 if d==120:fit_plumage(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n.startswith('Joined') or n in ('Bill',):components(o,largest_only=True)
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'642 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'642.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
