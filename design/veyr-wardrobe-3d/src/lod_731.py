"""731 Cherry Picker; fitted open weighted apron fold and long brush; original animation retained."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from m731 import profile
from math import sin,cos,tau,pi,exp
U=1.905
NEAR=ROOT/'rigged/731.glb';EXPECTED='9c3db448694ba5595d598d9bdd468c4821a70669c2a7ce3416ad02429ec09970'
def p(v):return Vector((v[0]*U,v[1]*U,(923-v[2])*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Almond eyes':85,'Cheek ruff':74,'Cherry pocket gussets':90,'Clove skirt':360,'Crown and nape':130,'Fitted rust bodice':250,'Four button placket':100,'Fox head':360,'Fringed sash knot':150,'Gathered chemise':180,'Marigold hem':150,'Ochre sash':180,'Open cherry fold':320,'Striped apron and tail opening':590,'White throat':74,'White-tipped tail':0}
FAR={'Almond eyes':10,'Cheek ruff':12,'Cherry pocket gussets':0,'Clove skirt':0,'Crown and nape':24,'Fitted rust bodice':62,'Four button placket':12,'Fox head':72,'Fringed sash knot':20,'Gathered chemise':26,'Marigold hem':0,'Ochre sash':24,'Open cherry fold':0,'Striped apron and tail opening':0,'White throat':12,'White-tipped tail':0}
for side in ('Left','Right'):
 for n,m,fa in [('apron tie',44,8),('dark forearm and paw',180,32),('leg',100,26),('puffed sleeve',240,38),('shoe and sole',120,0),('side lacing',60,4),('tufted ear',110,24)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
TAIL=[(391,8,7,0,48),(414,12,13,0,74),(449,20,25,0,97),(483,25,31,0,124),(535,33,39,0,149),(612,39,45,0,167),(675,42,43,0,175),(715,38,38,0,178),(749,31,32,0,177),(790,19,19,0,167),(817,6,6,0,156),(829,1,1,0,151)]
TRACK=[(48,532),(84,494),(125,441),(150,388),(167,312),(177,245),(171,161),(151,94)]
skirt=profile([(354,56,48,0,0,1.2),(391,67,61,0,2,2),(442,82,73,0,4,2.4),(499,88,78,0,4,2.5),(565,100,88,0,1,3.8),(641,112,101,0,0,5.4),(709,127,111,0,-1,7.3),(779,139,117,0,-3,10)])
class PickerFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
  if source in ('White-tipped tail','Clove skirt','Striped apron and tail opening','Marigold hem','Open cherry fold','Cherry pocket gussets'):
   explicit=[]
   for v in coords:
    x,y,z=Vector(v)/U;d='.L' if x>=0 else '.R'
    if source=='White-tipped tail':
     i=next((i for i in range(6) if z>=TRACK[i+1][1]),5);w=chain(['brush_%02d'%j for j in range(7)],i+(TRACK[i][1]-z)/(TRACK[i][1]-TRACK[i+1][1]))
    elif source in ('Open cherry fold','Cherry pocket gussets'):
     a=ease((105-abs(x))/81);w={'panel'+d:1-a,'load':a}
    elif z<548:
     follow=ease((526-z)/112);rear=ease((y+32)/90);hem=ease((401-z)/112)
     w={k:v for k,v in (('hips',1-follow),('vent'+d,follow*rear),('panel'+d,follow*(1-rear)*(1-hem)),('hem'+d,follow*(1-rear)*hem)) if v>0}
    else:w=chain(['hips','spine','chest'],(z-548)/69)
    explicit.append(w)
  return super().make(name,source,coords,faces,col,closed,explicit)
def tail(f,d):
 n='White-tipped tail';rr=TAIL if d==40 else [TAIL[i] for i in (0,2,4,6,8,10,11)];N=12 if d==40 else 5
 f.grid(n,n,[[p((x+w*sin(a),y-h*cos(a)+13*ease((468-(923-t))/165),t))for a in [tau*j/N for j in range(N)]] for t,w,h,x,y in rr],lambda i,j:rgb('f0d7b4' if rr[i][0]>651 else 'b95725' if j%2 else 'b06a39'),True,True)
def fitpt(q,fold=False):
 q=Vector(q);z=923-q.z;dr=ease((522-z)/138);q.y*=1+(.16 if q.y<0 else 0)*dr
 if fold:q.y-=9+6*ease((90-abs(q.x))/35)
 return p(q)
def folds(a,t,h=0):
 w,d,x,y,q=skirt(t);ff=h+q*(sin(13*a+.003*t)+.49*cos(9*a-.006*t)+.25*sin(23*a+.008*t))
 return x+(w+ff)*sin(a),y-(d+ff)*cos(a),t+max(0,(t-598)/181)*(3*cos(5*a)+2.4*sin(12*a)+3*cos(a))
def apron(a,v,h=0):
 side=exp(-abs((abs(a)-1)/.32)**1.38);t=371+v*(271-109*side+5*cos(3*a));w,d,x,y,q=skirt(t)
 r=h+8.3+q+3.46*sin(31*a+.008*t)+2*cos(16*a-.018*t)+v*side*(5.32*sin(v*7*pi-abs(a))+3*cos(15*pi*v))+sin(pi*v)*5
 a1=a*(1-(.298*v+.085*sin(pi*v))*max(0,abs(a)-1.37)**1.48/2.5)
 return Vector(((w+r)*sin(a1),y-(d+r+4*max(0,cos(a1)))*cos(a1),t))
def fold(u,v,h=0):
 x=2*u-1;a=1.014*x;ff=1-x*x;pt=apron(a,.457+.543*v,8.22+h);pt.y-=ff**.8*(23*(1-v)+12*sin(pi*v)+7.1*sin(3*pi*v));pt.z+=ff*(19*sin(v*2*pi)+3*cos(3*x))
 return pt
def cloth(f):
 n='Clove skirt'
 f.grid(n,n,[[fitpt(folds((2*u-1)*(pi-.52*max(0,1-abs((t-466)/106)**1.43)),t))for u in [j/10 for j in range(11)]]for t in (355,440,530,650,775)],rgb('795133'))
 n='Marigold hem';f.grid(n,n,[[fitpt(folds(tau*j/12,t,1.1)) for j in range(12)]for t in (716,768)],lambda i,j:rgb('a56d38' if j%2 else '65462d'),True,False)
 n='Striped apron and tail opening';f.grid(n,n,[[fitpt(apron(pi*(2*u-1),v)) for u in [j/12 for j in range(13)]]for v in (0,.35,.68,1)],lambda i,j:rgb('a18d58' if j%3==0 else '62613a'))
 n='Open cherry fold';f.grid(n,n,[[fitpt(fold(u,v),True)for u in (0,.16,.34,.5,.66,.84,1)]for v in (0,.4,.7,1)],lambda i,j:rgb('a18d58' if j%2==0 else '62613a'))
 n='Cherry pocket gussets'
 for u in (0,1):f.grid(n+str(u),n,[[fitpt(apron((2*u-1)*1.014,.457+.543*v,-1.23).lerp(fold(u,v),r),True)for r in (0,1)]for v in (0,.5,1)],rgb('555839'))
 f.grid(n+' base',n,[[fitpt(apron((2*u-1)*1.014,1,-1.23).lerp(fold(u,1),r),True)for r in (0,1)]for u in (0,.33,.66,1)],rgb('555839'))
def shoes(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' shoe and sole'
  def q(x,y,t):return p((s*(43+.721*x-.102*y),.79*y+.13*x,923-(923-t)*.81))
  f.grid(n,n,[[q(w,y,bt),q(-w,y,bt),q(-w,y,top),q(w,y,top)]for y,w,top,bt in [(-107,32,875,906),(-72,42,869,914),(-23,35,876,902),(18,34,868,923),(46,27,862,923)]],rgb('955a32'),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=PickerFit(rig,old);parts=f.parts

 tail(f,d)
 if d==120:cloth(f);shoes(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    if d==120 or n in ('Marigold hem','Ochre sash','Fringed sash knot'):components(o,largest_only=True)
    else:components(o,limit=.006 if 'ear' not in n else .0001)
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'731 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'731.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
