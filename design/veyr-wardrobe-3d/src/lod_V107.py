"""V107 Tunnel Shortcut — individually skinned folded points and banked support studs."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V107.glb';EXPECTED='c693c8e4f464bb1428d18ab5cc4e55cd76095020ca6bfd78e97a849523f568f5'
U=1810/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Cartridge belt':70,'Guard hair and throat':340,'Joined seat and folded trousers':410,'Orange hinge plates':125,'Plum yoke':125,'Shoulders and continuous sleeves':600,'Tall zip collar':170,'White jaw and tapered muzzle':380,'White tipped brush':270}
FAR={'Cartridge belt':16,'Guard hair and throat':60,'Joined seat and folded trousers':96,'Orange hinge plates':0,'Plum yoke':12,'Shoulders and continuous sleeves':126,'Tall zip collar':25,'White jaw and tapered muzzle':52,'White tipped brush':0}
for side in ('Left','Right'):
 for sec,mid,far in [('amber gaze',100,12),('boot detail',36,0),('cuff zip',22,0),('cupped ear',110,22),('elbow guard',135,14),('heeled boot',0,0),('hinge tab',40,8),('knee shield',32,0),('retracting studs',0,0),('working paw',110,18)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
 for i in range(6):MID[side+' hinged silk '+str(i)]=56;FAR[side+' hinged silk '+str(i)]=0
def line(f,n,source,coords,width,col):
 return ribbon(f,n,source,[p(*q)for q in coords],width*U,rgb(col))
def brush(f,d):
 rows=[(114,1,1,-3,155),(137,16,14,-3,164),(175,34,33,-3,173),(218,47,45,-2.7,180),(248,50,47,-2.4,180),(273,52,49,-2.1,179),(307,53,52,-1.8,176),(334,51,51,-1.2,171),(362,49,50,-.9,166),(390,44,43,-.6,154),(427,37,38,0,145),(456,31,32,0,127),(478,25,29,0,107),(491,21,24,0,90),(500,18,20,0,70),(508,13,16,0,48)]
 if d==120:rows=[rows[i]for i in (0,2,3,6,9,11,13,15)]
 n=5
 f.grid('White tipped brush','White tipped brush',[[p(x+w*sin(tau*j/n),y-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],lambda i,j:rgb('f3d9b2' if rows[i][0]<218 else 'bb702f' if j%4 else 'a64726'),True,True)
def boot(f,d,s,side):
 n=side+' heeled boot'
 rows=[(0,27,66,-39),(5,31,68,-39),(10,32,69,-39),(13,31,68,-39),(23,31,65,-37),(33,29,55,-27),(44,25,38,-12),(56,24,30,-5),(67,25,27,0),(78,24,27,0),(90,27,29,-1),(99,23,26,-1),(110,27,29,-1),(123,25,27,0),(145,27,29,0),(194,34,37,2),(201,32,35,0),(205,35,37,0),(225,35,37,0),(228,33,35,0)]
 if d==40:rows=[rows[i]for i in (0,1,2,4,6,8,10,12,14,16,18,19)]
 else:rows=[rows[i]for i in (0,2,5,8,14,18,19)]
 k=10 if d==40 else 4
 def at(z,w,h,y,a):
  x=w*sin(a);y=y-h*cos(a);return p(s*(63+x-y*.16),y+x*.16,z)
 coords=[[at(z,w,h,y,tau*j/k)for j in range(k)]for z,w,h,y in rows]
 def dye(i,j):return rgb('eaded2' if rows[i][0] in (0,5) else '4b3430' if rows[i][0]<90 else '602d3c')
 # Exact sole plane and original foot weights at the support rows; nearest weights on the ankle and tall shaft.
 from lod_221 import Fitting
 f.grid(n,n,coords,dye,True,True)
 n=side+' retracting studs'
 # Eight separately visible stud bottoms at the exact original 2-unit support plane.
 # Four at far distance (both transverse edges, toe and heel). All preserve stud-bone ownership.
 for k in (-1,1):
  for y in ((-70,-46,-22,1) if d==40 else (-70,1)):
   x=s*(63-y*.15+13*k)
   cs=4 if d==40 else 3
   coords=[[p(x+r*sin(tau*j/cs),y+r*cos(tau*j/cs),z)for j in range(cs)]for z,r in [(2,1.4),(13,4)]]
   f.grid(n+str(k)+str(y),n,coords,rgb('eaded2'),True,True,explicit=[{'stud.'+side[0]:1}for _ in range(cs*2)])
def rebuild(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  boot(f,d,s,side)
  if d!=120:continue
  # Twelve independently fitted paper-silk points, retaining authentic fold centre and the split tail gap.
  for i in range(6):
   n=side+' hinged silk '+str(i)
   def silk(u,t):
    gap=.15+.47*min(1,2.6*t)**.73;step=(pi-gap)/6
    a=(i+.48+u*.635)*step
    fold=(1-abs(u))*8*(.92+.57*cos(t*4*pi))+4*u;size=fold+2*sin(2*t*pi)
    w=73+59*t**.68+size;h=64+43*t**.68+size
    z=552-t*(163+24*sin(a)+24*cos(1.6*a)+11*cos(5*a)-18*abs(u))+s*11*t
    return p(s*w*sin(a),3-h*cos(a),z)
   rows=[[silk(u,t)for u in (-1,0,1)]for t in (0,.5,1)]
   weights=[{'hips':1-q,'pleat'+str(i)+'.'+side[0]:q}for row in rows for v in row for q in [ease((544-v.z/U)/46)]]
   f.grid(n,n,rows,lambda i,j:rgb('cfafa1' if j==0 else 'fff6e8'),explicit=weights)
 if d!=120:return
 brush(f,d)
 n='Orange hinge plates'
 for i in range(3):
  z=532+14*i
  line(f,n+str(i),n,[(j*(5+i),74-4*i-1.12*j*j,z-.72*j*j)for j in (-4,-2,0,2,4)],6,'d26925')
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
    components(o,limit=.009 if d==120 else .004,largest_only=d==120 and n not in ('Guard hair and throat','White jaw and tapered muzzle','Joined seat and folded trousers','Shoulders and continuous sleeves'))
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware' if n.endswith('retracting studs') else 'Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Guard hair and throat','Joined seat and folded trousers','Shoulders and continuous sleeves','White jaw and tapered muzzle','White tipped brush'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V107 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V107.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
