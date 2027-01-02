"""821 The Well Keeper of Oruun: fitted open ear crown, blue bound split skirt and alternating armhole gussets."""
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
NEAR=ROOT/'rigged/821.glb';EXPECTED='f70f2488b7323f4542d1169ccd0cbad4f271402a219b6919580a96d90e7268ac'
U=2028/906
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Breeches and saddle seat':54,'Broad head and brown ruff':360,'Eyes and brows':190,'Fitted curved coat':350,'Four curved brass clasps':100,'Indigo hatband with gilt sprigs':0,'Muzzle and nose':220,'Perforated straw crown':0,'Short front lining':80,'Short tail':100,'Turned collar and blue vines':210,'Two skirt clasps':60,'Wide belt and sun buckle':150,'Wide woven brim':0}
FAR={'Breeches and saddle seat':12,'Broad head and brown ruff':0,'Eyes and brows':0,'Fitted curved coat':74,'Four curved brass clasps':0,'Indigo hatband with gilt sprigs':0,'Muzzle and nose':0,'Perforated straw crown':0,'Short front lining':14,'Short tail':22,'Turned collar and blue vines':0,'Two skirt clasps':0,'Wide belt and sun buckle':0,'Wide woven brim':0}
for side in ('Left','Right'):
 for n,m,fa in [('embroidered cuff',82,0),('flaring coat skirt',360,0),('gusset stud',0,0),('paw',180,32),('pleated ventilation gusset',0,0),('raised cornflowers',125,0),('red leather boot',0,0),('riding breeches',170,38),('round ear',94,0),('work sleeve',170,40)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa

def hat(f,d):
 n='Perforated straw crown';radius=91;k=24 if d==40 else 10
 def crown(u,t,s):
  # The angular inner opening grows slightly to compensate for chord truncation.
  dx=cos(t)*(24.6 if d==40 else 27);dy=sin(t)*(23.6 if d==40 else 25.8)-1;a=dx*dx+dy*dy;b=60*dx
  lim=(-b+math.sqrt(b*b+a*(radius**2-60**2)))/a
  if dx<0:lim=min(lim,-60/dx)
  q=1+u*(lim-1);x=60+q*dx;y=q*dy;slope=max(0,1-(x*x+y*y)/(radius*radius));z=840+61*slope**.64-.318*y
  return p(s*x,y+3,z)
 for s in (-1,1):
  rows=[[crown(u,j*tau/k,s)for j in range(k)]for u in ((0,.22,.52,.78,1) if d==40 else (0,.55,1))]
  f.grid(n+str(s),n,rows,lambda i,j:rgb(('eaae65','d9944d','ffd78a','d9944d')[i%4]),True,False,explicit=[{'head':1} for row in rows for _ in row])
 n='Wide woven brim';k=36 if d==40 else 14
 def brim(t,a):
  q=91+59*t;z=840-.318*q*cos(a)-14*t**1.6+17*t*t*max(0,-cos(a))+t*(1.1*cos(7*a)+1.4*cos(4*a));return p(q*sin(a),3+q*cos(a),z)
 rows=[[brim(t,j*tau/k)for j in range(k)]for t in ((0,.3,.62,.91,1) if d==40 else (0,1))]
 f.grid(n,n,rows,lambda i,j:rgb('d9944d' if i%2==0 else 'eaae65'),True,False,explicit=[{'head':1} for row in rows for _ in row])
 n='Indigo hatband with gilt sprigs';k=24 if d==40 else 12
 def sash(a,k):
  z=843-.318*91*cos(a)+k*23+1.2*sin(a*3+4*k);rr=92-4.1*k+2.42*sin(k*pi);return p(rr*sin(a),3+rr*cos(a),z)
 rows=[[sash(j*tau/k,t)for j in range(k)]for t in ((0,.1,.48,.9,1) if d==40 else (0,1))]
 f.grid(n,n,rows,lambda i,j:rgb('d5ab61' if d==40 and i in (0,3) else '273057'),True,False,explicit=[{'head':1} for row in rows for _ in row])

def face(f):
 n='Broad head and brown ruff';rows=[(707,50,53,1),(754,63,61,0),(792,78,78,-2),(837,67,69,-8),(875,44,45,0),(886,8,11,0)]
 f.grid(n,n,[[p(w*sin(j*tau/6),y-d*cos(j*tau/6),z)for j in range(6)]for z,w,d,y in rows],lambda i,j:rgb('3e221e' if j in (1,2,3,4) else '4d2b24'),True,True,explicit=[chain(['chest','neck','head'],(z-702)/36) for z,*_ in rows for _ in range(6)])
 n='Muzzle and nose';rows=[(-50,829,35,34),(-90,823,30,26),(-120,826,16,15),(-134,832,9,7)]
 f.grid(n,n,[[p(w*sin(j*tau/5),y,z+h*cos(j*tau/5)) for j in range(5)]for y,z,w,h in rows],lambda i,j:rgb('392929' if i==2 else 'b87743'),True,True,explicit=[{'head':1} for _ in range(20)])
 for sign,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' round ear';rows=[(849,13,11,49,2),(888,18,12,60,2),(906,5,6,62,2)]
  f.grid(n,n,[[p(sign*(x+w*sin(j*tau/4)),y-d*cos(j*tau/4),z) for j in range(4)]for z,w,d,x,y in rows],lambda i,j:rgb('7d4934' if i==1 and j in (0,3) else '4d2b24'),True,True,explicit=[{'ear'+suf:1} for _ in range(12)])
  n='Eyes and brows';f.make(n+suf,n,[p(sign*x,y,z) for x,y,z in [(17,-81,842),(34,-77,848),(34,-81,835)]],[(0,1,2)],rgb('b87743'),explicit=[{'head':1}]*3)

def boots(f,d):
 for sign,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' red leather boot';k=10 if d==40 else 5
  rows=[(0,37,85,92,-42),(16,39,85,92,-42),(52,33,66,92,-24),(111,37,40,90,4),(191,51,52,88,4)]
  if d==120:rows=[rows[j]for j in (0,1,2,4)]
  pts=[[(sign*(x+w*sin(j*tau/k)+9*max(0,cos(j*tau/k))),y-h*cos(j*tau/k),z) for j in range(k)]for z,w,h,x,y in rows]
  def w(pt):
   x,y,z=pt;return mix('foot'+suf,'toe'+suf,ease((-y-52)/30)) if z<39 else mix('foot'+suf,'shin'+suf,ease((z-44)/50))
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb('362019' if i==0 else '8e482f' if i==1 else 'a45a39'),True,True,explicit=[w(pt)for row in pts for pt in row])

def panels(f):
 from v207 import surface
 cut=[(164,179,146,0,13),(218,175,144,0,12),(306,167,136,0,10),(361,157,129,0,8),(425,151,121,0,5),(471,142,113,0,3),(495,129,107,0,0),(528,108,97,0,-1),(548,94,83,0,-2)]
 def panel(a,z,d=0):
  x,y,z=surface(cut,a,z,d);h=ease((540-z)/102);return (x*(1+.105*h),y*(1+.12*h),z)
 def delta(z):return 18*sin(min(1,max(0,(540-z)/91))*pi/2)-5-8*max(0,(440-z)/217)
 def edge(z,back,s):
  w=next((a[1] for a in cut if a[0]>=z),94)
  if back:g=max(4.29,min(44,.205*(488-z)+9.1*math.exp(-((z-422)/42)**2)))
  else:g=max(4.66,max(0,445-z)*(.451 if s<0 else .312))+s*delta(z)
  return math.asin(min(.91,g/w))
 def weight(pt):
  x,y,z=pt;h=ease((546-z)/110);fr=ease((74-y)/148);hem=ease((348-z)/158);return {'hips':1-h,'front':h*fr,'rear':h*(1-fr)*(1-hem),'train':h*(1-fr)*hem}
 for sign,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' flaring coat skirt'
  def point(u,v,d=0):
   hem=(191+82*(1-u)**5 if sign<0 else 190+13*(1-u)**3)+15*sin(pi*u)+4*sin(4*pi*u);z=547-v*(547-hem);a=(1-u)*edge(z,False,sign)+u*(pi-edge(z,True,sign));return panel(sign*a,z,d)
  pts=[[point(u,v)for u in (0,.04,.32,.67,.96,1)]for v in (0,.58,.96,1)]
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb('273057' if i==2 or j in (0,4) else 'dfc19e'),explicit=[weight(pt)for row in pts for pt in row])
  # Blue floral line: broad diagonal strokes replace many raised individual leaves.
  n=Side+' raised cornflowers';rows=[[point(u,v,3)for u in (.84,.90)]for v in (.48,.69,.88)]
  f.grid(n,n,[[p(*pt)for pt in row]for row in rows],rgb('384778'),explicit=[weight(pt)for row in rows for pt in row])

def vents(f,d):
 opening=[(577,5,127,-24),(582,11,124,-28),(596,17,121,-32),(613,19,119,-38),(633,17,117,-43),(660,11,114,-48),(677,6,111,-50),(690,1.3,109,-50)]
 for sign,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  def fold(u,row,back=False):
   z,w,x,y=row;k=max(0,sin(pi*(z-577)/113))**.65;a=k*(1-u*u);xx=sign*(x+u*w);yy=y+a*(12+6.6*cos(u*3*pi+.021*z));return (xx,-yy+11 if back else yy,z+a*4.77*cos(u*pi))
  def wt(pt):
   x,y,z=pt;v=ease((z-593)/31)*ease((691-z)/36)*ease((138-abs(x))/32);return mix('upper_arm'+suf,'vent'+suf,v)
  n=Side+' pleated ventilation gusset'
  for back in (False,True):
   rows=[[fold(u,row,back)for u in ((-1,-.72,-.36,0,.36,.72,1) if d==40 else (-1,0,1))]for row in (opening if d==40 else [opening[i]for i in (0,1,3,5,7)])]
   f.grid(n+str(back),n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb('384778' if j in (0,len(rows[0])-2) else 'e9d4b8'),explicit=[wt(pt)for row in rows for pt in row])
   n2=Side+' gusset stud';xx,yy,z=fold(0,opening[1],back);yy+=6 if back else -7
   k=8 if d==40 else 4;pts=[p(xx+12.54*sin(j*tau/k),yy+dy,z+12.54*cos(j*tau/k))for dy in ((-6,6) if back else (-6,6))for j in range(k)]
   faces=[tuple(range(k)),tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k)for j in range(k)]
   f.make(n2+str(back),n2,pts,faces,rgb('b58b3d'),explicit=[{'upper_arm'+suf:1} for _ in pts])
   if d==120:
    # the original sleeve return supports the brass stud. Retain a
    # widened fitted backing patch when the coarse sleeve tessellation misses it.
    layer=Side+' work sleeve';f.grid(layer+' stud backing',layer,[[p(xx+dx,yy+(-2 if back else 2),z+dz)for dx in (-15,15)]for dz in (-15,15)],rgb('dfc19e'),explicit=[{'upper_arm'+suf:1}]*4)

def trim(f):
 n='Wide belt and sun buckle';f.grid(n,n,[[p((105+.19*(550-z))*1.05*sin(j*tau/8),(-2-(100+.19*(550-z))*cos(j*tau/8))*1.055,z-6*cos(j*tau/8))for j in range(8)]for z in (537,564)],rgb('6a3a29'),True,False,explicit=[{'hips':1}]*16)
 f.make(n+' brass',n,[p(24*sin(j*tau/6),-119,544+17*cos(j*tau/6))for j in range(6)],[tuple(range(6))],rgb('b58b3d'),explicit=[{'hips':1}]*6)
 n='Turned collar and blue vines';f.grid(n,n,[[p(w*sin(j*tau/8),-h*cos(j*tau/8),z)for j in range(8)]for z,w,h in ((720,71,68),(766,62,56))],rgb('dfc19e'),True,False)
 n='Four curved brass clasps'
 from v207 import surface
 body=[(533,93,80,0,-1),(552,90,78,0,-3),(570,93,82,0,-5),(596,98,88,0,-8),(615,106,103,0,-11),(638,110,113,0,-14),(662,112,106,0,-13),(681,114,97,0,-9),(700,121,89,0,-5),(716,131,82,0,-2),(727,122,76,0,1),(738,96,70,0,3),(749,72,65,0,3)]
 f.grid(n+' curved blue binding',n,[[p(*surface(body,a+x,z,7))for x in (-.06,.06)]for z,a in ((550,-.16),(590,-.37),(640,-.51),(680,-.29),(724,.34))],rgb('273057'))
 for x,y,z in ((-25,-91,573),(-35,-109,611),(-40,-117,661),(20,-78,710)):
  f.grid(n+str(z),n,[[p(x+w,y,z+q)for w in (-11,11)]for q in (-4,4)],rgb('b58b3d'))
 for sign,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' embroidered cuff';f.grid(n,n,[[p(sign*(196+31*sin(j*tau/5)),-24-34*cos(j*tau/5),z)for j in range(5)]for z in (458,489)],rgb('384778'),True,False,explicit=[{'forearm'+suf:1}]*10)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 hat(f,d);boots(f,d);vents(f,d)
 if d==120:face(f);panels(f);trim(f)
 for o in old:
    n=o.name;cap=(int(MID[n]*.84) if n!='Waxed cape and rain points' else MID[n]) if d==40 else int(FAR[n]*.89)
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    components(o,largest_only=True) if (d==40 and n=='Broad head and brown ruff') or d==120 and n in ('Fitted curved coat','Left riding breeches','Right riding breeches','Left work sleeve','Right work sleeve','Left paw','Right paw','Short tail') else components(o,limit=.0015)
    reduce(o,cap);normalize(o)
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'821 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'821.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
