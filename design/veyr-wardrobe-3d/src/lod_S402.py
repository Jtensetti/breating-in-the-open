"""S402 Chair of Shipping Company: fitted pleated hat, arcing plume,
returning pearl sash, red brocade and preserved tail vent."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S402.glb';EXPECTED='e853de1866fdb4d0932986ff817d85f701f000b3d8bffd573baaf794827a7630'
U=1120/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Cheek scales':85,'Coat braid':130,'Company ship':145,'Front diagonal sash':0,'Front pearls':0,'Gold brocade':275,'Grasping tail':350,'High collar':100,'Jacket body':430,'Pleated hat':0,'Rear diagonal sash':0,'Rear pearls':0,'Rose':35,'Ruby pin':150,'Seat':75,'Skull':225,'Smile':95,'Tail scutes':90,'Throat':100,'Vent bezel':140,'White plume':0}
FAR={'Cheek scales':0,'Coat braid':0,'Company ship':0,'Front diagonal sash':0,'Front pearls':0,'Gold brocade':0,'Grasping tail':110,'High collar':25,'Jacket body':0,'Pleated hat':0,'Rear diagonal sash':0,'Rear pearls':0,'Rose':10,'Ruby pin':25,'Seat':16,'Skull':65,'Smile':12,'Tail scutes':0,'Throat':16,'Vent bezel':32,'White plume':0}
for side in ('Left','Right'):
 for sec,mid,far in [('eye',140,20),('hand',100,16),('leg',65,24),('shoe',85,24),('sleeve',160,36),('sleeve trim',30,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
ROWS=[(72,215,164),(117,213,167),(169,211,168),(266,201,158),(320,191,148),(389,173,140),(462,153,128),(528,131,109),(593,113,104),(644,109,91),(681,96,81),(714,78,70)]
def coat(a,z,r=0):
 for a0,b in zip(ROWS,ROWS[1:]):
  if z<=b[0]:
   t=max(0,min(1,(z-a0[0])/(b[0]-a0[0])));w=a0[1]+(b[1]-a0[1])*t;d=a0[2]+(b[2]-a0[2])*t;break
 else:_,w,d=ROWS[-1]
 q=2.3*cos(18*a)+r;return Vector(((w+q)*sin(a),-(d+q)*cos(a),z))
def pearl(f,n,pos,r):
 pts=[pos+Vector(q)*r*U for q in [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]]
 faces=[(i,(i+1)%4,4)for i in range(4)]+[((i+1)%4,i,5)for i in range(4)]
 f.make(n,n,pts,faces,rgb('fff0cf'),True)
def rtrain(t,u,back):
 a=.88-(1.2+.49*t)*t+(u-.5)*(.57+.36*t)-(.38*t**2 if back else 0);z=673-500*t+(.5-u)*124*t
 x,y,z=coat(pi-a if back else a,z,22+10*sin(3*pi*u)+9*cos(5*u+t*4))
 extra=ease((653-z)/112)*.09
 return p(x*(1+extra),y*(1+extra),z)
def rebuild(f,d):
 # Continuous pleated hat fitted to the actual six stacked rail sections.
 rows=[(821,93,105),(849,129,141),(888,168,173),(932,161,182),(949,133,156),(950,56,81),(949,21,28)] if d==40 else [(821,93,105),(888,168,173),(932,161,182),(950,56,81),(949,21,28)]
 n=24 if d==40 else 10
 def hat(a,r):
  z,x,y=r;return p(x*sin(a)*(1+.054*cos(12*a)),-y*cos(a)+36,z+42*cos(a))
 f.grid('Pleated hat','Pleated hat',[[hat(tau*j/n,r)for j in range(n)]for r in rows],lambda i,j:rgb('422e2e' if j%2 else '261b1a'),True,True)
 if d==40:
  f.grid('Gold hat rim','Pleated hat',[[hat(tau*j/n,(888+k,168,173))for k in (-3,3)]for j in range(n+1)],rgb('b78443'))
 def arc(t):return Vector((220*t,-113+207*t,889+150*sin(t*pi*.96)-31*t))
 # Continuous feather rachis and opposed tapered barbs, preserving the
 # plume/shaft/tip skin; fit to original arc and normal rather than a billboard.
 n=16 if d==40 else 7
 def edge(t,s):
  pt=arc(t);along=(arc(min(1,t+.04))-arc(max(0,t-.005))).normalized();normal=along.cross(Vector((.6,-.75,.2))).normalized()
  return arc(min(1.05,t+.10))+normal*(12+44*sin(pi*t)**.76)*s+Vector((0,0,-12))
 f.grid('White plume','White plume',[[p(*edge(t,-1)),p(*arc(t)),p(*edge(t,1))]for t in [i/n for i in range(n+1)]],lambda i,j:rgb('fff0cf' if j else 'e9d2b5'))
 if d==40:
  for i in range(1,n):
   t=i/n
   for s in (-1,1):
    ribbon(f,'Feather barb','White plume',[p(*arc(t)),p(*((arc(t)+edge(t,s))*.5+Vector((0,-7,8)))),p(*edge(t,s))],2.5*U,rgb('fff0cf'))
 for back,label in ((False,'Front'),(True,'Rear')):
  n=12 if d==40 else 5;us=(0,.13,.25,.5,.75,.9,1) if d==40 else (0,.18,.55,1)
  f.grid(label+' diagonal sash',label+' diagonal sash',[[rtrain(i/n,u,back)for u in us]for i in range(n+1)],lambda i,j:rgb('c78747' if j==0 else 'e4b779' if j==len(us)-2 else 'fae4bf'))
  for j in range(2):
   if d==40:
    for i in range(18):
     t=(i+.45*j)/18;pt=rtrain(t,.04+j*.105,back)+Vector((0,6*U if back else -6*U,0))
     pearl(f,label+' pearls',pt,7.8 if j==0 else 6.3)
   else:
    rows=[[rtrain((i+.45*j)/9,.04+j*.105,back)+Vector((0,6*U if back else -6*U,k*U))for k in (-5.8,5.8)]for i in range(10)]
    f.grid(label+' pearl rim',label+' pearls',rows,lambda i,j:rgb('fff0cf' if i%2 else 'e9d2b5'))
 if d==120:
  # Source slit is retained by the two exact sector borders around the rear vent.
  angles=sorted(set([tau*j/12 for j in range(12)]+[pi-pi/16,pi+pi/16]));zs=[72,169,266,389,528,644,714];pts=[p(*coat(a,z))for z in zs for a in angles]
  n=len(angles);faces=[]
  for i in range(len(zs)-1):
   for j,a in enumerate(angles):
    if i==1 and pi-pi/16-.00001<=a<pi+pi/16-.00001:continue
    k=(j+1)%n;faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
  f.make('Vented brocade gown','Jacket body',pts,faces,lambda i:rgb('872128' if i%4==0 else '741e22'))
  # Broad representative leaves on the exact outer surface, avoid the vent.
  for z in (125,310,485):
   for j in range(6):
    a=tau*(j+.5)/6
    verts=[p(*coat(a,z,4)),p(*coat(a-.07,z+19,4)),p(*coat(a,z+56,4)),p(*coat(a+.07,z+19,4))]
    f.make('Gold foliage','Gold brocade',verts,[(0,1,2,3)],rgb('cf8c44'))
  ribbon(f,'Gold hem','Coat braid',[p(*coat(a,73,3))for a in angles+[tau]],3*U,rgb('c18c43'))
  # Hull and three masts/square sails use the measured rear curve.
  def ship(x,z):
   a=math.asin(max(-.95,min(.95,x/118)));return p(*coat(pi-a,z,11))
  ribbon(f,'Company hull','Company ship',[ship(x,592+7*(x/38)**2)for x in (-38,0,38)],5.4*U,rgb('eeaf53'))
  for i in (-1,0,1):
   x=i*21;h=58-12*abs(i)
   f.make('Company sail','Company ship',[ship(x-11,603),ship(x+11,603),ship(x+8,594+h),ship(x-8,594+h)],[(0,1,2,3)],rgb('ffdaa2'))

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 rebuild(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.003 if d==120 else .001)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Jacket body','Left sleeve','Right sleeve','Left leg','Right leg','High collar','Skull','Pleated hat'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S402 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S402.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
