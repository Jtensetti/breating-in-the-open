"""711 Snow Pass Tracker, explicit quilt skirt, diamond and brush cuts, retaining the validated close rig."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from m711 import surface
from math import sin,cos,tau,pi,exp
U=1810/910
NEAR=ROOT/'rigged/711.glb';EXPECTED='b337105524e06192143c60c4890c47ffd39ba0469edb3d08e2a455c50c5cca98'
def p(v):return Vector(v)*U
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Diamond tail flap':0,'Winter brush':0,'Gaze':180,'Harness yoke and sternum strap':130,'Mask and ruff':620,'Seat and fly':42,'Standing wind collar':145,'Storm plackets':80,'Throat wrap':90,'Tufted ears':110,'Waist belt and double keepers':120}
FAR={'Diamond tail flap':0,'Winter brush':0,'Gaze':12,'Harness yoke and sternum strap':0,'Mask and ruff':72,'Seat and fly':12,'Standing wind collar':30,'Storm plackets':10,'Throat wrap':12,'Tufted ears':30,'Waist belt and double keepers':0}
for side in ('Left','Right'):
 for n,m,fa in [('bellows pocket',78,14),('channel quilt and split skirt',350,0),('dark paw',125,24),('laced boot',145,0),('lined cuff',68,0),('ribbed gaiter',155,0),('snow trousers',220,60),('storm sleeve',270,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
BOD=[(327,122,105,0,9),(387,115,98,0,10),(440,108,95,0,8),(482,101,91,0,6),(523,88,77,0,4),(552,75,68,0,1),(573,56,56,0,0),(591,54,55,0,0),(604,58,56,0,0),(612,56,55,0,0),(630,61,61,0,-4),(654,71,71,0,-9),(677,73,71,0,-9),(702,79,63,0,-5),(719,89,55,0,-1),(730,76,48,0,2),(745,45,38,0,2),(750,36,32,0,2)]
TAIL=[(108,2,2,0,153),(131,14,15,0,159),(166,28,30,0,162),(220,44,44,0,164),(255,46,46,0,163),(297,50,53,0,159),(335,47,51,0,155),(390,41,43,0,142),(431,31,34,0,126),(462,26,26,0,108),(487,21,24,0,93),(512,15,18,0,71)]
TRACK=[(71,512),(97,483),(121,439),(144,383),(156,322),(164,246),(163,169),(153,108)]
class TrackerFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
  if source in ('Winter brush','Diamond tail flap') or 'quilt and split skirt' in source:
   explicit=[]
   for v in coords:
    x,y,z=Vector(v)/U;d='.L' if source.startswith('Left') else '.R'
    if source=='Winter brush':
     i=next((i for i in range(6) if z>=TRACK[i+1][1]),5)
     w=chain(['brush_%02d'%j for j in range(7)],i+(TRACK[i][1]-z)/(TRACK[i][1]-TRACK[i+1][1]))
    elif source=='Diamond tail flap':w=mix('hips','diamond',ease((570-z)/46))
    elif z<548:
     follow=ease((526-z)/112);rear=ease((y+32)/90);hem=ease((401-z)/112)
     w={k:v for k,v in (('hips',1-follow),('vent'+d,follow*rear),('panel'+d,follow*(1-rear)*(1-hem)),('hem'+d,follow*(1-rear)*hem)) if v>0}
    else:w=chain(['hips','spine','chest'],(z-548)/69)
    explicit.append(w)
  return super().make(name,source,coords,faces,col,closed,explicit)
def skirt(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' channel quilt and split skirt'
  def pt(t,z):
   v=max(0,(580-z)/253);a=.012+.255*v**.72+.012*max(0,z-686);a+=t*(pi-.565*min(1,max(0,(575-z)/142)**.69)-a)
   q=Vector(surface(BOD,s*a,z,2.1));q.y+=max(0,-cos(a))**5*(exp(-((z-500)/43)**2)*9+3);q.z+=v**1.95*(22*cos(a)-4+2.6*sin(a*5))
   dr=ease((522-q.z)/138);q.x*=1+.12*dr;q.y*=1+(.21 if q.y<0 else .025)*dr
   return p(q)
  f.grid(n,n,[[pt(t,z) for t in (0,.08,.32,.67,.92,1)] for z in (327,430,573,630,702,745)],lambda i,j:rgb('aa6740') if j in (0,4) else rgb('902e21'))
def tail(f,d=120):
 n='Winter brush';rr=TAIL if d==40 else [TAIL[i] for i in (0,2,4,5,7,9,10,11)]
 sides=12 if d==40 else 8
 rows=[]
 for z,w,h,x,y in rr:
  rows.append([p((w*sin(a),y-h*cos(a)+13*ease((468-z)/165),z)) for a in [tau*j/sides for j in range(sides)]])
 f.grid(n,n,rows,lambda i,j:rgb('f4cea8' if rr[i][0]<255 else ('c75a25' if j%2 else 'b95122')),True,True)
def diamond(f,d=120):
 n='Diamond tail flap'
 def pt(u,v):
  a,b=(u+v)*.5,(u-v)*.5;z=496+45*a+25*max(0,a)+8*abs(b);x=(40-14*max(0,a))*b
  return p((x,74+.72*(566-z)-.002*x*x+10*ease((567-z)/52),z))
 ts=(-1,-.66,0,.66,1) if d==40 else (-1,0,1)
 f.grid(n,n,[[pt(u,v) for u in ts] for v in ts],lambda i,j:rgb('b5654e' if (i+j)%2==0 else '914739'))
def harness(f):
 n='Harness yoke and sternum strap'
 def strip(route):
  points=list(map(Vector,route));rows=[]
  for i,q in enumerate(points):
   tangent=points[min(i+1,len(points)-1)]-points[max(0,i-1)];a=tangent.cross(Vector((0,1,0))).normalized()
   rows.append([p(q+a*w) for w in (-9,9)])
  f.grid(n,n,rows,rgb('f2d5a5'))
 for s in (-1,1):
  strip([(s*x,y,z) for x,y,z in [(6,-89,666),(36,-72,701),(54,-35,731),(59,0,742),(47,47,719),(21,64,682),(7,69,665)]])
 strip([(0,-90,668),(0,-78,630),(0,-72,586)])
 strip([(0,71,667),(0,67,630),(0,72,580),(0,79,547)])
def belt(f):
 n='Waist belt and double keepers';f.grid(n,n,[[p((65*sin(j*tau/8),-65*cos(j*tau/8),z)) for j in range(8)] for z in (574,596)],rgb('67483a'),True)
def gaiters(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' ribbed gaiter';f.grid(n,n,[[p((s*47+w*sin(j*tau/6),4-h*cos(j*tau/6),z)) for j in range(6)]for z,w,h in ((100,22,22),(147,25,26),(202,31,31))],lambda i,j:rgb('795b47' if j%2 else '67483a'),True,True)
def sleeves(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' storm sleeve'
  f.grid(n,n,[[p((s*x+w*sin(j*tau/6),y-d*cos(j*tau/6),z)) for j in range(6)]for z,x,y,w,d in ((468,135,-18,17,18),(537,122,-11,25,26),(607,97,5,33,35),(698,79,-1,26,29),(725,68,1,11,14))],rgb('902e21'),True,False)
  n=side+' lined cuff'
  f.grid(n,n,[[p((s*(135-.25*(z-470)+(22)*sin(j*tau/6)),-18-22*cos(j*tau/6),z+6*sin(j*tau/6))) for j in range(6)]for z in (464,497)],rgb('795b47'),True,False)
def boots(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' laced boot'
  def q(x,y,z):return p((s*(47+x-y*.108),y+.108*x,z))
  rows=[]
  for y,w,z,top in [(-99,17,0,17),(-79,28,0,29),(-41,25,3,41),(-4,21,12,56),(27,17,11,40)]:
   rows.append([q(w, y,z),q(-w,y,z),q(-w,y,top),q(w,y,top)])
  f.grid(n,n,rows,rgb('4a3935'),True,True)
  f.grid(n+' shaft',n,[[p((s*47+21*sin(j*tau/6),4-23*cos(j*tau/6),z)) for j in range(6)]for z in (45,112)],rgb('4a3935'),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=TrackerFit(rig,old);parts=f.parts

 if d==120:skirt(f);tail(f);diamond(f);harness(f);belt(f);gaiters(f);boots(f);sleeves(f)
 else:tail(f,40);diamond(f,40)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Mask and ruff','Throat wrap','Standing wind collar') else components(o,limit=.0001 if 'ear' in n or 'Gaze'==n else (.001 if d==40 else .009))
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'711 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'711.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
