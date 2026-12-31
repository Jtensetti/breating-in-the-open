"""743 The Wet Gangway — fitted rain hood, independently moving ears, asymmetric cape and tail vent."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from m743 import lerp
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/743.glb';EXPECTED='8d8d224cee84feb977c282cd54049ef848b0e8feaafedef65793a0623b9886ca'
U=1320/790
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Amber eyes':270,'Brush through the centre vent':0,'Clasp and short cords':85,'Cub mask':425,'Gathered seat':72,'Layered linen tunic':310,'Peaked rain hood':0,'Saffron waist wraps':285,'Single shoulder mantle':0,'Storm coat with open back skirts':0,'Throat and pale bib':140}
FAR={k:0 for k in MID};FAR['Amber eyes']=24;FAR['Clasp and short cords']=6
for side in ('Left','Right'):
 for sec,mid in [('bell sleeve',210),('dark paw',120),('gathered trouser leg',205),('storm boot',240),('upright ear',180)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=0
class SnowFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source=='Brush through the centre vent':
     explicit=[chain(['brush_%02d'%i for i in range(7)],(381-v.z/U)*7/283) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def coat(f,d):
 rows=[(242,117,99,.63,.48),(267,116,97,.62,.44),(307,109,96,.58,.35),(359,96,90,.54,.24),(399,82,79,.49,.11),(435,66,62,.44,.02),(458,60,57,.39,.005),(490,66,60,.46,.005),(538,76,59,.54,.005),(576,81,57,.42,.005),(590,69,52,.21,.005),(613,40,40,.15,.005)]
 n='Storm coat with open back skirts'
 def point(s,t,z):
  x,y,front,back=lerp(rows,z);back+=.38*ease((470-z)/100);a=front+(pi-front-back)*t
  k=1+.024*sin(7*a+.013*z)+.011*cos(14*a+.02*z)
  return p(s*x*k*sin(a)*(1+.09*ease((446-z)/65)),-y*k*cos(a)*(1+.12*ease((444-z)/99)),z+max(0,(361-z)/115)*(-2+13*sin(a)**6-4*cos(4*a)))
 zs=[r[0]for r in rows] if d==40 else [242,399,490,613]
 us=[0,.022,.15,.3,.45,.6,.75,.9,.98,1] if d==40 else [0,.035,.28,.59,.96,1]
 for s in (-1,1):
  f.grid(n+str(s),n,[[point(s,t,z)for t in us]for z in zs],lambda i,j:rgb('aa9654' if j in (0,len(us)-2) or i==0 else '716b37'))
def brush(f,d):
 rows=[(98,1,1,1,140),(126,18,17,1,145),(160,32,31,1,148),(190,39,38,0,149),(224,44,42,0,146),(263,47,44,0,138),(296,45,43,0,128),(333,37,39,0,111),(367,25,31,0,89),(381,22,23,0,61)]
 if d==120:rows=[rows[i]for i in (0,2,4,6,8,9)]
 n=12 if d==40 else 5
 f.grid('Brush','Brush through the centre vent',[[p(x+w*sin(tau*j/n),y+26*ease((349-z)/153)-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],lambda i,j:rgb('ffe4be' if i<(3 if d==40 else 2) else 'd36a2c'),True,True)
def mantle(f,d):
 n='Single shoulder mantle'
 def point(a,t,h=0):
  k=max(0,-sin(a-.32))**.72
  r=45+78*t+30*sin(pi*t);dep=45+35*t+15*sin(pi*t)
  x=(r+h)*sin(a);x*=1+.12*ease((abs(x)-55)/58)
  return p(x,-(dep+h)*cos(a),609-t*(69+51*k)+11*sin(t*pi)+4*t*sin(9*a))
 for l,r,col in [(-pi-1.08,.16,'33466d'),(.16,pi-1.08,'716b37')]:
  k=16 if d==40 else 6
  ts=[0,.28,.56,.82,.96,1] if d==40 else [0,.94,1]
  f.grid(n+col,n,[[point(l+(r-l)*j/k,t)for j in range(k+1)]for t in ts],lambda i,j:rgb('d8b576' if i==len(ts)-2 else col))
  if col=='33466d':
   for j in range(7 if d==40 else 3):
    a=l+(j+.5)*(r-l)/(7 if d==40 else 3)
    f.make('Vine leaf '+str(j),n,[point(a-.07,.82,2.0),point(a+.12,.69,2),point(a+.065,.84,2),point(a-.15,.89,2)],[(0,1,2,3)],rgb('e8c99e'))
def hood(f,d):
 n='Peaked rain hood'
 def point(a,t):
  c=cos(a);s=sin(a);y=-67+147*t+14*(1-t)*s*s
  r=1+.09*sin(pi*t)-.22*t*t-.65*t**8;w=79-23*c+11*max(0,-c)-24*max(0,-c)**2
  z=658+9*t+6*t*sin(a*7)
  return ((w*r)*s,y,z+r*(73+16*sin(pi*t))*c+6*c**9-13*s*s*(1-t)**3-13*abs(s)*(1-t)**2)
 angles=[tau*j/(28 if d==40 else 12) for j in range(28 if d==40 else 12)]
 us=[0,.036,.16,.28,.40,.52,.65,.79,.90,1] if d==40 else [0,.18,.43,.70,1]
 verts=[p(*point(a,t))for t in us for a in angles];faces=[];k=len(angles)
 for i in range(len(us)-1):
  for j in range(k):
   x,y,z=point(tau*(j+.5)/k,(us[i]+us[i+1])/2)
   if z>691 and ((abs(x)-49)/36)**2+((y-2)/31)**2<1:continue
   faces.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
 faces.append(tuple((len(us)-1)*k+j for j in range(k)))
 f.make(n,n,verts,faces,rgb('716b37'))
 # Independently fitted olive collar beneath the hood.
 f.grid('Rain collar',n,[[p(w*sin(tau*j/(10 if d==40 else 5)),y-h*cos(tau*j/(10 if d==40 else 5)),z)for j in range(10 if d==40 else 5)]for z,w,h,y in [(578,49,44,9),(603,64,59,9),(611,54,49,8)]],rgb('675e33'),True)
 # Front-facing edge and top seam retained as broad stitched tape.
 ribbon(f,'Brow rim',n,[p(*point(a,0)) for a in angles+[tau]],2.2*U,rgb('aa9654'))
 ribbon(f,'Centre seam',n,[p(*point(0,t))for t in us],1.6*U,rgb('c7a86a'))
def far_shells(f):
 def loft(name,source,rows,n,col):
  f.grid(name,source,[[p(x+w*sin(tau*j/n),y-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],col,True,True)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' storm boot'
  f.grid(n,n,[[p(s*(45+x-.12*y),y+.12*x,z)for x,z in [(0,h),(w,6),(0,1),(-w,6)]]for y,w,h in [(-80,5,21),(-57,30,34),(-25,27,50),(5,24,66),(30,8,36)]],rgb('67452e'),True,True)
  loft(n+' shaft',n,[(43,24,25,s*45,4),(92,28,28,s*45,4),(125,32,31,s*45,4)],5,rgb('67452e'))
  n=side+' gathered trouser leg';loft(n,n,[(122,25,26,s*46,4),(183,48,46,s*49,-2),(275,44,52,s*46,-4),(391,36,39,s*39,5)],5,rgb('3b4056'))
  n=side+' bell sleeve';loft(n,n,[(381,18,19,s*109,-6),(420,37,36,s*101,-6),(491,31,30,s*86,1),(587,18,20,s*62,0)],5,lambda i,j:rgb('e8c99e' if i==0 else '716b37'))
  n=side+' dark paw';loft(n,n,[(317,8,9,s*114,-23),(346,14,18,s*116,-12),(399,12,14,s*109,-6)],4,rgb('523323'))
  n=side+' upright ear';loft(n,n,[(696,13,12,s*41,1),(731,19,12,s*48,3),(773,12,10,s*65,6),(790,1,1,s*71,6)],4,lambda i,j:rgb('e8c99e' if j==0 else '523323' if i>0 else 'a34522'))
 n='Cub mask';loft(n,n,[(626,15,20,0,-20),(649,55,49,0,-9),(681,61,55,0,-6),(719,48,44,0,-1),(740,17,17,0,0)],5,lambda i,j:rgb('ffe4be' if i==0 else 'd36a2c'))
 f.grid('Muzzle',n,[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-40,33,21,664),(-77,19,14,655),(-103,8,6,654)]],rgb('ffe4be'),True,True)
 loft('Bib','Throat and pale bib',[(576,33,32,0,-12),(628,35,35,0,-7),(656,43,41,0,-6)],4,rgb('ffe4be'))
 loft('Tunic','Layered linen tunic',[(256,104,75,0,0),(368,83,73,0,0),(471,53,51,0,0),(572,78,49,0,0),(624,29,29,0,0)],6,rgb('e8c99e'))
 loft('Waist','Saffron waist wraps',[(434,78,75,0,0),(468,82,80,0,0),(485,78,76,0,0)],5,rgb('d48b1f'))
 ribbon(f,'Sash end','Saffron waist wraps',[p(54,-62,448),p(67,-76,397),p(69,-82,344)],16*U,rgb('d48b1f'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SnowFit(rig,old);parts=f.parts

 coat(f,d);brush(f,d);mantle(f,d);hood(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Amber eyes' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'743 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'743.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
