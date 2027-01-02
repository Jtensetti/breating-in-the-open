"""931 The Seed Bearer — layered skirt, striped apron, segregated open seed pockets and autumn antlers."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/931.glb';EXPECTED='778f6697dd94a66b1a82a5f778439dbee54d6a864d3a4c51135a3f1ecc7e6fe9'
U=2.075
def p(x,y,z):return Vector((x*U,y*U,(927-z)*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
from m931 import profile
SKIN='86482f';HAIR='211718';DARK='342a2b';GOLD='c17b2c';RUSSET='8b4321';CREAM='ffe2b7'
MID={'Amber seed pocket':0,'Amber seeds':0,'Brown eyes and markings':130,'Cross lacing':95,'Dark ringlets':75,'Dark seed pocket':0,'Dark seeds':0,'Dark underlayer':0,'Front saffron apron':0,'Laced bodice':150,'Middle tier':0,'Mycelium cheek marks':55,'Mycelium tier':0,'Pale seed pocket':0,'Pale seeds':0,'Portrait':300,'Rear saffron apron':0,'Short upper tier':0,'Shoulders and chest':170,'Smile':55,'Wound ochre sash':125,'Woven roots':90}
FAR={k:0 for k in MID};FAR.update({'Smile':10,'Mycelium cheek marks':10,'Woven roots':10})
for side in ('Left','Right'):
 for sec,mid,far in [('ankle boot',180,0),('antler',100,0),('arm',90,0),('autumn leaves',80,0),('ear',32,0),('embroidered sleeve',0,0),('falling hair',190,0),('hand',100,0),('leg',80,0),('shoulder piece',80,0),('temple curls',65,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
dims=profile([(329,60,54,0,1.88),(364,72,61,1,2.4),(407,92,76,3,3.66),(471,106,82,4,4.4),(536,113,89,6,5.63),(640,126,102,7,6.51),(710,134,115,8,6.63),(752,145,120,7,7.77),(800,155,126,5,8.52),(864,154,128,4,8.14)])
def fit(x,y,t,front=False):
 z=927-t;wide=ease((525-z)/154)
 return p(x*(1+.17*wide),y*(1+.16*wide)-(12*ease((548-z)/55) if front else 0),t)
def skirts(f,d):
 for k,(begin,end,reach,c,n) in enumerate([(506,836,-9,'261f24','Dark underlayer'),(467,802,3,DARK,'Mycelium tier'),(402,715,7,'41312b','Middle tier'),(337,632,12,DARK,'Short upper tier')]):
  N=20 if d==40 else 8
  def pt(a,v,h=0):
   hem=end+8*sin(5*a+.35*k)+10*cos(3*a+.76*k)+7*sin(9*a+.56*k)-(21*abs(sin(a))**4 if k==1 else 60*abs(sin(a))**3 if k==3 else 0)
   t=begin+v*(hem-begin);w,q,y,r,_=dims(t);off=reach+(r*(1+.29*max(0,(t-520)/290))*(cos(14*a+.003*t)+.56*sin(8*a+.006*t)+.31*cos(25*a-.005*t)) if d==40 else 2*cos(3*a))+h
   return fit((w+off)*sin(a),y-(q+off)*cos(a),t)
  vs=(0,.35,.68,.94,1) if d==40 else (0,.55,1) if k==1 else (0,1)
  f.grid(n,n,[[pt(tau*i/N,v)for i in range(N)]for v in vs],lambda i,j:rgb('665043' if d==40 and i==len(vs)-2 else c),True)
  if k==1:
   jn=10 if d==40 else 4
   for j in range(jn):
    a=tau*(j+.5)/jn
    if d==40:
     for sign in (-1,1):
      f.grid('Mycelium branch '+str(j)+str(sign),n,[[pt(a+sign*v*.19+g,.98-v*.24,3)for g in (-.009,.009)]for v in (0,.45,1)],rgb('e5bd92'))
    else:
     f.grid('Mycelium branch '+str(j),n,[[pt(a+v*.17+g,.99-v*.21,4)for g in (-.018,.018)]for v in (0,1)],rgb('e5bd92'))
def aprons(f,d):
 for back in (False,True):
  n=('Rear' if back else 'Front')+' saffron apron';N=16 if d==40 else 6
  def pt(u,v,h=0):
   a=(u-.5)*2*(.86+.024*cos(v*pi))+(pi if back else 0)
   t=342+v*((263 if back else 318)-48*abs(2*u-1)**2)
   w,q,y,r,_=dims(t);off=20+r+(3.26*cos(22*a+t*.005)+1.55*sin(31*a+t*.003) if d==40 else 1.5*cos(6*a))+h
   return fit((w+off)*sin(a),y-(q+off)*cos(a),t,not back)
  vs=(0,.22,.46,.72,.95,1) if d==40 else (0,.47,1)
  f.grid(n,n,[[pt(i/N,v)for i in range(N+1)]for v in vs],lambda i,j:rgb('de9134' if j%4 in (1,2) else RUSSET if j%4==0 else GOLD))
  if d==40:
   for j in range(3):
    u=.20+.30*j
    for sign in (-1,1):
     f.grid('Apron filament '+str(j)+str(sign),n,[[pt(u+sign*.10*v+g,.97-.20*v,3)for g in (-.006,.006)]for v in (0,.45,1)],rgb('ffddb0'))
def seeds(f,d):
 for j,(colour,seed) in enumerate([('Pale','f7cd8b'),('Dark','63301c'),('Amber','c57427')]):
  n=colour+' seed pocket';k=10 if d==40 else 5
  x=(j-1)*56;y=(-129 if j==1 else -117)-25;z=464 if j==1 else 443
  def pt(a,t,h=0):
   w=1+.036*sin(t*pi)-.28*max(0,t)**5
   return p(x+(24.2*w+h)*sin(a),y-(17.1*w+h)*cos(a)-3*t,z+64*t+cos(a)*(8*(1-t)+2))
  ts=(0,.09,.43,.83,1) if d==40 else (0,.52,1)
  rows=[[pt(tau*i/k,t)for i in range(k)]for t in ts]
  f.grid(n,n,rows,lambda i,j:rgb('9b6740' if i else 'a37442'),True,False)
  f.make(n+' bottom',n,rows[-1],[tuple(range(k))],rgb('4b3021'))
  if d==40:
   f.grid(n+' inside rim',n,[rows[0],[pt(tau*i/k,.07,-3)for i in range(k)]],rgb('4b3021'),True)
  n=colour+' seeds'
  # The three separate coloured visible seed surfaces each retain its own joint.
  pts=[p(x+18*sin(tau*i/k),y-13*cos(tau*i/k)-2,z+5+3*cos(tau*i/k))for i in range(k)]
  f.make(n,n,pts,[tuple(range(k))],rgb(seed))
  if d==40:
   for i in range(5):
    a=tau*i/5;xx=x+9*sin(a);yy=y-6*cos(a)
    f.make(n+str(i),n,[p(xx+3*sin(tau*g/5),yy+2*cos(tau*g/5),z+2)for g in range(5)],[tuple(range(5))],rgb(seed))
def mid_sleeves(f):
 for sign,side in ((1,'Left'),(-1,'Right')):
  n=side+' embroidered sleeve'
  rings=[(175,9,16,79,1),(188,21,29,87,1),(232,33,45,98,4),(276,30,39,103,4),(315,42,45,113,3),(340,25,30,118,-2),(367,26,30,126,-2)]
  N=10
  def pt(row,a,off=0):
   t,w,h,x,y=row;r=2.2*sin(7*a+.05*t)+off
   return p(sign*x+(w+r)*sin(a),y-(h+r)*cos(a),t-4*sin(a)*sign)
  rows=[[pt(row,tau*j/N)for j in range(N)]for row in rings]
  f.grid(n,n,rows,lambda i,j:rgb('dbb082' if i==5 else CREAM),True,True)
  for a in (-.72,.72):
   path=[pt(row,a,2.1)for row in rings[:-1]]
   ribbon(f,n+' russet embroidered vine '+str(a),n,path,1.3*U,rgb('954a28'))

def far_shells(f):
 def L(n,r,k,c):f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),t)for j in range(k)]for t,w,h,x,y in r],rgb(c),True,True)
 L('Portrait',[(39,16,22,0,2),(67,43,51,0,0),(95,41,50,0,-1),(122,36,46,0,-5),(142,5,9,0,-29)],5,SKIN)
 L('Shoulders and chest',[(112,25,26,0,0),(198,76,61,0,-7),(353,61,51,0,0)],5,SKIN)
 L('Laced bodice',[(232,83,84,0,-15),(270,78,78,0,-10),(310,65,56,0,0),(356,68,58,0,0)],6,'622a23')
 f.grid('Wound ochre sash','Wound ochre sash',[[p(w*sin(tau*j/6),-h*cos(tau*j/6),t)for j in range(6)]for t,w,h in [(326,69,62),(343,79,71),(362,80,73)]],rgb('c17b2c'),True)
 f.grid('Sash hanging tab','Wound ochre sash',[[p(x,y,t)for x in (47,65)]for y,t in [(-70,352),(-94,420)]],rgb('c17b2c'))
 for j in range(4):
  f.make('Cross lace '+str(j),'Cross lacing',[p(x,y,t)for x,y,t in [(-18,-92+j*7,248+j*20),(18,-92+j*7,266+j*20),(18,-92+j*7,270+j*20),(-18,-92+j*7,252+j*20)]],[(0,1,2,3)],rgb('dd8534'))
 for sign in (-1,1):
  f.make('Eyes '+str(sign),'Brown eyes and markings',[p(sign*x,y,t)for x,y,t in [(8,-51,88),(25,-47,86),(27,-47,92),(9,-52,94)]],[(0,1,2,3)],rgb('211718'))
 L('Dark ringlets',[(31,7,10,0,10),(58,48,53,0,10),(100,45,46,0,30),(137,44,44,0,45)],5,HAIR)
 for sign,side in ((1,'Left'),(-1,'Right')):
  L(side+' ankle boot',[(783,25,30,sign*69,1),(835,23,25,sign*69,1),(878,27,45,sign*69,-20),(926,27,60,sign*69,-22)],5,'67402c')
  L(side+' leg',[(742,23,25,sign*63,5),(817,23,25,sign*69,0)],4,SKIN)
  L(side+' arm',[(332,24,27,sign*118,3),(401,17,19,sign*143,-8),(467,12,15,sign*160,-21)],5,SKIN)
  L(side+' hand',[(451,13,12,sign*160,-20),(494,17,11,sign*161,-22),(534,7,6,sign*166,-26)],4,SKIN)
  L(side+' embroidered sleeve',[(175,15,19,sign*79,1),(232,33,45,sign*98,4),(315,42,45,sign*113,3),(367,26,30,sign*126,-2)],5,CREAM)
  L(side+' falling hair',[(75,31,24,sign*28,39),(145,32,33,sign*45,64),(235,25,32,sign*40,84),(309,3,5,sign*25,105)],4,HAIR)
  f.grid(side+' shoulder piece',side+' shoulder piece',[[p(sign*(x+u*12),y,t)for u in (-1,1)]for x,y,t in [(62,-75,243),(64,-34,172),(64,1,162),(66,48,244)]],rgb('622a23'))
  n=side+' antler'
  # Explicit connected woody forks preserve the antler silhouette.
  for i,path in enumerate([[(22,-42,62,5),(51,-35,39,4),(45,-23,18,3),(27,-14,10,.7)],[(49,-32,34,3),(59,-30,25,2),(57,-18,8,.6)],[(31,-44,56,4),(62,-36,53,3),(76,-28,28,.5)]]):
   f.grid(n+str(i),n,[[p(sign*(x+r*cos(tau*j/3)),y+r*sin(tau*j/3),t)for j in range(3)]for x,y,t,r in path],rgb('57301e'),True,True)
  n=side+' autumn leaves'
  for i,(x,y,t) in enumerate([(74,-30,31),(61,-21,16),(49,28,125),(57,78,131),(30,128,208)]):
   f.make(n+str(i),n,[p(sign*(x+dx),y,t+dt)for dx,dt in [(0,0),(16,7),(20,17),(7,12)]],[(0,1,2,3)],rgb('c64d15' if i%2 else 'de9134'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 skirts(f,d);aprons(f,d);seeds(f,d)
 if d==120:far_shells(f)
 else:mid_sleeves(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.0001 if any(x in n for x in ('eyes','antler','autumn','curls','marks','roots','hair','seed','Smile')) else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'931 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'931.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
