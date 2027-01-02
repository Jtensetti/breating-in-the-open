"""612 Shaft Guard: barred owl flight vanes, individual talons and working fleece edges."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp,copysign
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from bird_original_men import UNIT,taper,latch
from bird_women import TOES, STEP,spot
from bird_men import jacket
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/612.glb';EXPECTED='41af2df4016ccd96db6b01fb33a2ddaa80c11426a28231626799583c75132051';U=1000*UNIT[0]
def p(v):return Vector((v[0]*U,v[1]*U,v[2]*U-0.98))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
COL=[rgb(c) for c in ('ede4d9','caa48c','f6e8d4','8c7977','fff5e3','efd6ae')]
IVORY=COL[2];CREAM=COL[4];BROWN=COL[3];DARK=rgb('373446');OCHRE=rgb('b77424');GOLD=rgb('d99748');SCALE=rgb('8a705e');TALON=rgb('1f1923')
MID={'Bill':100,'Brow and gaze':215,'Front and rear harness':205,'Joined chest and wing roots':470,'Joined legs and scaled ankles':460,'Nape feathers':170,'Storm collar':115,'Swept crest':230,'Tail fan -1':0,'Tail fan 0':0,'Tail fan 1':0,'Throat and head':245,'Throat buckle':42}
FAR={'Bill':22,'Brow and gaze':0,'Front and rear harness':0,'Joined chest and wing roots':94,'Joined legs and scaled ankles':0,'Nape feathers':14,'Storm collar':28,'Swept crest':0,'Tail fan -1':0,'Tail fan 0':0,'Tail fan 1':0,'Throat and head':50,'Throat buckle':0}
for side in ('Left','Right'):
 for sec,k,l in [('ankle down',50,10),('coat hem',86,0),('coverts',160,0),('hinges',24,8),('inner fleece',0,0),('lower latch',40,0),('upper latch',40,0)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
 for j in range(5):MID[side+' fan '+str(j)]=FAR[side+' fan '+str(j)]=0
 for toe in TOES:MID[side+' '+toe]=70;FAR[side+' '+toe]=12

def vane(f,n,start,end,width,axis,bend,bands,offset=0,d=40,tail=False,short=False):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();normal=ac.cross(delta).normalized()
 ts=(0,.18,.42,.69,1) if d==40 else (0,.29,.57,.79,1)
 if short and d==120:ts=(0,.42,.76,1)
 rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  row=[]
  for side in (-1,0,1) if d==40 else (-1,1):
   q=v+side*r*ac+normal*(1-abs(side))*r*.35;q.z+=r*abs(side)*.46+offset*sin(pi*t)
   if tail:
    af=min(1,max(0,(543-q.z)/300));q.z+=94*af;q.y+=12+19*af;q.x*=.94
   row.append(p(q))
  rows.append(row)
 f.grid(n,n,rows,lambda i,j:bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands)))])
def fit_plumage(f,d):
 dark,base,vanes,tip,coat,warm=COL
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=175+41*a;y=-37+75*a
   for j in range(2):
    start=(s*(145+14*a+10*j),y*.56,548-6-j*12);end=(s*(x+5*j),y+9*j,548-210-67*a+10*j+7*sin(13*a))
    axis=(s*.86,1,0);bow=(s*(13+5*a),1,0)
    vane(f,n,start,end,22,axis,bow,[tip,base,vanes,dark,tip,base,dark],5*i,d,short=(d==120 and j==1))
    if d==40:
     vane(f,n,(s*(118+27*a+12*j),y*.65,548+73-j*31),(s*(x-3+9*j),y+5*j,548-64-46*a-j*17),19,axis,bow,[warm,base,tip,dark,vanes],3*i,d,short=True)
  n=side+' inner fleece'
  us=range(16 if d==40 else 8);N=len(us)
  def q(t,k):
   a=t*tau;return p((s*(78+k*8-5*cos(a)),42*sin(a),665+56*cos(a)))
  f.grid(n,n,[[q(j/N,k) for j in us] for k in (0,.48,1) if d==40] if d==40 else [[q(j/N,k) for j in us] for k in (0,1)],lambda i,j:CREAM if i==0 else IVORY,True)
  if d==120:
   for j,item in enumerate(('lower latch','upper latch')):
    n=side+' '+item;cx,cy,cz=latch(s,j)+Vector((4*s,12,0))
    f.grid(n,n,[[p((cx,cy+s*y,cz+z)) for y,z in ((-w,-h),(w,-h),(w,h),(-w,h))] for w,h in ((14,11),(9,6))],GOLD,True)
   n=side+' coat hem'
   f.grid(n,n,[[p(taper(0,s,t,u)) for u in (0,.12,.34,.64,.88,1)] for t in (0,.45,.87,1)],lambda i,j:GOLD if i==2 or j in (0,4) else OCHRE)
   n=side+' coverts'
   # Layered source-derived broad short feather vanes; never fuse the wing into the chest.
   for j in range(3):
    for i in ((1,4) if j==0 else (3,)):
     a=i/5;x=91+29*a+j*13;y=-23+a*47
     vane(f,n,(s*x,y*.74,548+142-j*30-7*a),(s*(x+35+12*a),y*1.56,548+54-j*33-19*a),16,(.7*s,1,0),(s*11,-6,7),[CREAM,IVORY,BROWN],d=d,short=True)
   n='Swept crest'
   for i in (3,11):
    q=i/14;start=(s*(6+31*q)*1.34,-34+34*q,828+25-31*q)
    end=(s*(9+82*q),78-81*q+7*sin(17*q),828+52-23*q+9*sin(31*q))
    vane(f,n,start,end,10,(s*(1-q),-.4*q,q),(s*11,8,12),[IVORY,CREAM,BROWN],d=d,short=True)
 if d==120:
  n='Front and rear harness';rows=jacket(0)
  for back in (False,True):
   for s in (-1,1):
    def strap(t,q):
     a=s*((pi if back else 0)+(-1 if back else 1)*(.034+(.78-.04*back)*t+.256*q))
     return p(spot(rows,a,601+(39 if back else 0)+t*(111-39*back),12))
    f.grid(n,n,[[strap(t,q) for q in (0,1)] for t in (0,.4,.7,1)],DARK)
   f.grid(n,n,[[p(spot(rows, (pi if back else 0)+q*.16,z,12)) for q in (-1,1)] for z in (520,565,645 if back else 602)],DARK)
  n='Joined legs and scaled ankles'
  def leg(z,w,d,side,bag,a):
   x=59+(40-59)*min(1,max(0,(z-258)/(472-258)));y=4+9*exp(-((z-115)/32)**2)-11*exp(-((z-258)/58)**2)
   r=1+(.091 if bag else .015)*sin(6*a+z*.059)
   x=side*max(1.5,x+w*r*sin(a));y-=d*r*cos(a)
   if 197<=z<=407:
    aa=min(1.,max(0.,(404-z)/99));x=copysign(max(1.5,59+(abs(x)-59)*(1+.25*aa)),x);y*=1+.14*aa;z-=max(0,(246-z)/49)*38
   return p((x,y,z))
  for side in (-1,1):
   f.grid(n,n,[[leg(z,w,d,side,True,j*tau/6) for j in range(6)] for z,w,d in ((430,45,54),(371,55,61),(258,62,67),(197,27,26))],rgb('30304e'),True)
   f.grid(n,n,[[leg(z,w,d,side,False,j*tau/4) for j in range(4)] for z,w,d in ((10,11,14),(40,11,13),(115,16,18),(157,25,26))],lambda i,j:SCALE if i%2 else rgb('ddc0a3'),True)
  # Concealed continuous seat beneath the split vest and between the thigh rings.
  # Preserve cloth dye rather than exposing the background at the crotch.
  for back in (-1,1):
   f.grid(n,n,[[p((x,back*y,z)) for x in (-w,w)] for z,w,y in ((394,23,44),(448,44,55),(520,47,45))],rgb('30304e'))
  n='Brow and gaze'
  for side in (-1,1):
   for dep,rad,color in ((-53,12,DARK),(-58.5,8,rgb('ffae27')),(-61,4,TALON)):
    f.make(n,n,[p((side*(32+rad*cos(j*tau/5)),dep+side*rad*cos(j*tau/5)*.45,828+rad*sin(j*tau/5))) for j in range(5)],[tuple(range(5))],color)
  n='Throat buckle'
  f.grid(n,n,[[p((43+x,-68+.5*x,688+z)) for x,z in ((-w,-h),(w,-h),(w,h),(-w,h))] for w,h in ((11,9),(7,5))],GOLD,True)
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (range(4) if d==40 else (0,3)):
   a=j+(i-1.5)*.24
   for layer in (range(3) if d==40 else (0,)):
    y=145+layer*7;start=(a*20,66+layer,548-6);end=(a*59,y,548-360+layer*73+48*abs(a))
    vane(f,n,start,end,20,(1,0,0),(a*4,12,7),[warm,dark,tip,dark,vanes,base,tip,dark,vanes,base][:10-layer*2],0,d,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 fit_plumage(f,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n in ('Left ankle down','Right ankle down'):hull(o,rig)
  elif n in ('Joined chest and wing roots','Joined legs and scaled ankles','Throat and head','Bill'):components(o,largest_only=True)
  else:components(o,limit=.004 if d==40 else .009)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.split()[-1] in TOES:
   inv=o.matrix_world.inverted()
   # Maintain source toe-tip ground while leaving the scales and toe pivot unchanged.
   floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor*ease((.04-q.z)/.04);v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'612 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'612.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
