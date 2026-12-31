"""V106 Thermal Camera: fitted axial optics, layered copper feather silhouettes, crop vest and cargo trousers."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector,Euler
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from bird_women import UNIT,TOES
from v106 import LENS,BORE
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V106.glb';EXPECTED='cc26a23eaff10f9eb0844c7f64937ca78ebc4167e4d2ecd94a5c796c8f267db6';U=1000*UNIT[0]
def p(q):return Vector(q)*U
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
DARK='1f1923';COAL='373139';SLATE='564f57';COPPER='cc7440';GOLD='b58146';IRON='6b625e';IVORY='f8e6d3'
MID={'Bill':0,'Beak rim':46,'Brow and gaze':215,'Cropped vest':390,'Downy throat':130,'Hip harness':150,'Joined chest and wing roots':470,'Joined legs and scaled ankles':445,'Nape feathers':90,'Plum storm collar':160,'Swept copper crest':260,'Thermal camera':0,'Throat and head':200}
FAR={'Bill':0,'Beak rim':0,'Brow and gaze':22,'Cropped vest':48,'Downy throat':22,'Hip harness':0,'Joined chest and wing roots':66,'Joined legs and scaled ankles':116,'Nape feathers':8,'Plum storm collar':26,'Swept copper crest':28,'Thermal camera':0,'Throat and head':38}
for side in ('Left','Right'):
 for sec,m,f in [('ankle armour',75,16),('cargo pocket',80,0),('coverts',160,0)]:MID[side+' '+sec]=m;FAR[side+' '+sec]=f
 for i in range(5):MID[side+' fan '+str(i)]=64;FAR[side+' fan '+str(i)]=0
 for toe in TOES:MID[side+' '+toe]=36;FAR[side+' '+toe]=8
for j in (-1,0,1):MID['Tail fan '+str(j)]=100;FAR['Tail fan '+str(j)]=0

def vane(f,n,start,end,width,axis,bend,col,tip,ts=(0,.56,.8,1)):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();normal=ac.cross(delta).normalized();rows=[]
 radius={0:.22,.26:.9,.56:1,.8:.71,1:.028}
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*radius[t]
  # Retain exact edge/tip points of the folded source vane. A low-poly ribbon
  # preserves the feather silhouette without the longitudinal raised ridge.
  rows.append([p(v-r*ac),p(v+r*ac)])
 f.grid(n,n,rows,lambda i,j:rgb(tip if i==len(rows)-2 else col))
def fit_feathers(f):
 z=548
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=157+54*a;y=-37+75*a
   for j in range(2):
    vane(f,n,(s*(132+14*a+10*j),y*.55,z-6-j*12),(s*(x+7*j),y+9*j,z-206-64*a+12*j+7*sin(13*a)),22,(s*.89,1,0),(s*(13+5*a),1,0),COAL if j else DARK,COPPER,(0,.56,.8,1))
   vane(f,n,(s*(111+27*a),y*.65,z+73),(s*(x-3),y,z-64-46*a),18,(s*.75,1,0),(s*9,0,0),DARK,SLATE,(0,.56,1))
  n=side+' coverts'
  for j,i in ((0,1),(0,4),(1,3),(2,5)):
   a=i/5;x=84+32*a+j*13;y=-23+a*47
   vane(f,n,(s*x,y*.74,z+142-j*30-7*a),(s*(x+34+13*a),y*1.56,z+54-j*33-19*a),16,(.7*s,1,0),(s*11,-6,7),DARK,COPPER if j==0 else COAL,(0,.56,1))
  for j,i in ((0,1),(1,4),(2,3)):
   x=84+19*j+i*8;y=27+8*cos(.65*i)+4*j
   vane(f,n,(s*x,y*.72,z+132-41*j-7*i),(s*(x+30),y+9,z+25-61*j-9*i),17,(s*1,-.28,0),(s*4,11,0),DARK,COAL,(0,.56,1))
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i,layer in ((0,0),(3,0),(1,2),(2,1)):
   a=j+(i-1.5)*.24;y=106+layer*10
   vane(f,n,(a*21,57+layer*7,z-4),(a*52,y,z-291+layer*54+36*abs(a)),19,(1,0,0),(4*a,14,8),COAL if layer<2 else DARK,COPPER,(0,.56,.8,1))
 n='Swept copper crest'
 for s in (-1,1):
  for h,j in (((.27,1),(.7,1)) if s==1 else ((.48,1),)):
   start_pos=(s*(4+32*h),-34+38*h+j*15,855-34*h)
   end=(s*(18+66*h),93+38*sin(pi*h)-42*h+j*19,900-117*h+16*sin(24*h+j)+4*j)
   vane(f,n,start_pos,end,10+4*j,(s*(1-h),-.4*h,h),(s*12,6,25),COAL,COPPER if j else SLATE,(0,.56,1))
def far_cargo(f):
 def box(name,source,center,size,color,rotation):
  c=Vector(center);m=Euler(rotation,'XYZ').to_matrix();x,y,z=Vector(size)*.5
  vs=[p(c+m@Vector(q))for q in ((-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z))]
  f.make(name,source,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lambda i:rgb(color[1] if i in (1,2) else color[0]),True)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' cargo pocket';box(n,n,(s*101,-62,350),(64,44,96),('866034','a47743') if s<0 else ('766461','8b7871'),(.05,-s*.27,s*.22))
  if s<0:box('Upper cargo pouch',n,(-79,-52,427),(49,41,37),('754b31','866034'),(.12,.35,-.3))
 n='Hip harness';k=6
 f.grid('Hip waist belt',n,[[p((w*sin(tau*j/k),-dep*cos(tau*j/k),z))for j in range(k)]for z,w,dep in ((535,78,67),(553,71,60))],rgb('754b31'),True,False)
 for s in (-1,1):
  centers=[Vector((s*93,-48,480)),Vector((s*59,-58,530)),Vector((s*48,-53,547))]
  f.grid('Cargo harness strap',n,[[p(c+Vector((s*w,0,0)))for w in (-8,8)]for c in centers],rgb('be8556'))

def optics(f,d):
 n='Bill';k=14 if d==40 else 6
 beak=[(38,19,-9,16),(50,19,-11,19),(59,16,-14,17),(72,13,-21,14),(79,9,-27,11),(82,5,-36,8),(80,1,-45,1)]
 if d==120:beak=[beak[i] for i in (0,1,3,5,6)]
 f.grid(n,n,[[p((w*sin(tau*j/k),-y,828+h+dep*cos(tau*j/k)))for j in range(k)]for y,w,h,dep in beak],lambda i,j:rgb(GOLD if i==0 and j in (2,3,4) else COAL),True,True)
 n='Thermal camera';k=12 if d==40 else 6
 axis=BORE.normalized();x=Vector((1,0,0));z=axis.cross(x).normalized()
 stations=[(-14,15,IRON),(-3,15,IRON),(1,16,GOLD),(12,13,DARK),(15,14,GOLD),(29,11,IRON),(33,12,GOLD),(34,10,DARK)]
 if d==120:stations=[stations[i]for i in(0,2,6,7)]
 f.grid('Thermal camera barrel',n,[[p(LENS+t*axis+r*(x*cos(tau*j/k)+z*sin(tau*j/k)))for j in range(k)]for t,r,c in stations],lambda i,j:rgb(stations[i][2]),True,True)
 # Actual separate cheek recorder, from source dimensions. Rigid to camera bone.
 c=Vector((46,-21,805));w,h,l=7,13,11
 vs=[p(c+Vector((s*w,t*h,u*l)))for s,t,u in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 f.make('Thermal cheek recorder',n,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rgb(IRON),True)
 # Retain the rigid head-side mount strut rather than a floating optical barrel.
 k2=6 if d==40 else 3
 centers=list(map(Vector,[(44,-11,821),(43,-35,821),(40,-56,829)]));rings=[]
 for i,c in enumerate(centers):
  direction=(centers[min(i+1,2)]-centers[max(i-1,0)]).normalized();a=direction.cross(Vector((0,0,1))).normalized();b=direction.cross(a).normalized()
  rings.append([p(c+4*(a*cos(tau*j/k2)+b*sin(tau*j/k2)))for j in range(k2)])
 f.grid('Thermal camera mounting rail',n,rings,rgb(GOLD),True,True)
 # Blue-black lens disk inside the brass rim; no emission implied.
 c=LENS+34*axis;r=8
 f.make('Thermal lens',n,[p(c+r*(x*cos(tau*j/k)+z*sin(tau*j/k)))for j in range(k)],[tuple(range(k))],rgb('234155'))

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 optics(f,d)
 if d==120:fit_feathers(f);far_cargo(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n=='Swept copper crest':
   # Hull only the upper swept crown. Lower separated tips stay as vanes:
   # bridging those tips to the crown would fill the clearance above the plum collar.
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if (o.matrix_world@v.co).z<1.79],context='VERTS');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update();hull(o,rig)
  components(o,limit=.003 if d==40 else .009,largest_only=n.startswith('Joined') or n=='Throat and head')
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();o.data.validate();bounded_uv(o)
  if n=='Thermal camera' and o.name!='Thermal lens':o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware']);[setattr(q,'material_index',0) for q in o.data.polygons]
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V106 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V106.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n['name']:n for n in ng['nodes']}
 for b in lg['nodes']:
  a=nr.get(b['name'],{});q=b.get('rotation');r=a.get('rotation')
  if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b['rotation']=[-v for v in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
