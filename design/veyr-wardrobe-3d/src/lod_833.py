"""833 At the Apple Market — cropped apple jacket, striped aprons, open coin pockets and cream brush."""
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
NEAR=ROOT/'rigged/833.glb';EXPECTED='e8dac18dd680d8d2e3e4923c8d1ad902433112517d405779909c9591ee315114'
U=1342/894
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
G='3c401f';TRIM='d69b45';CREAM='e0b683';PLUM='743343';DARK='4d2434';RED='852a20'
MID={'Cheeks and crown':420,'Cloth girdle':0,'Cream brush':82,'Cropped apple jacket':0,'Gathered shirt':140,'Gaze and brows':300,'Long tie':76,'Market apron':0,'Muzzle and smile':360,'Nose':84,'Rear apron':0,'Shirt buttons':50,'Short tie':60,'Side knot':80}
FAR={k:0 for k in MID};FAR.update({'Gaze and brows':24,'Nose':16,'Shirt buttons':10,'Side knot':18,'Long tie':12,'Short tie':12})
for side in ('Left','Right'):
 for sec,mid,far in [('apple and sprig',80,0),('boot',166,0),('coin pocket',0,0),('cup ear',100,0),('jacket tabs',66,0),('linen cuff',56,0),('paw',112,0),('sleeve',190,0),('trousers',150,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loft(f,n,source,rows,k,col):
 f.grid(n,source,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],col,True,True)
def jacket(f,d):
 rows=[(515,139,112),(521,140,113),(552,131,112),(591,132,118),(628,139,118),(675,145,111),(692,142,107),(718,116,94),(728,89,87),(745,87,87)]
 if d==120:rows=[rows[i]for i in (0,2,5,7,9)]
 n=16 if d==40 else 6
 def jp(z,w,h,u):
  gap=.25 if z<720 else .44;a=gap+(tau-gap*2)*u
  return p(w*sin(a),-h*cos(a),z-14*sin(a)**2*max(0,(560-z)/45))
 points=[[jp(z,w,h,j/n)for j in range(n+1)]for z,w,h in rows]
 f.grid('Apple jacket','Cropped apple jacket',points,rgb(G))
 if d==40:
  for i,edge in enumerate((points[0],points[-1],[r[0]for r in points],[r[-1]for r in points])):
   ribbon(f,'Jacket gold hem '+str(i),'Cropped apple jacket',edge,2.4*U,rgb(TRIM))
def apron(f,d):
 for sign,name in [(-1,'Market apron'),(1,'Rear apron')]:
  back=sign>0;hem=321 if back else 208
  ts=[0,.025,.38,.59,.78,.9,1] if d==40 else [0,.52,1]
  n=16 if d==40 else 8
  # The rear panel rounds down under the cream tail. Mid and far rebuild the
  # stripes as dyed narrow strips in the panel itself, not detached lines.
  def ap(t,j):
   a=(1.34 if back else 1.28)*j;w=186-58*t;h=145-33*t
   x=w*sin(a);y=sign*h*cos(a);z=hem+(498-hem)*t+15*(1-t)*sin(a)**2
   if back:z-=81*sqrt(max(0,1-(x/40)**2))*max(0,(t-.38)/.62)
   g=ease((z-450)/35);return p(x*(1-.07*g),y*(1-.08*g),z)
  grid=[[ap(t,-1+2*j/n)for j in range(n+1)]for t in ts]
  f.grid(name,name,grid,lambda i,j:rgb(PLUM if j%2==0 else DARK))
  if d==40:
   for j in range(0,n+1,2):
    points=[v[j]+Vector((0,sign*1.1*U,0)) for v in grid]
    # Thin bands sampled on the actual reduced apron.
    ribbon(f,name+' woven stripe '+str(j),name,points,1.3*U,rgb('e3a469'))
   ribbon(f,name+' binding',name,grid[0],2.2*U,rgb('cb8756'))
  else:
   # Far strips remain part of the tessellation; contrasting cells read
   # as narrow broad woven stripes at the actual projected size.
   pass
def pockets(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' coin pocket';x0=s*83;top=407
  # Source's widening and deepening (same panel bone) preserved. Leave
  # top opening physically empty rather than capping the pocket volume.
  levels=[(-119,.75,.18),(-114,.9,.42),(-102,1,.73),(-22,1,1),(-6,1,1),(0,1,.98)] if d==40 else [(-119,.75,.18),(-98,1,.8),(0,1,.98)]
  k=8 if d==40 else 6
  points=[]
  for dz,w,t in levels:
   row=[]
   for j in range(k):
    a=tau*j/k;sp=lambda x:math.copysign(abs(x)**.34,x)
    x=x0+1.12*48.5*w*sp(sin(a))
    y=-128-67*t*(1+sp(cos(a)))*.5
    if y<-132:y=-132+(y+132)*1.55
    row.append(p(x,y,top+dz))
   points.append(row)
  f.grid(n,n,points,lambda i,j:rgb('d69662' if d==40 and i==len(points)-2 else PLUM),True,False)
  if d==40:
   # Actual open mouth with a doubled reinforced binding.
   f.grid(n+' rim',n,[points[-1],[v+Vector((0,.7*U,-4*U)) for v in points[-1]]],rgb('d69662'),True,False)
  # Bottom returned patch, the top is deliberately not capped.
  f.make(n+' bottom',n,points[0],[tuple(range(k))],rgb(DARK))
def girdle(f,d):
 n='Cloth girdle';k=12 if d==40 else 6
 rows=[(-27,0),(-24,4),(-16,7),(-8,3),(-4,5),(5,7),(9,4),(17,7),(23,5),(26,1)]
 if d==120:rows=[rows[i]for i in (0,6,9)]
 f.grid(n,n,[[p((133+q)*sin(a),-(117+q)*cos(a),495+dz+cos(a+1.2)*4+sin(2*a+.51*i)*6) for a in [tau*j/k for j in range(k)]]for i,(dz,q)in enumerate(rows)],lambda i,j:rgb('5d1a17' if i%3==0 else RED),True,False)
def far_shells(f):
 def L(n,r,k,c):loft(f,n,n,r,k,rgb(c))
 L('Gathered shirt',[(451,109,91,0,0),(556,115,105,0,0),(674,126,105,0,0),(748,67,71,0,0)],6,'e8cea2')
 for s,side in ((1,'Left'),(-1,'Right')):
  L(side+' boot',[(0,51,98,s*88,-42),(21,50,98,s*88,-42),(55,48,90,s*88,-37),(80,43,56,s*88,-6)],5,'993729')
  L(side+' trousers',[(70,44,49,s*88,-4),(220,72,76,s*86,-4),(301,64,65,s*67,0),(418,53,60,s*55,0),(461,49,53,s*48,0)],5,'814225')
  L(side+' sleeve',[(466,56,61,s*195,-10),(536,54,60,s*178,0),(604,53,59,s*159,1),(672,52,55,s*132,0),(700,16,30,s*102,0)],5,G)
  L(side+' linen cuff',[(428,37,39,s*206,-20),(511,45,47,s*190,-7)],5,'edd2a6')
  L(side+' paw',[(347,11,12,s*206,-30),(410,32,28,s*206,-21),(450,30,27,s*206,-19)],5,CREAM)
  f.grid(side+' cup ear',side+' cup ear',[[p(s*72+w*cos(tau*j/5),y,863+h*sin(tau*j/5))for j in range(5)]for w,h,y in [(10,10,19),(31,28,5),(29,27,-15),(10,9,-8)]],lambda i,j:rgb('b97c51' if i==2 else CREAM),True,True)
  # Apples and warm closure tabs are flat patches fitted to the jacket front.
  n=side+' apple and sprig'
  f.make(n,n,[p(s*x,y,z) for x,y,z in [(68,-105,610),(82,-110,592),(98,-103,612),(89,-110,627),(72,-108,627)]],[(0,1,2,3,4)],rgb('ac3021'))
  ribbon(f,n+' stem',n,[p(s*83,-107,620),p(s*81,-108,649),p(s*87,-97,683)],2.8*U,rgb(TRIM))
  for z in (568,621,673):
   n=side+' jacket tabs';f.make(n+str(z),n,[p(s*x,-121,z+dz)for x,dz in ((24,-6),(49,-6),(49,6),(24,6))],[(0,1,2,3)],rgb('8c4c28'))
 L('Cheeks and crown',[(660,58,50,0,6),(714,78*.93,73,0,4),(756,100*.93,95,0,2),(809,94*.93,88,0,3),(852,75*.93,72,0,4),(892,11,15,0,3)],6,CREAM)
 f.grid('Muzzle','Muzzle and smile',[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-60,48,50,782),(-103,42,30,790),(-137,28,19,789),(-148,9,8,792)]],rgb('d9aa7d'),True,True)
 L('Cream brush',[(424,8,10,0,129),(438,21,24,0,129),(450,25,33,0,129),(476,5,5,0,129)],5,'eed0a6')
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 jacket(f,d);apron(f,d);pockets(f,d);girdle(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Gaze and brows' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'833 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'833.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
