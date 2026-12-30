"""531 Feast by the Hearth: independent curled horns, striped apron, open lacing, floral headscarf and wooden clogs on approved dance rig."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips
from m531 import profile,U
NEAR=ROOT/'rigged/531.glb';EXPECTED='2630c3cb981e322d3e1ccc3736eb3888c38d92563ade9bd2090c5743c23212c2'
U*=1000
def p(x,y,z):return Vector((x*U,y*U,(873-z)*U))
MID={'Apron strings and bow':245,'Claret bodice':160,'Flowered kerchief':250,'Gathered charcoal skirt':380,'Hazel eyes and freckles':90,'Individual kerchief fringes':125,'Nape and parting':90,'Neck and upper torso':220,'Pinstriped amber apron':255,'Portrait':290,'Scarf crown':150,'Smile':30,'Three laced openings':350}
FAR={'Apron strings and bow':0,'Claret bodice':0,'Flowered kerchief':0,'Gathered charcoal skirt':0,'Hazel eyes and freckles':10,'Individual kerchief fringes':0,'Nape and parting':20,'Neck and upper torso':44,'Pinstriped amber apron':0,'Portrait':44,'Scarf crown':0,'Smile':4,'Three laced openings':0}
for side in ('Left','Right'):
 for sec,k,l in [('annulated horn',175,0),('arm',155,35),('ear',42,0),('gathered upper sleeve',125,0),('hand',90,20),('leather clog',155,0),('leg',105,22),('shoulder piece',155,0),('temple curls',65,15)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
for n in MID:MID[n]=max(12,round(MID[n]*.95))
AMBER=(.61,.26,.055);STRIPE=(.34,.075,.025);YELLOW=(.77,.41,.09);WINE=(.20,.025,.025);SCARF=(.42,.035,.025)
CORAL=(.85,.31,.10);LEAF=(.25,.25,.06);CREAM=(.85,.65,.41);HORN=(.32,.15,.07);HONEY=(.54,.29,.12);SHOE=(.23,.09,.03);GOLD=(.65,.32,.06)
def horn(f,s):
 n=('Left' if s>0 else 'Right')+' annulated horn'
 guide=profile([(-.03,25,-20,53,22),(0,28,-20,50,21),(.13,42,-19,39,20),(.26,60,-9,34,18.3),(.39,74,11,38,17),(.51,81,35,54,15.2),(.62,83,43,73,13.2),(.73,80,40,91,11),(.83,72,29,101,8.5),(.93,61,13,102,5.6),(1,52,1,93,.7),(1.04,49,-2,88,.19)])
 def center(t):x,y,z,*_=guide(t);return Vector((s*x,y,z))
 rr=[]
 for t in (0,.23,.49,.76,1):
  c=center(t);axis=(center(min(1.04,t+.015))-center(max(-.03,t-.015))).normalized()
  yy=axis.cross(Vector((.6*s,-.62,.65))).normalized();zz=axis.cross(yy)
  w=guide(t)[3]*.99
  rr.append([p(*(c+w*(yy*sin(j*tau/4)+zz*cos(j*tau/4)))) for j in range(4)])
 f.grid(n,n,rr,lambda i,j:HORN if i%2 else HONEY,True,True)
def ear(f,s):
 n=('Left' if s>0 else 'Right')+' ear';skin=(.44,.145,.07);inner=(.32,.08,.04)
 coords=[p(s*x,y,z) for x,y,z in [(46,-13,70),(60,-15,68),(70,-14,79),(62,-17,93),(43,-14,98),(55,-21,84)]]
 f.make(n,n,coords,[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5)],lambda i:inner if i==2 else skin)
def shoe(f,s):
 n=('Left' if s>0 else 'Right')+' leather clog'
 # Source-fitted forward turned toe, broad vamp and raised heel.
 rr=[]
 for y,w,top,low in [(-110,12,840,858),(-88,29,829,868),(-7,25,813,850),(29,17,822,873)]:
  rr.append([p(s*(52+x-.15*y),y+.15*x,z) for x,z in [(-w,top),(w,top),(w,low),(-w,low)]])
 f.grid(n,n,rr,lambda i,j:SHOE if j!=2 else (.10,.045,.02),True,True)
dims=profile([(323,70,58,2),(349,82,69,4),(382,105,86,8),(426,126,101,12),(482,139,112,14),(549,148,121,15),(615,160,129,15),(690,173,140,14),(780,190,154,17)])
def folds(a,t):
 v=(t-323)/457;return (3+5*v)*sin(16*a+1.4*v)+2.5*sin(9*a-2*v)+1.4*cos(32*a-v)
def skirt(f):
 n='Gathered charcoal skirt';WOOL=(.052,.043,.039)
 rr=[]
 for t in (323,426,549,680,780):
  row=[]
  for j in range(10):
   a=tau*j/10;rx,ry,y,*_=dims(t);v=(t-323)/457;h=2+2.8*sin(16*a+1.4*v)+1.2*sin(9*a-2*v)
   row.append(p((rx+h)*sin(a),y-(ry+h)*cos(a),t+v*v*(14*cos(2*a)+4*sin(11*a)+3*cos(5*a))))
  rr.append(row)
 f.grid(n,n,rr,lambda i,j:WOOL if j%2 else (.068,.054,.047),True)
def bodice(f):
 n='Claret bodice'
 rr=[]
 body=profile([(231,92,90,0,-17),(243,93,90,0,-16),(255,92,89,0,-17),(270,88,82,0,-13),(288,79,70,0,-5),(299,76,65),(316,75,63),(327,77,65),(334,80,68)])
 for t in (231,265,299,334):
  w,h,x,y,*_=body(t)
  rr.append([p((w+7)*sin(a),y-(h+7)*cos(a),t+max(0,(246-t)/15)*11*cos(a)**2+max(0,(t-317)/17)*21*max(0,cos(a))**4) for a in [tau*j/10 for j in range(10)]])
 f.grid(n,n,rr,WINE,True)
def top(f,s):
 n=('Left' if s>0 else 'Right')+' gathered upper sleeve'
 rr=[]
 for t,w,h,cx,y in [(174,24,33,94,1),(211,36,49,105,1),(247,37,42,110,1),(265,34,41,111,1)]:
  rr.append([p(s*(cx+w*sin(j*tau/6)),y-h*cos(j*tau/6),t-8*s*sin(j*tau/6)) for j in range(6)])
 f.grid(n,n,rr,lambda i,j:CREAM if j%2 else (.71,.51,.31),True)
 n=('Left' if s>0 else 'Right')+' shoulder piece'
 rows=[]
 for x,y,z in [(69,-78,244),(73,-59,206),(72,-26,163),(72,1,156),(73,45,187),(74,52,244)]:
  rows.append([p(s*(x+k),y,z) for k in (-10,10)])
 f.grid(n,n,rows,WINE)
 rr=[]
 for t,w,h in [(169,89,54),(205,93,70),(249,91,88)]:
  rr.append([p(s*w*sin(a),-h*cos(a)+6,t) for a in (1.55,2.25,pi)])
 f.grid(n+' back',n,rr,WINE)
def apron(f):
 n='Pinstriped amber apron'
 def q(u,v):
  a=(2*u-1)*(1.08-.23*v);t=340+17*cos(a)**3+v*(308-22*abs(2*u-1)**2)
  x,y,c,*_=dims(t);r=11+max(-1,folds(a,t)*.51)
  return p((x+r)*sin(a),c-(y+r)*cos(a)-6,t)
 f.grid(n,n,[[q(j/8,v) for j in range(9)] for v in (0,.25,.65,1)],lambda i,j:STRIPE if j%2==0 else AMBER)
def bow(f):
 n='Apron strings and bow'
 # Two separate long patterned tie ends and two knot loops, not a generic solid bow.
 for s in (-1,1):
  f.grid(n+' loop'+str(s),n,[[p(s*(v*42+2+8*sin(pi*v)),91+18*sin(v*pi)+8*v-7,337+v*19+15*sin(v*pi*1.72)+(u-.5)*(11+4*v)) for u in (0,1)] for v in (0,.52,1)],AMBER)
  rr=[]
  for v in (0,.35,.72,1):
   row=[]
   for u in (0,.5,1):
    t=338+v*(241+16*s)+u*8;x=s*(6+v*21)+(u-.5)*(16+18*v);w,d,c,*_=dims(t)
    y=d+c+12+4*sin(9*v+.52*s)+2*sin(u*12)+max(0,folds(pi-x/w,t));row.append(p(x,y,t))
   rr.append(row)
  f.grid(n+' tail'+str(s),n,rr,lambda i,j:AMBER if j==0 else STRIPE)
 # short visible knot
 f.make(n+' knot',n,[p(x,101,z) for x,z in ((-10,328),(10,328),(11,346),(-11,346))],[(0,1,2,3)],AMBER)
def scarf(f):
 sd=profile([(16,6,11,11),(19,26,28,12),(35,43,48,18),(57,50,52,23),(84,49,53,26),(106,48,50,31),(128,44,32,29),(143,41,20,20)])
 n='Scarf crown'
 def top(a,t):
  w,d,y,*_=sd(t);return p(w*sin(a),y+d*cos(a),t)
 f.grid(n,n,[[top((j/4-.5)*3.58,t) for j in range(5)] for t in (16,35,76,143)],SCARF)
 n='Flowered kerchief'
 def pt(u,v,depth=0):
  t=76+v*(160-71*abs(u)**1.21);x=u*(47+27*sin(v*1.62))+.038*v*t
  y=sd(76)[1]+sd(76)[2]+v*25-26*u*u+6*sin(9*u+3*v)+2.5*cos(18*u+v)+depth
  return p(x,y,t)
 f.grid(n,n,[[pt(u,v) for u in (-1,-.5,0,.5,1)] for v in (0,.33,.68,1)],SCARF)
 # Three warm stylised blooms on the scarf, each a diamond backed by a green leaf.
 for i,(u,v) in enumerate(((0,.3),(-.52,.62),(.48,.74))):
  f.make(n+' flower'+str(i),n,[pt(u+a,v+b,8) for a,b in [(0,-.08),(.12,0),(0,.08),(-.12,0)]],[(0,1,2,3)],CORAL)
  f.make(n+' leaf'+str(i),n,[pt(u-.15,v-.07,8),pt(u-.31,v-.12,8),pt(u-.21,v,8)],[(0,1,2)],LEAF)
 n='Individual kerchief fringes'
 for j in range(7):
  u=(j-3)/3;c=pt(u,1)
  f.make(n+str(j),n,[c+Vector((-4,1,0)),c+Vector((4,1,0)),c+Vector((5,5,-65-12*(1-abs(u)))),c+Vector((-2,5,-64-12*(1-abs(u))))],[(0,1,2,3)],SCARF)
def laces(f):
 n='Three laced openings';body=profile([(231,92,90,0,-17),(243,93,90,0,-16),(255,92,89,0,-17),(270,88,82,0,-13),(288,79,70,0,-5),(299,76,65),(316,75,63),(327,77,65),(334,80,68)])
 def pt(a,t):
  w,h,x,y,*_=body(t);return p((w+7)*sin(a),y-(h+7)*cos(a),t+max(0,(246-t)/15)*11*cos(a)**2+max(0,(t-317)/17)*21*max(0,cos(a))**4)
 for i,(a,t,count) in enumerate(((0,237,4),(-1.35,265,2),(1.35,265,2))):
  for j in range(count):
   for s in (-1,1):
    q=pt(a+s*.18,t+j*22);r=pt(a-s*.18,t+(j+1)*22)
    f.make(n+str(i)+str(j)+str(s),n,[q+Vector((0,-1,-1.7)),q+Vector((0,-1,1.7)),r+Vector((0,-1,1.7)),r+Vector((0,-1,-1.7))],[(0,1,2,3)],GOLD)
def remove_small(ob,keep_diag,boxes=False):
 # Preserve the authored structural cases, particularly their thick cuboid gussets;
 # remove narrow decorative pins and stitches. A 12-triangle gusset is identifiable
 # by its closed corner graph and large spatial extent.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
 unseen=set(bm.verts);groups=[]
 while unseen:
  q=[unseen.pop()]
  for v in q:
   for e in v.link_edges:
    u=e.other_vert(v)
    if u in unseen:unseen.remove(u);q.append(u)
  dx=Vector(tuple(max(v.co[k] for v in q)-min(v.co[k] for v in q) for k in range(3)))
  groups.append((q,dx.length))
 if boxes:
  valid=[g for g in groups if len(g[0])==8 and g[1]>.10]
  if not valid:valid=[max(groups,key=lambda g:g[1])]
 else:valid=[g for g in groups if g[1]>=keep_diag] or [max(groups,key=lambda g:g[1])]
 retain={v for g,d in valid for v in g}
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in retain],context='VERTS')
 bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:
  apron(f);bow(f);scarf(f);laces(f);skirt(f);bodice(f)
  for s in (-1,1):horn(f,s);shoe(f,s);ear(f,s);top(f,s)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if n in ('Gathered charcoal skirt','Neck and upper torso','Portrait') or n.endswith(('hand','leather clog','gathered upper sleeve','shoulder piece')):
   remove_small(o,.035 if d==120 else .009)
  elif d==120 and n.endswith(' ear'):components(o,largest_only=True)
  else:components(o,limit=.022 if d==120 else .005)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('leather clog'):
   inv=o.matrix_world.inverted()
   bottom=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=bottom;v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'531 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'531.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
