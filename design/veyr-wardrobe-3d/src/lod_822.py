"""822 Night Watch over the Herd — split skirts, wind collar, tasselled cap and plum sash."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
from finish_fox import chain,ease,mix
NEAR=ROOT/'rigged/822.glb';EXPECTED='155dd28929477c4fdf963f151eb423964ea0153a969bf222ea674185a40f3a6e'
U=2139/913
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Belt knot':120,'Cap cord and tassel':110,'Eyes and brows':150,'Long sash fall':145,'Muzzle and lips':200,'Nape and cheek ruff':320,'Night cap':260,'Nose':84,'Quilted shoulders and body':350,'Red loop closures':250,'Rolled fleece collar':470,'Round saddle tail':90,'Seat':68,'Short sash fall':145,'Split undercoat':60,'Wound belt':230}
FAR={'Belt knot':10,'Cap cord and tassel':20,'Eyes and brows':12,'Long sash fall':0,'Muzzle and lips':30,'Nape and cheek ruff':64,'Night cap':0,'Nose':10,'Quilted shoulders and body':52,'Red loop closures':24,'Rolled fleece collar':70,'Round saddle tail':12,'Seat':12,'Short sash fall':0,'Split undercoat':0,'Wound belt':0}
for side in ('Left','Right'):
 for n,m,fa in [('boot fastenings',38,0),('cuff straps',60,8),('paw',155,0),('quilted saddle skirt',520,0),('round ear',64,10),('stitched moons',110,0),('trousers',122,30),('watch sleeve',230,34),('welted boot',170,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
def weight(x,y,z):
 if z>=482:return chain(['hips','spine','chest'],(z-487)/71)
 f=ease((482-z)/121);fr=ease((30-y)/60);s='.L' if x>=0 else '.R'
 return {k:v for k,v in {'hips':1-f,'panel'+s:f*fr,'vent'+s:f*(1-fr)}.items() if v>0}
def flare(x,y,z):
 q=ease((300-z)/144)
 return x*(1+.09*q),y*(1+.19*q),z
def point(s,i,u):
 w=188-5.7*i-max(0,i-9)*4;d=157-4.1*i-max(0,i-9)*2
 a=.15*(1-i/12)+.01;b=.16*(1-i/12)+.01
 a+=u*(pi-b-a)
 return flare(s*w*sin(a),-d*cos(a),134+27*i+22*abs(sin(a)))
def skirts(f):
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' quilted saddle skirt'
  # Narrow red facing at the open edges and hem; the coat stays open in
  # front and behind with explicit panel-to-vent skin gradation.
  rows=[[point(s,i,u) for u in (0,.014,.19,.34,.5,.66,.81,.986,1)] for i in (0,.23,4,8,12)]
  f.grid(n,n,[[p(*pt) for pt in row] for row in rows],lambda i,j:rgb('ac3927' if i==0 or j in (0,7) else '30334a'),explicit=[weight(*pt) for row in rows for pt in row])
def undercoat(f):
 n='Split undercoat'
 for sg in (-1,1):
  rows=[[flare(x,sg*y,z) for x in (-34,34)] for y,z in ((137,150),(125,236),(102,397),(91,458))]
  f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('222130'),explicit=[weight(*pt) for row in rows for pt in row])
def boot_paws(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' welted boot';rings=[(0,45,91,-35),(20,46,92,-35),(58,44,85,-30),(91,41,48,1),(137,50,56,1)]
  pts=[[(s*(99+w*sin(j*tau/5)+17*max(0,cos(j*tau/5))),yc-h*cos(j*tau/5),z) for j in range(5)] for z,w,h,yc in rings]
  def fw(x,y,z):return mix('foot'+suf,'toe'+suf,ease((-y-64)/34)) if z<54 else mix('foot'+suf,'shin'+suf,ease((z-54)/49))
  f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb('30221a' if i==0 else '52352b' if i<2 else '50352b'),True,True,explicit=[fw(*pt) for row in pts for pt in row])
  n=Side+' boot fastenings'
  rows=[[(s*x,-54,z) for x in (94,112)] for z in (104,119)]
  f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('a67138'),explicit=[fw(*pt) for row in rows for pt in row])
  n=Side+' paw';rings=[(313,19,17,-23),(345,32,28,-28),(381,34,32,-26),(420,33,32,-23)]
  pts=[[(s*(200+w*sin(j*tau/5)),y-h*cos(j*tau/5),z) for j in range(5)] for z,w,h,y in rings]
  f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb('412a20' if i==0 else '75432c'),True,True,explicit=[mix('forearm'+suf,'hand'+suf,ease((421-pt[2])/31)) for row in pts for pt in row])
def belt(f):
 n='Wound belt';rows=[[(w*sin(j*tau/8),-d*cos(j*tau/8),z+sin(j*tau/8)*(-1)**i*5) for j in range(8)] for i,(z,w,d) in enumerate(((447,129,119),(482,132,122),(518,129,119)))]
 f.grid(n,n,[[p(*pt) for pt in row] for row in rows],lambda i,j:rgb('80364b' if i%2 else '702f40'),True,False,explicit=[{'hips':1} for row in rows for pt in row])
def collar(f):
 n='Rolled fleece collar'
 # Continuous raised collar replaces fragmented decimated fleece tufts.
 # Low throat, broad raised nape, rounded shoulder roll and explicit inner rim.
 rings=((707,111,113),(720,138,128),(752,116,104),(758,79,73))
 rows=[]
 for z,w,d in rings:
  rows.append([(w*sin(j*tau/8),-d*cos(j*tau/8),z-72*max(0,cos(j*tau/8))**4) for j in range(8)])
 def wt(pt):
  x,y,z=pt;s='.L' if x>=0 else '.R'
  return mix('chest','fleece'+s,ease((-y+30)/110)*ease(abs(x)/40))
 f.grid(n,n,[[p(*pt) for pt in row] for row in rows],lambda i,j:rgb('f1c89b' if i!=0 else 'dfb68a'),True,False,explicit=[wt(pt) for row in rows for pt in row])
def sleeves(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' watch sleeve'
  rings=((408,39,42,186,-23),(424,43,47,187,-20),(542,49,55,183,0),(696,33,38,116,0))
  rows=[]
  for z,w,d,x,y in rings:
   pts=[]
   for j in range(5):
    a=j*tau/5;xx=s*(x+max(0,(575-z)*.08))+w*sin(a);yy=y-d*cos(a);zz=z+8*s*sin(a)
    cuff=ease((zz-420)/20)*ease((500-zz)/18);xx+=(s*198-xx)*.15*cuff;yy+=(-12-yy)*.15*cuff
    pts.append((xx,yy,zz))
   rows.append(pts)
  def wt(pt):
   z=pt[2]
   if z>=641:return mix('chest','upper_arm'+suf,ease((711-z)/53))
   if z<428:return mix('hand'+suf,'forearm'+suf,ease((z-393)/35))
   if z<523:return chain(['forearm'+suf,'forearm_twist1'+suf,'forearm_twist2'+suf,'forearm'+suf],3*(544-z)/134)
   if z<568:return mix('forearm'+suf,'upper_arm'+suf,ease((z-523)/45))
   return chain(['upper_arm'+suf,'upper_arm_twist1'+suf,'upper_arm_twist2'+suf,'upper_arm'+suf],3*(666-z)/122)
  f.grid(n,n,[[p(*pt) for pt in row] for row in rows],lambda i,j:rgb('f1c89b' if i==0 else '30334a' if j!=2 else '702f40'),True,True,explicit=[wt(pt) for row in rows for pt in row])
def mid_boot_straps(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' boot fastenings'
  def fw(pt):return mix('foot'+suf,'shin'+suf,ease((pt[2]-54)/49))
  for z,w,d in ((114,48,56),(82,43,49)):
   rows=[[(s*99+(w+4)*sin(j*tau/8),1-(d+6)*cos(j*tau/8),z+dz) for j in range(8)] for dz in (-8,8)]
   f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('774732'),True,False,explicit=[fw(pt) for row in rows for pt in row])
   x=s*(99+w*.83+4)
   rows=[[(x+dx*cos(.94),-d*.72+dx*sin(.94)*s,z+dz) for dx in (-9,9)] for dz in (-7,7)]
   f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('b17b42'),explicit=[fw(pt) for row in rows for pt in row])
def capfit(f,d):
 n='Night cap'
 rings=((839,53,64,0),(844,56,66,0),(850,54,65,0),(856,51,61,0),(872,48,57,4),(878,47,56,8),(889,42,49,13),(903,30,38,21),(913,7,12,36)) if d==40 else ((839,53,64,0),(852,54,65,0),(866,51,61,2),(889,42,49,13),(913,7,12,36))
 ns=10 if d==40 else 6
 rows=[[(w*sin(j*tau/ns),y-h*cos(j*tau/ns),z) for j in range(ns)] for z,w,h,y in rings]
 f.grid(n,n,[[p(*pt) for pt in row] for row in rows],lambda i,j:rgb(('d7833b' if j%3==0 else 'ac3927') if d==40 and i in (2,4) else 'ac3927' if d==120 and i==1 else '30334a'),True,True,explicit=[{'head':1} for row in rows for pt in row])
def falls(f):
 for i,(n,length,delta) in enumerate((('Short sash fall',125,-24),('Long sash fall',194,23))):
  def pt(u,t):
   x=62+t*delta+u*(11+12*t)
   return x,-116-13-16*sin(t*pi/1.5)-i*6+x*x/245-9,482-t*length-6*u
  # Entirely continuous ribbon, dark woven finish plus contrast fringe.
  rows=[[pt(u,t) for u in (-1,0,1)] for t in (0,.45,.82,1,1+39/length)]
  def wt(v):return chain(['hips','sash','fringe'],(482-v[2])/90)
  f.grid(n,n,[[p(*v) for v in row] for row in rows],lambda i,j:rgb('632536' if i==3 else '80364b' if i==2 else '702f40'),explicit=[wt(v) for row in rows for v in row])
def moons(f):
 # The recognizable gold crescents are broad, lightweight ribbons that
 # remain individually registered to front and back skirt panels.
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' stitched moons'
  for sg in (-1,1):
   rows=[]
   for a in (1.01,1.87,2.73,3.59,4.45,5.31):
    width=1.5+5.0*sin((a-1.01)*pi/4.3)
    row=[]
    for r in (26-width,26+width):
     x=61+r*cos(a);z=254+r*sin(a)
     w=188-5.7*(z-134)/27;d=157-4.1*(z-134)/27
     row.append(flare(s*x,sg*(d*sqrt(1-(x/w)**2)+9),z))
    rows.append(row)
   f.grid(n,n,[[p(*pt) for pt in row] for row in rows],rgb('d7833b'),explicit=[weight(*pt) for row in rows for pt in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:skirts(f);undercoat(f);boot_paws(f);belt(f);capfit(f,d);falls(f);moons(f);collar(f);sleeves(f)
 if d==40:capfit(f,d);mid_boot_straps(f)
 for o in old:
    n=o.name;cap=(int(MID[n]*.83)) if d==40 else FAR[n]
    if d==40 and (n=='Night cap' or n.endswith('boot fastenings')):cap=0
    if d==120 and (n=='Rolled fleece collar' or n.endswith('watch sleeve') or n.endswith('cuff straps')):cap=0
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    components(o,largest_only=True) if d==120 and n in ('Left trousers','Right trousers','Left watch sleeve','Right watch sleeve','Nape and cheek ruff','Quilted shoulders and body') else components(o,limit=.0001 if any(x in n for x in ('ear','Eye','tail','Nose','Muzzle','tassel','moon')) else .002)
    reduce(o,cap);normalize(o)
    if d==40 and n.endswith('welted boot'):
     # Correct a 1.04 mm sampled planted-sole undershoot.
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=.00104*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'822 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'822.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
