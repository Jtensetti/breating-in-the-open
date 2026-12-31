"""831 Hearthbound baker, fitted pleated skirt and apron with individually preserved bakery details."""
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
NEAR=ROOT/'rigged/831.glb';EXPECTED='11288dc92ebf04577f1aeff61745201935308ab1df99e1b64b9bb8a31f38611d'
U=2035/885
def p(x,y,t):return Vector((x*U,y*U,(915-t)*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Blue kerchief':300,'Braided mustard sash':0,'Bright eyes and brows':190,'Broad head and neck':350,'Claret waistcoat':330,'Gathered brown skirt':0,'Gathered neckline':160,'Gold flowers':102,'Muzzle and nose':220,'Nape knot':130,'Sash ends and fringes':125,'Short brown tail':86,'Striped apron':0,'Three loaf clasps':100}
FAR={k:0 for k in MID};FAR.update({'Blue kerchief':0,'Bright eyes and brows':24,'Muzzle and nose':0,'Nape knot':0,'Gold flowers':0,'Three loaf clasps':0,'Sash ends and fringes':20,'Short brown tail':0})
for side in ('Left','Right'):
 for sec,mid,far in [('baker sleeve',218,0),('broad clog',162,0),('gathered cuff',76,0),('golden wheat embroidery',72,8),('leg',86,0),('paw',184,0),('rounded ear',110,0),('waist ties',42,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
WOOL='633525';RED='9a3528';LINEN='e5cc98';FUR='89532c';MUSTARD='ae7936';CLARET='732d33'
def loft(f,n,rows,k,col):
 f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),t)for j in range(k)]for t,w,h,x,y in rows],rgb(col),True,True)
def profile(t):
 rows=[(393,110,97,0,3,3.8),(425,131,117,0,4,4),(480,146,136,0,6,6),(555,155,147,0,5,7.3),(648,170,155,0,1,7.8),(731,181,160,0,0,9.3),(830,195,170,0,-1,12)]
 for a,b in zip(rows,rows[1:]):
  if t<=b[0]:
   v=(t-a[0])/(b[0]-a[0]); return [x+(y-x)*v for x,y in zip(a[1:],b[1:])]
 return rows[-1][1:]
def surface(a,t,extra=0):
 w,h,x,y,q=profile(t);z=915-t;spread=ease((510-z)/155)
 ripple=q*.29*cos(8*a+.003*t)+extra
 return (w+ripple)*sin(a)*(1+.035*spread),(y-(h+ripple)*cos(a))*(1+.08*spread),t
def skirt(f,d):
 n=18 if d==40 else 10
 ts=(393,425,480,555,648,731,826) if d==40 else (393,480,648,826)
 f.grid('Gathered brown skirt','Gathered brown skirt',[[p(*surface(a,t)) for a in [tau*j/n for j in range(n)]]for t in ts],lambda i,j:rgb('583020' if j%3==0 else WOOL),True,False)
def apron(f,d):
 k=22 if d==40 else 10
 levels=(0,.2,.4,.6,.8,1) if d==40 else (0,.5,1)
 rows=[]
 for v in levels:
  row=[]
  for j in range(k+1):
   u=j/k;a=(2*u-1)*(1.04+.26*v*v);t=401+(325-71*abs(2*u-1)**2.4)*v
   q=profile(t)[-1];x,y,t=surface(a,t,18+1.5*q)
   row.append(p(x,y-7*ease((t-405)/155),t+v*5.6*cos(a*7)))
  rows.append(row)
 f.grid('Striped apron','Striped apron',rows,lambda i,j:rgb(RED if j%2==0 else LINEN))
def sash(f,d):
 k=16 if d==40 else 6
 rows=[(361,106,94,0,-3),(381,115,105,0,0),(405,125,112,0,1),(420,126,116,0,3)]
 f.grid('Braided mustard sash','Braided mustard sash',[[p((w+4)*sin(tau*j/k),y-(h+4)*cos(tau*j/k),t+3*sin(2*tau*j/k+.6*i))for j in range(k)]for i,(t,w,h,x,y) in enumerate(rows)],lambda i,j:rgb('d99b42' if (i+j)%3 else 'ae7936'),True,True)
def far_shells(f):
 loft(f,'Broad head and neck',[(43,28,40,0,-6),(80,70,72,0,-8),(138,78,79,0,-3),(184,77,76,0,-4),(223,48,66,0,-13),(248,34,53,0,-19)],5,FUR)
 loft(f,'Gathered neckline',[(170,83,70,0,1),(205,113,88,0,0),(253,112,100,0,-5)],6,LINEN)
 f.grid('Claret waistcoat','Claret waistcoat',[[p(w*sin(tau*j/6),y-h*cos(tau*j/6),t+50*max(0,cos(tau*j/6))**4 if i==0 else t)for j in range(6)]for i,(t,w,h,y) in enumerate([(194,112,102,-2),(275,122,116,-7),(350,112,103,-4),(405,122,107,0)])],rgb('812224'),True,True)
 sash(f,120)
 f.grid('Muzzle and nose','Muzzle and nose',[[p(w*sin(tau*j/5),y,t+h*cos(tau*j/5))for j in range(5)]for y,w,h,t in [(-66,35,37,156),(-96,29,25,159),(-114,17,14,156)]],lambda i,j:rgb('a8784f' if i==0 else '553023'),True,True)
 loft(f,'Nape knot',[(108,12,10,0,91),(125,22,17,0,102),(140,13,9,0,98)],4,'354366')
 for side in (-1,1):
  f.grid('Nape knot tie '+str(side),'Nape knot',[[p(side*(12+u*w),y,t+u*5)for u in (-1,1)]for t,w,y in [(128,9,100),(154,14,111),(207,2,100)]],rgb('354366'))
 # Folded indigo cap, leaving deep side portals for the round ears.
 nr=10;rows=[]
 for v in (.04,.35,.65,1):
  ring=[]
  for j in range(nr):
   a=tau*j/nr;q=v*pi*.5;h=sin(q);fr=max(0,cos(a));ba=max(0,-cos(a))
   t=32+(89-67*fr*fr+5*ba)*pow(1-cos(q),.95)
   x=84*h*sin(a);y=6-(90+ba*(18*sin(q*2)-9*h))*h*cos(a)+18*fr*fr*h
   ring.append(p(x,y,t))
  rows.append(ring)
 faces=[]
 for i in range(len(rows)-1):
  for j in range(nr):
   if i>=1 and j in (1,2,7,8):continue
   k=(j+1)%nr;faces.append((i*nr+j,i*nr+k,(i+1)*nr+k,(i+1)*nr+j))
 f.make('Blue kerchief','Blue kerchief',sum(rows,[]),faces,rgb('354366'))
 f.make('Kerchief gold flowers','Gold flowers',[p(-12,-79,46),p(0,-80,42),p(12,-79,46),p(0,-81,52)],[(0,1,2,3)],rgb('e5bc66'))
 loft(f,'Short brown tail',[(407,5,8,0,110),(427,22,25,0,137),(451,18,18,0,150),(461,3,4,0,148)],4,FUR)
 for t in (262,306,350):
  f.make('Loaf clasp '+str(t),'Three loaf clasps',[p(-17,-117,t-7),p(17,-117,t-7),p(17,-117,t+7),p(-17,-117,t+7)],[(0,1,2,3)],rgb('d99b42'))
 for s,side in ((1,'Left'),(-1,'Right')):
  f.grid(side+' rounded ear',side+' rounded ear',[[p(s*59+w*cos(tau*j/5),y,t+z*sin(tau*j/5))for j in range(5)]for w,z,y,t in [(9,11,-8,57),(29,30,-23,57),(10,10,-34,57)]],lambda i,j:rgb('583225' if i==1 else FUR),True,True)
  loft(f,side+' gathered cuff',[(408,37,42,s*181,-21),(439,36,41,188*s,-28)],5,LINEN)
  loft(f,side+' leg',[(752,45,46,s*79,4),(885,38,44,s*81,0)],4,FUR)
  loft(f,side+' baker sleeve',[(195,11,26,118*s,1),(247,39,57,139*s,9),(322,45,65,161*s,7),(374,56,70,173*s,-6),(420,31,34,183*s,-24)],5,LINEN)
  # Palm shell follows the fitted inward kneading plane of the approved rig.
  rows=[(417,22,23,s*183,-28),(469,30,31,s*194,-38),(514,23,26,s*198,-44),(542,10,10,s*190,-49)]
  def palm(t,w,h,x,y,a):
   x+=w*sin(a);y-=h*cos(a);z=915-t;n=(s*x-186-(y+26))/sqrt(2);tip=ease((446-z)/58);m=n-30*tip
   if m<-11:m+=(-20+.01*(m+20)-m)*ease((-m-11)/6)
   shift=(m-n)/sqrt(2);return p(x+s*shift,y-shift,t)
  f.grid(side+' paw',side+' paw',[[palm(*r,tau*j/5)for j in range(5)]for r in rows],rgb(FUR),True,True)
  f.grid(side+' broad clog',side+' broad clog',[[p(s*(83+w*sin(tau*j/5)-y*.158),y+w*sin(tau*j/5)*.158,foot-max(0,cos(tau*j/5))**.63*(foot-top))for j in range(5)]for y,w,top,foot in [(-115,18,858,906),(-72,44,854,912),(-49,42,847,911),(22,41,869,905),(56,12,861,902)]],rgb('a5703b'),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 skirt(f,d);apron(f,d)
 if d==120:far_shells(f)
 else:sash(f,40)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Bright eyes and brows' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'831 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'831.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
