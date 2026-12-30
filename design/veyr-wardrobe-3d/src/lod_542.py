"""542 City Interpreter: asymmetric gold-laurel mantle, violet split coat and crossed-wrist signing."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp,copysign
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from m542 import profile,U as U0
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/542.glb';EXPECTED='84121159af30db994990572015af23115a5220e6ec9c535581cd3ba78dd206f0';U=1000*U0
def p(x,y,t):return Vector((x*U,y*U,(926-t)*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
VIOLET=rgb('32253f');FAC=rgb('4e3b57');GOLD=rgb('e4ad62');TEAL=rgb('294753');BLUE=rgb('9daebd');DARKBLUE=rgb('718694');CREAM=rgb('efcca0');RUSSET=rgb('8d402c')
MID={'Broad chest':85,'Brushed waves and nape curls':255,'Cream inset and throat':100,'Cross wound mist sash':180,'Crow lines and walnut eyes':110,'Four openwork clasps':145,'Left hip knot and woven ends':180,'Mantle gold laurel':0,'Neck and face':285,'Pleated trouser seat':50,'Quiet smile':20,'Right half mantle':0,'Split violet court coat':300,'Standing split collar':125,'Sun wheel pin':145,'Swept moustache and silver beard':220,'Violet leaf facings':115}
FAR={'Broad chest':12,'Brushed waves and nape curls':32,'Cream inset and throat':0,'Cross wound mist sash':0,'Crow lines and walnut eyes':10,'Four openwork clasps':0,'Left hip knot and woven ends':0,'Mantle gold laurel':0,'Neck and face':45,'Pleated trouser seat':12,'Quiet smile':4,'Right half mantle':0,'Split violet court coat':0,'Standing split collar':25,'Sun wheel pin':0,'Swept moustache and silver beard':24,'Violet leaf facings':0}
for side in ('Left','Right'):
 for sec,k,l in [('forearm',145,24),('gathered cream trousers',155,30),('pale ram horn',215,42),('rolled linen cuff',75,18),('rolled violet sleeve',145,28),('russet boot',160,0),('signing hand',130,24)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
guide=profile([(141,44,40),(153,69,55),(171,100,66),(187,117,73),(205,118,78),(237,114,83,0,-2),(270,108,80,0,-1),(288,104,75),(311,99,72),(327,101,74),(348,94,69),(371,89,65),(394,97,70),(421,105,78,0,2),(470,115,84,0,3),(526,126,91,0,4),(589,139,97,0,4),(631,148,104,0,4),(680,157,110,0,4)])
def cloth(a,t,d=0):
 w,h,x,y,_=guide(t);v=max(0,(t-385)/295);g=exp(-((t-313)/52)**2)
 r=d+1.62*cos(6*a+.036*t)+1.08*sin(11*a+.032*t)+g*(2.88*sin(3*a+.097*t)+2.26*cos(6*a-.113*t))+v*(4.97*sin(11*a+.018*t)+2.24*cos(7*a+.013*t))
 z=t-v*v*(39*sin(a)**2+15*max(0,-cos(a))**2.5)
 return Vector((x+(w+r)*sin(a),y-(h+r)*cos(a),z))
def opening(t):return .015+.594*max(0,(212-t)/71)**1.11+.217*max(0,(t-398)/282)**.81
def clothfit(q):
 x,y,t=q;z=926-t;return p(x*(1+.035*ease((545-z)/120)),y*(1+.12*ease((545-z)/135)),t)
def panel(u,t):
 a=opening(t);return clothfit(cloth(a+u*(tau-2*a),t,2))
rails=[
    [(0,57,-76,182),(.08,107,-74,211),(.17,184,-51,249),(.26,210,-34,319),
     (.36,221,-15,395),(.48,204,21,453),(.65,226,-3,550),(.81,200,39,651),(1,227,35,753)],
    [(0,65,-40,158),(.08,139,-50,182),(.17,185,-25,237),(.26,205,5,311),
     (.36,215,13,370),(.48,211,52,448),(.65,204,36,550),(.81,218,58,681),(1,214,78,782)],
    [(0,74,2,146),(.08,143,11,166),(.17,179,26,226),(.26,193,52,303),
     (.36,189,76,362),(.48,179,93,446),(.65,187,94,546),(.81,183,116,661),(1,189,127,776)],
    [(0,71,34,152),(.08,104,61,184),(.17,141,72,231),(.26,139,81,285),
     (.36,146,91,352),(.48,147,107,427),(.65,140,123,523),(.81,143,133,630),(1,132,142,715)],
    [(0,55,52,156),(.08,48,69,181),(.17,43,89,223),(.26,37,93,274),
     (.36,32,93,330),(.48,29,111,390),(.65,20,118,481),(.81,17,131,562),(1,9,144,664)]]
paths=[profile(p) for p in rails]
def cape(u,v,d=0):
    points=[(k*.25,*path(v)[:3]) for k,path in enumerate(paths)]
    x,y,z,*_=profile(points)(u)
    angle=pi*.95*u+.52*v
    fold=(4.5+5*v)*sin(21*u+2.6*v)+2.41*cos(33*u-5*v)
    q=d+fold+5.88*cos(31*v-2*u)*exp(-((v-.061)/.083)**2)
    return Vector((-x-q*sin(angle),y-q*cos(angle),z+2.75*cos(14*u+6*v)))

def capefit(u,v,d=0):
 x,y,t=cape(u,v,d);z=926-t
 return p(x-18*ease((744-z)/150),y+65*ease((744-z)/160),t)
def garment(f,d):
 n='Right half mantle'
 us=(0,.017,.22,.38,.55,.72,.98,1) if d==40 else (0,.025,.32,.68,.975,1)
 vs=(0,.04,.12,.20,.29,.40,.52,.65,.78,.9,.98,1) if d==40 else (0,.12,.26,.45,.65,.83,.975,1)
 f.grid(n,n,[[capefit(u,v) for u in us] for v in vs],lambda i,j:GOLD if j in (0,len(us)-2) or i==len(vs)-2 else TEAL)
 # Paired leaves over the long tailored outer border. Fit to exact same rails and weights.
 n='Mantle gold laurel'
 for j in (0,1):
  for i in range(10 if d==40 else 4):
   count=10 if d==40 else 4;v=.18+i*(.70/count)
   def point(a,b):return capefit(1-a if j else a,b,1.0)
   f.make(n+str(j)+str(i),n,[point(.095,v),point(.19,v+.056),point(.096,v+.08),point(.065,v+.04)],[(0,1,2,3)],GOLD)
 if d==40:return
 n='Split violet court coat'
 us=(0,.035,.15,.28,.40,.50,.60,.72,.85,.965,1)
 ts=(142,205,340,394,526,680)
 f.grid(n,n,[[panel(u,t) for u in us] for t in ts],VIOLET)
 n='Cream inset and throat'
 f.grid(n,n,[[clothfit(cloth(opening(t)*u,t,-3)) for u in (-1,1)] for t in (177,218,347,395,526,680)],CREAM)
 n='Violet leaf facings'
 for s in (-1,1):
  f.grid(n+str(s),n,[[clothfit(cloth(s*a,t,6)) for a in (.19+.15*v,.235+.15*v)] for v,t in [(0,398),(.5,540),(1,677)]],GOLD)
 n='Cross wound mist sash'
 def band(a,t):
  q=cloth(a,t+4*sin(2*a+.7)+2.1*cos(4*a),12)
  q.x-=copysign(max(0,abs(q.x)-97)*.48,q.x);return p(q.x*1.045,q.y*1.046,q.z)
 f.grid(n,n,[[band(j*tau/10,t) for j in range(10)] for t in (346,373,403)],lambda i,j:BLUE if i else DARKBLUE,True)
 n='Left hip knot and woven ends'
 for j in range(2):
  rows=[]
  for v in (0,.5,1):
   rows.append([clothfit(Vector((43+v*(47-29*j)+(11+10*sin(v*1.62))*u,-95-9*j-13*sin(pi*.64*v)-3*u,386+(223-48*j)*v+14*u*v))) for u in (-1,1)])
  f.grid(n+str(j),n,rows,BLUE)
 n='Four openwork clasps'
 for t in (218,255,292,329):
  w=guide(t)[0]
  f.make(n+str(t),n,[clothfit(cloth(math.asin(x/w),t+z,9)) for x,z in ((-27,-4),(27,-4),(27,4),(-27,4))],[(0,1,2,3)],GOLD)
 n='Sun wheel pin'
 f.make(n,n,[p(-57+17*sin(j*tau/6),-92,184+14*cos(j*tau/6)) for j in range(6)],[tuple(range(6))],GOLD)
 for sign in (-1,1):
  n=('Left' if sign>0 else 'Right')+' russet boot'
  def foot(x,y,t):return p(sign*(76+x-.167*y),y+.167*x,t)
  f.grid(n+' toe',n,[[foot(x,y,t) for x,t in ((-w,top),(w,top),(w,low),(-w,low))] for y,w,top,low in ((-114,14,887,926),(-92,34,877,926),(-29,30,853,919),(25,23,882,920))],RUSSET,True,True)
  f.grid(n+' shaft',n,[[p(sign*(76+w*sin(j*tau/5)),y-h*cos(j*tau/5),t) for j in range(5)] for t,w,h,y in ((750,40,44,2),(795,36,39,2),(847,30,33,-2),(886,31,39,-7))],RUSSET,True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 garment(f,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and (n.endswith((' russet boot',' signing hand')) or n=='Brushed waves and nape curls'):hull(o,rig)
  elif n in ('Broad chest','Pleated trouser seat') or n.endswith((' gathered cream trousers',' pale ram horn',' forearm',' rolled violet sleeve',' rolled linen cuff')):components(o,largest_only=True)
  else:components(o,limit=.006 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('russet boot'):
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor*ease((.15-q.z)/.15);v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'542 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'542.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
